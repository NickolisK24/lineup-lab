"""Monte Carlo inning/game simulator.

One game ==> ``innings`` innings (default 9). Batter index wraps across innings,
so leadoff doesn't reset each frame. The simulator never reads the REM; that's
reserved for tests.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from app.sim.markov import INITIAL_STATE, TERMINAL_OUTS, transition
from app.sim.outcomes import OUTCOMES, OutcomeDist

MAX_BATTERS_PER_INNING = 100


class InningOverflowError(RuntimeError):
    """Raised when a single inning sees more than ``MAX_BATTERS_PER_INNING``
    plate appearances. Indicates a bug where outs never increment (e.g., a
    lineup of HR-only players, or a broken transition)."""


@dataclass(frozen=True, slots=True)
class Batter:
    """Lightweight batter for the simulator. Only the dist matters to runs."""

    player_id: int
    dist: OutcomeDist


@dataclass(frozen=True, slots=True)
class SimResult:
    avg_runs: float
    std: float
    p10: int
    p50: int
    p90: int
    distribution: dict[int, int] = field(default_factory=dict)


def _simulate_inning(
    batters: list[Batter],
    idx: int,
    rng: np.random.Generator,
) -> tuple[int, int]:
    """Play one inning. Returns (runs_scored, next_batter_index)."""
    state = INITIAL_STATE
    runs = 0
    pa_count = 0

    while state[0] != TERMINAL_OUTS:
        if pa_count >= MAX_BATTERS_PER_INNING:
            raise InningOverflowError(
                f"inning exceeded {MAX_BATTERS_PER_INNING} PAs; "
                "outs never incremented. Check outcome distributions."
            )
        batter = batters[idx % len(batters)]
        outcome = OUTCOMES[int(rng.choice(6, p=batter.dist.probs))]
        state, delta = transition(state, outcome)
        runs += delta
        idx += 1
        pa_count += 1

    return runs, idx


def simulate_game(
    lineup: list[Batter],
    rng: np.random.Generator,
    innings: int = 9,
) -> int:
    """Return total runs scored across ``innings`` innings."""
    if len(lineup) != 9:
        raise ValueError(f"lineup must have 9 batters; got {len(lineup)}")
    total_runs = 0
    idx = 0
    for _ in range(innings):
        inning_runs, idx = _simulate_inning(lineup, idx, rng)
        total_runs += inning_runs
    return total_runs


def simulate_n(
    lineup: list[Batter],
    n: int = 10_000,
    seed: int | None = None,
    innings: int = 9,
) -> SimResult:
    """Simulate ``n`` games and return aggregate statistics.

    Reproducible when ``seed`` is provided (uses ``np.random.default_rng``).
    """
    rng = np.random.default_rng(seed)
    results = np.empty(n, dtype=np.int32)
    for i in range(n):
        results[i] = simulate_game(lineup, rng, innings=innings)

    avg = float(results.mean())
    std = float(results.std(ddof=0))
    p10, p50, p90 = (int(np.percentile(results, q)) for q in (10, 50, 90))
    counts = np.bincount(results)
    distribution = {int(runs): int(c) for runs, c in enumerate(counts) if c > 0}
    return SimResult(
        avg_runs=avg,
        std=std,
        p10=p10,
        p50=p50,
        p90=p90,
        distribution=distribution,
    )
