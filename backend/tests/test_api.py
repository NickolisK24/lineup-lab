"""API route tests. MLBClient is replaced with a fake so we never hit the network."""
from __future__ import annotations

import httpx
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.mlb_client import MLBClient, TTLCache
from app.routes import get_mlb_client


# --- Fake client ------------------------------------------------------------

class FakeMLBClient:
    """Drop-in replacement exposing the same surface used by routes."""

    def __init__(self):
        self.teams = [
            {"id": 147, "name": "New York Yankees", "abbreviation": "NYY"},
            {"id": 111, "name": "Boston Red Sox", "abbreviation": "BOS"},
        ]
        self.roster_by_team: dict[int, list[dict]] = {
            147: [
                {"id": 1000 + i, "name": f"Player {i}", "position": "OF"}
                for i in range(9)
            ]
            + [{"id": 9999, "name": "Pitcher P", "position": "P"}],
        }
        self.stats_by_player: dict[int, dict] = {
            **{
                1000 + i: {
                    "pa": 600,
                    "bb": 60,
                    "h": 150,
                    "doubles": 30,
                    "triples": 3,
                    "hr": 20,
                    "avg": 0.250,
                    "obp": 0.320,
                    "slg": 0.410,
                }
                for i in range(9)
            },
            9999: {},  # pitcher: no hitting stats
        }

    def list_teams(self):
        return self.teams

    def get_roster(self, team_id: int):
        return self.roster_by_team.get(team_id, [])

    def get_hitting_stats(self, player_id: int, season=None):
        return self.stats_by_player.get(player_id, {})


@pytest.fixture
def client():
    fake = FakeMLBClient()
    app.dependency_overrides[get_mlb_client] = lambda: fake
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


# --- Routes -----------------------------------------------------------------

def test_health(client):
    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_list_teams(client):
    r = client.get("/api/teams")
    assert r.status_code == 200
    data = r.json()
    assert {t["abbreviation"] for t in data} == {"NYY", "BOS"}


def test_get_roster_filters_out_non_hitters(client):
    r = client.get("/api/teams/147/roster")
    assert r.status_code == 200
    data = r.json()
    # pitcher with empty stats filtered out
    assert all(p["id"] != 9999 for p in data)
    assert len(data) == 9


def test_simulate_happy_path(client):
    ids = list(range(1000, 1009))
    r = client.post(
        "/api/simulate",
        json={"lineup": ids, "sims": 200, "seed": 42},
    )
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["avg_runs"] > 0
    assert body["p10"] <= body["p50"] <= body["p90"]
    # distribution sums to sims
    assert sum(body["distribution"].values()) == 200


def test_simulate_rejects_short_lineup(client):
    r = client.post(
        "/api/simulate",
        json={"lineup": [1000, 1001], "sims": 10},
    )
    assert r.status_code == 422


def test_simulate_rejects_duplicate_ids(client):
    ids = [1000] * 9
    r = client.post(
        "/api/simulate",
        json={"lineup": ids, "sims": 10},
    )
    assert r.status_code == 422


def test_simulate_rejects_unknown_player(client):
    # id 2000 has no stats
    ids = [1000, 1001, 1002, 1003, 1004, 1005, 1006, 1007, 2000]
    r = client.post(
        "/api/simulate",
        json={"lineup": ids, "sims": 10},
    )
    assert r.status_code == 400


def test_compare_reports_delta(client):
    ids = list(range(1000, 1009))
    reordered = ids[::-1]
    r = client.post(
        "/api/compare",
        json={"lineups": [ids, reordered], "sims": 200, "seed": 1},
    )
    assert r.status_code == 200, r.text
    body = r.json()
    assert len(body["results"]) == 2
    assert "delta_runs_per_game" in body


# --- Cache behavior ---------------------------------------------------------

def test_ttl_cache_caches_and_expires():
    calls = {"n": 0}

    def handler(request: httpx.Request) -> httpx.Response:
        calls["n"] += 1
        return httpx.Response(200, json={"teams": []})

    transport = httpx.MockTransport(handler)
    c = MLBClient(
        base_url="https://statsapi.mlb.com/api/v1",
        cache=TTLCache(ttl_seconds=60),
        transport=transport,
    )
    c.list_teams()
    c.list_teams()
    assert calls["n"] == 1  # second call served from cache

    # Force expiry by clearing the cache
    c._cache.clear()
    c.list_teams()
    assert calls["n"] == 2
    c.close()
