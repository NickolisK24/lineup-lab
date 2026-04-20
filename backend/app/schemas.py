from __future__ import annotations

from pydantic import BaseModel, Field, field_validator


class TeamOut(BaseModel):
    id: int
    name: str
    abbreviation: str


class PlayerStats(BaseModel):
    pa: int
    bb: int
    h: int
    doubles: int
    triples: int
    hr: int
    avg: float
    obp: float
    slg: float


class PlayerOut(BaseModel):
    id: int
    name: str
    stats: PlayerStats


class SimulateRequest(BaseModel):
    lineup: list[int] = Field(..., min_length=9, max_length=9)
    sims: int = Field(10_000, ge=1, le=200_000)
    seed: int | None = None

    @field_validator("lineup")
    @classmethod
    def _unique(cls, v: list[int]) -> list[int]:
        if len(set(v)) != len(v):
            raise ValueError("lineup must contain 9 unique player ids")
        return v


class SimResultOut(BaseModel):
    avg_runs: float
    std: float
    p10: int
    p50: int
    p90: int
    distribution: dict[str, int]


class CompareRequest(BaseModel):
    lineups: list[list[int]] = Field(..., min_length=2, max_length=3)
    sims: int = Field(10_000, ge=1, le=200_000)
    seed: int | None = None

    @field_validator("lineups")
    @classmethod
    def _each_valid(cls, v: list[list[int]]) -> list[list[int]]:
        for i, lu in enumerate(v):
            if len(lu) != 9:
                raise ValueError(f"lineup {i} must have exactly 9 players")
            if len(set(lu)) != 9:
                raise ValueError(f"lineup {i} must have 9 unique player ids")
        return v


class CompareResponse(BaseModel):
    results: list[SimResultOut]
    delta_runs_per_game: float
