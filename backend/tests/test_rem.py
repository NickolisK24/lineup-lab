from app.sim.markov import RUNNER_STATES
from app.sim.rem import REM, expected_runs


def test_all_24_states_present():
    assert len(REM) == 24
    for outs in (0, 1, 2):
        for r in RUNNER_STATES:
            assert (outs, r) in REM


def test_monotone_in_outs_for_each_runner_state():
    # More outs == less expected runs remaining from the same runner state.
    for r in RUNNER_STATES:
        assert REM[(0, r)] > REM[(1, r)] > REM[(2, r)]


def test_more_runners_raise_expectation():
    for outs in (0, 1, 2):
        assert REM[(outs, "111")] > REM[(outs, "000")]
        assert REM[(outs, "001")] > REM[(outs, "000")]


def test_bases_empty_zero_out_matches_league_average_inning():
    # ~0.48 runs/inning at the seed, consistent with published tables.
    assert 0.45 <= expected_runs((0, "000")) <= 0.52
