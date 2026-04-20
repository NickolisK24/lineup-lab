"""HTTP routes. Thin adapters: validate, call, serialize. No sim logic here."""
from __future__ import annotations

from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException

from app.mlb_client import MLBClient
from app.schemas import (
    CompareRequest,
    CompareResponse,
    PlayerOut,
    PlayerStats,
    SimResultOut,
    SimulateRequest,
    TeamOut,
)
from app.sim.outcomes import InvalidStatsError, outcome_dist_from_stats
from app.sim.simulator import Batter, simulate_n

router = APIRouter(prefix="/api")


_client_singleton: MLBClient | None = None


def get_mlb_client() -> MLBClient:
    """FastAPI dependency. Reuses one client per process.

    Tests override this to inject a fake/mock client.
    """
    global _client_singleton
    if _client_singleton is None:
        _client_singleton = MLBClient(season=datetime.utcnow().year)
    return _client_singleton


# -- Teams / roster ----------------------------------------------------------

@router.get("/teams", response_model=list[TeamOut])
def list_teams(client: MLBClient = Depends(get_mlb_client)) -> list[TeamOut]:
    return [TeamOut(**t) for t in client.list_teams()]


@router.get("/teams/{team_id}/roster", response_model=list[PlayerOut])
def get_roster(
    team_id: int, client: MLBClient = Depends(get_mlb_client)
) -> list[PlayerOut]:
    roster = client.get_roster(team_id)
    out: list[PlayerOut] = []
    for p in roster:
        stats = client.get_hitting_stats(p["id"])
        if not stats or stats.get("pa", 0) <= 0:
            continue  # skip pitchers / players with no PAs
        out.append(
            PlayerOut(
                id=p["id"],
                name=p["name"],
                stats=PlayerStats(**stats),
            )
        )
    return out


# -- Simulate ---------------------------------------------------------------

def _batters_from_ids(
    ids: list[int], client: MLBClient
) -> list[Batter]:
    batters: list[Batter] = []
    for pid in ids:
        stats = client.get_hitting_stats(pid)
        if not stats or stats.get("pa", 0) <= 0:
            raise HTTPException(
                status_code=400,
                detail=f"player {pid} has no usable hitting stats",
            )
        try:
            dist = outcome_dist_from_stats(
                pa=stats["pa"],
                bb=stats["bb"],
                h=stats["h"],
                doubles=stats["doubles"],
                triples=stats["triples"],
                hr=stats["hr"],
            )
        except InvalidStatsError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        batters.append(Batter(player_id=pid, dist=dist))
    return batters


@router.post("/simulate", response_model=SimResultOut)
def simulate(
    req: SimulateRequest, client: MLBClient = Depends(get_mlb_client)
) -> SimResultOut:
    batters = _batters_from_ids(req.lineup, client)
    result = simulate_n(batters, n=req.sims, seed=req.seed)
    return SimResultOut(
        avg_runs=result.avg_runs,
        std=result.std,
        p10=result.p10,
        p50=result.p50,
        p90=result.p90,
        distribution={str(k): v for k, v in result.distribution.items()},
    )


@router.post("/compare", response_model=CompareResponse)
def compare(
    req: CompareRequest, client: MLBClient = Depends(get_mlb_client)
) -> CompareResponse:
    results: list[SimResultOut] = []
    for lu in req.lineups:
        batters = _batters_from_ids(lu, client)
        r = simulate_n(batters, n=req.sims, seed=req.seed)
        results.append(
            SimResultOut(
                avg_runs=r.avg_runs,
                std=r.std,
                p10=r.p10,
                p50=r.p50,
                p90=r.p90,
                distribution={str(k): v for k, v in r.distribution.items()},
            )
        )
    delta = results[0].avg_runs - results[1].avg_runs
    return CompareResponse(results=results, delta_runs_per_game=delta)
