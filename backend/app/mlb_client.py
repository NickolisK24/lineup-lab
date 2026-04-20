"""Thin wrapper over the public MLB Stats API (statsapi.mlb.com).

Two endpoints we actually need:
    GET /api/v1/teams?sportId=1            -> 30 MLB teams
    GET /api/v1/teams/{id}/roster           -> 40-man roster
    GET /api/v1/people/{id}/stats           -> YTD season hitting stats

An in-memory TTL cache fronts every request so we don't hammer the MLB API
during dev. Cache entries expire after ``CACHE_TTL_SECONDS``.
"""
from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Any

import httpx

BASE_URL = "https://statsapi.mlb.com/api/v1"
CACHE_TTL_SECONDS = 600  # 10 minutes
DEFAULT_TIMEOUT = 10.0


@dataclass
class _Entry:
    value: Any
    expires_at: float


class TTLCache:
    def __init__(self, ttl_seconds: float = CACHE_TTL_SECONDS, max_size: int = 512):
        self._ttl = ttl_seconds
        self._max = max_size
        self._data: dict[str, _Entry] = {}

    def get(self, key: str) -> Any | None:
        entry = self._data.get(key)
        if entry is None:
            return None
        if entry.expires_at < time.monotonic():
            self._data.pop(key, None)
            return None
        return entry.value

    def set(self, key: str, value: Any) -> None:
        if len(self._data) >= self._max:
            # Drop arbitrary (oldest-inserted) entry.
            self._data.pop(next(iter(self._data)))
        self._data[key] = _Entry(value=value, expires_at=time.monotonic() + self._ttl)

    def clear(self) -> None:
        self._data.clear()


class MLBClient:
    """Synchronous httpx client with TTL cache. One per process is plenty."""

    def __init__(
        self,
        base_url: str = BASE_URL,
        season: int | None = None,
        timeout: float = DEFAULT_TIMEOUT,
        cache: TTLCache | None = None,
        transport: httpx.BaseTransport | None = None,
    ):
        self._base = base_url.rstrip("/")
        self._season = season
        self._cache = cache if cache is not None else TTLCache()
        self._client = httpx.Client(timeout=timeout, transport=transport)

    # -- HTTP ------------------------------------------------------------

    def _get(self, path: str, params: dict | None = None) -> dict:
        key = f"{path}?{sorted((params or {}).items())}"
        cached = self._cache.get(key)
        if cached is not None:
            return cached
        resp = self._client.get(f"{self._base}{path}", params=params or {})
        resp.raise_for_status()
        data = resp.json()
        self._cache.set(key, data)
        return data

    # -- Public API ------------------------------------------------------

    def list_teams(self) -> list[dict]:
        """Return the 30 MLB teams as {id, name, abbreviation}."""
        payload = self._get("/teams", params={"sportId": 1, "activeStatus": "Y"})
        teams = []
        for t in payload.get("teams", []):
            if t.get("sport", {}).get("id") != 1:
                continue
            teams.append(
                {
                    "id": t["id"],
                    "name": t.get("name", ""),
                    "abbreviation": t.get("abbreviation", ""),
                }
            )
        teams.sort(key=lambda t: t["name"])
        return teams

    def get_roster(self, team_id: int) -> list[dict]:
        """Return active roster player ids + names for ``team_id``."""
        payload = self._get(
            f"/teams/{team_id}/roster",
            params={"rosterType": "active"},
        )
        players = []
        for p in payload.get("roster", []):
            person = p.get("person", {})
            players.append(
                {
                    "id": person.get("id"),
                    "name": person.get("fullName", ""),
                    "position": p.get("position", {}).get("abbreviation", ""),
                }
            )
        return [p for p in players if p["id"] is not None]

    def get_hitting_stats(self, player_id: int, season: int | None = None) -> dict:
        """Return YTD hitting stats for ``player_id`` in the given season.

        Empty dict if the player has no stats (e.g., pitcher, rookie on IL).
        """
        season = season or self._season
        params: dict[str, Any] = {"stats": "season", "group": "hitting"}
        if season:
            params["season"] = season
        payload = self._get(f"/people/{player_id}/stats", params=params)
        splits = []
        for s in payload.get("stats", []):
            splits.extend(s.get("splits", []))
        if not splits:
            return {}
        stat = splits[0].get("stat", {})
        return _normalize_hitting(stat)

    def close(self) -> None:
        self._client.close()


def _to_int(v: Any, default: int = 0) -> int:
    try:
        return int(v)
    except (TypeError, ValueError):
        return default


def _to_float(v: Any, default: float = 0.0) -> float:
    try:
        return float(v)
    except (TypeError, ValueError):
        return default


def _normalize_hitting(stat: dict) -> dict:
    """Project the verbose MLB Stats API payload into the shape we want."""
    return {
        "pa": _to_int(stat.get("plateAppearances")),
        "bb": _to_int(stat.get("baseOnBalls")),
        "h": _to_int(stat.get("hits")),
        "doubles": _to_int(stat.get("doubles")),
        "triples": _to_int(stat.get("triples")),
        "hr": _to_int(stat.get("homeRuns")),
        "avg": _to_float(stat.get("avg")),
        "obp": _to_float(stat.get("obp")),
        "slg": _to_float(stat.get("slg")),
    }
