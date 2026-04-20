"""Per-plate-appearance outcome probabilities derived from a slash line.

All outs (including strikeouts) are collapsed into a single ``OUT`` bucket for
the MVP. Platoon splits and sprint speed are v2 concerns.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

OUTCOMES: tuple[str, ...] = ("BB", "1B", "2B", "3B", "HR", "OUT")
OUTCOME_INDEX: dict[str, int] = {name: i for i, name in enumerate(OUTCOMES)}


class InvalidStatsError(ValueError):
    """Raised when a slash line produces negative or non-normalized probs."""


@dataclass(frozen=True, slots=True)
class OutcomeDist:
    """Probabilities of each PA outcome for a single batter.

    Stored as a numpy array aligned with ``OUTCOMES`` for fast vectorized sampling.
    """

    probs: np.ndarray  # shape (6,), sums to 1.0

    def sample(self, rng: np.random.Generator) -> str:
        idx = int(rng.choice(6, p=self.probs))
        return OUTCOMES[idx]

    def as_dict(self) -> dict[str, float]:
        return {name: float(self.probs[i]) for name, i in OUTCOME_INDEX.items()}


def outcome_dist_from_stats(
    pa: int, bb: int, h: int, doubles: int, triples: int, hr: int
) -> OutcomeDist:
    """Build an ``OutcomeDist`` from raw season counts.

    Formulas (MVP):
        p_BB  = BB / PA
        p_HR  = HR / PA
        p_3B  = 3B / PA
        p_2B  = 2B / PA
        p_1B  = (H - 2B - 3B - HR) / PA
        p_OUT = 1 - sum(others)

    Raises ``InvalidStatsError`` if any probability is negative or the sum
    deviates from 1 by more than 1e-9. We refuse to silently coerce bad inputs.
    """
    if pa <= 0:
        raise InvalidStatsError(f"PA must be positive; got {pa}")
    singles = h - doubles - triples - hr
    if singles < 0:
        raise InvalidStatsError(
            f"hits ({h}) < 2B+3B+HR ({doubles + triples + hr}); bad stat line"
        )

    probs = np.array(
        [
            bb / pa,
            singles / pa,
            doubles / pa,
            triples / pa,
            hr / pa,
            0.0,  # OUT, filled below
        ],
        dtype=np.float64,
    )
    probs[OUTCOME_INDEX["OUT"]] = 1.0 - probs[:-1].sum()

    if (probs < 0).any():
        raise InvalidStatsError(f"negative probability in {probs.tolist()}")
    total = probs.sum()
    if abs(total - 1.0) > 1e-9:
        raise InvalidStatsError(f"probabilities sum to {total}, not 1.0")

    return OutcomeDist(probs=probs)
