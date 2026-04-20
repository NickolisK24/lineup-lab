import pytest

from app.sim.markov import (
    INITIAL_STATE,
    RUNNER_STATES,
    TERMINAL_OUTS,
    transition,
)


# --- OUT --------------------------------------------------------------------

@pytest.mark.parametrize("runners", RUNNER_STATES)
def test_out_increments_outs_and_preserves_runners(runners):
    (new_outs, new_runners), runs = transition((0, runners), "OUT")
    assert new_outs == 1
    assert new_runners == runners
    assert runs == 0


@pytest.mark.parametrize("runners", RUNNER_STATES)
def test_third_out_terminates_inning(runners):
    (new_outs, new_runners), runs = transition((2, runners), "OUT")
    assert new_outs == TERMINAL_OUTS
    assert runs == 0
    # runners-before-out preserved so caller can inspect LOB
    assert new_runners == runners


# --- HR ---------------------------------------------------------------------

def test_hr_empty_scores_one():
    (state, runs) = transition((0, "000"), "HR")
    assert state == (0, "000")
    assert runs == 1


def test_hr_bases_loaded_scores_four():
    (state, runs) = transition((1, "111"), "HR")
    assert state == (1, "000")
    assert runs == 4


def test_hr_bases_loaded_two_outs():
    (state, runs) = transition((2, "111"), "HR")
    assert state == (2, "000")
    assert runs == 4


# --- BB ---------------------------------------------------------------------

def test_bb_empty_puts_batter_on_first():
    (state, runs) = transition((0, "000"), "BB")
    assert state == (0, "100")
    assert runs == 0


def test_bb_runner_on_first_only_forced_to_second():
    (state, runs) = transition((1, "100"), "BB")
    assert state == (1, "110")
    assert runs == 0


def test_bb_runner_on_second_only_not_forced():
    (state, runs) = transition((0, "010"), "BB")
    assert state == (0, "110")
    assert runs == 0


def test_bb_first_and_third_runner_on_third_stays():
    (state, runs) = transition((0, "101"), "BB")
    assert state == (0, "111")
    assert runs == 0


def test_bb_bases_loaded_forces_in_run():
    (state, runs) = transition((0, "111"), "BB")
    assert state == (0, "111")
    assert runs == 1


def test_bb_bases_loaded_two_outs_still_one_run():
    (state, runs) = transition((2, "111"), "BB")
    assert state == (2, "111")
    assert runs == 1


# --- 1B ---------------------------------------------------------------------

def test_single_empty():
    assert transition((0, "000"), "1B") == ((0, "100"), 0)


def test_single_runner_on_first_goes_to_second():
    assert transition((0, "100"), "1B") == ((0, "110"), 0)


def test_single_runner_on_second_scores():
    # base-to-base: 2B -> 3B only (one base). spec says every runner +1.
    assert transition((0, "010"), "1B") == ((0, "101"), 0)


def test_single_runner_on_third_scores():
    assert transition((0, "001"), "1B") == ((0, "100"), 1)


def test_single_bases_loaded_zero_outs():
    # runners: 1B->2B, 2B->3B, 3B->home; batter->1B
    assert transition((0, "111"), "1B") == ((0, "111"), 1)


def test_single_bases_loaded_two_outs():
    assert transition((2, "111"), "1B") == ((2, "111"), 1)


# --- 2B ---------------------------------------------------------------------

def test_double_empty():
    assert transition((0, "000"), "2B") == ((0, "010"), 0)


def test_double_runner_on_first_to_third():
    assert transition((0, "100"), "2B") == ((0, "011"), 0)


def test_double_runner_on_second_scores():
    assert transition((0, "010"), "2B") == ((0, "010"), 1)


def test_double_bases_loaded_zero_outs():
    # 1B->3B, 2B->home, 3B->home, batter->2B
    assert transition((0, "111"), "2B") == ((0, "011"), 2)


def test_double_bases_loaded_two_outs():
    assert transition((2, "111"), "2B") == ((2, "011"), 2)


# --- 3B ---------------------------------------------------------------------

def test_triple_empty():
    assert transition((0, "000"), "3B") == ((0, "001"), 0)


def test_triple_runner_on_first_scores():
    assert transition((0, "100"), "3B") == ((0, "001"), 1)


def test_triple_bases_loaded_zero_outs():
    assert transition((0, "111"), "3B") == ((0, "001"), 3)


def test_triple_bases_loaded_two_outs():
    assert transition((2, "111"), "3B") == ((2, "001"), 3)


# --- misc -------------------------------------------------------------------

def test_initial_state_is_zero_outs_no_runners():
    assert INITIAL_STATE == (0, "000")


def test_unknown_outcome_raises():
    with pytest.raises(ValueError):
        transition((0, "000"), "SB")
