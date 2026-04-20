"""Seeded Run Expectancy Matrix.

Values are approximate league-average run expectancy (runs scored from this
state to the end of the inning) drawn from Tom Tango's 2010-2015 RE24 tables
(see ``https://www.tangotiger.net/re24.html``). Used only in tests to
sanity-check simulator output -- the simulator itself never reads this file.

The 24 keys are (outs, runners) with runners indexed as '1B2B3B'.
"""
from __future__ import annotations

from app.sim.markov import State

REM: dict[State, float] = {
    # --- 0 outs ---
    (0, "000"): 0.481,
    (0, "100"): 0.859,
    (0, "010"): 1.100,
    (0, "001"): 1.350,
    (0, "110"): 1.437,
    (0, "101"): 1.784,
    (0, "011"): 1.964,
    (0, "111"): 2.292,
    # --- 1 out ---
    (1, "000"): 0.254,
    (1, "100"): 0.509,
    (1, "010"): 0.664,
    (1, "001"): 0.950,
    (1, "110"): 0.884,
    (1, "101"): 1.130,
    (1, "011"): 1.376,
    (1, "111"): 1.541,
    # --- 2 outs ---
    (2, "000"): 0.098,
    (2, "100"): 0.224,
    (2, "010"): 0.319,
    (2, "001"): 0.387,
    (2, "110"): 0.429,
    (2, "101"): 0.492,
    (2, "011"): 0.580,
    (2, "111"): 0.752,
}


def expected_runs(state: State) -> float:
    """Return league-average expected runs remaining from ``state``."""
    return REM[state]
