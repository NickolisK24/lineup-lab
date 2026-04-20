"""24-state Markov transitions with base-to-base runner advancement.

State = (outs, runners) where runners is a 3-char string over {'0','1'}
indexed as 1B, 2B, 3B.  Outs in {0, 1, 2}; outs == 3 is the terminal
inning-ending state and is returned by ``transition`` without advancing.

Runner advancement model (MVP, deliberately simple):
    BB  -> force-advance only if needed; batter to 1B
    1B  -> every runner +1 base; batter to 1B
    2B  -> every runner +2 bases; batter to 2B
    3B  -> all runners score; batter to 3B
    HR  -> all runners and batter score
    OUT -> outs += 1; runners unchanged (no DP, no advance on fly)
"""
from __future__ import annotations

RUNNER_STATES: tuple[str, ...] = (
    "000",
    "100",
    "010",
    "001",
    "110",
    "101",
    "011",
    "111",
)

State = tuple[int, str]  # (outs, runners)
TERMINAL_OUTS = 3
INITIAL_STATE: State = (0, "000")


def _assert_valid(state: State) -> None:
    outs, runners = state
    if outs not in (0, 1, 2):
        raise ValueError(f"invalid outs in state: {state}")
    if runners not in RUNNER_STATES:
        raise ValueError(f"invalid runners in state: {state}")


def _advance(runners: str, bases: int) -> tuple[str, int]:
    """Push every current runner ahead by ``bases`` bases.

    Returns (new_runners, runs_from_runners) -- does NOT place the batter.
    """
    new = ["0", "0", "0"]
    runs = 0
    for i, flag in enumerate(runners):
        if flag == "0":
            continue
        # runner currently on base i+1 (1-indexed); advance i+1+bases
        target = (i + 1) + bases
        if target >= 4:
            runs += 1
        else:
            new[target - 1] = "1"
    return "".join(new), runs


def _walk(runners: str) -> tuple[str, int]:
    """BB: force-advance only when bases behind the batter are occupied."""
    r1, r2, r3 = runners[0], runners[1], runners[2]
    runs = 0
    if r1 == "1":
        # runner on 1B forced to 2B
        if r2 == "1":
            # runner on 2B forced to 3B
            if r3 == "1":
                # bases loaded: 3B scores
                runs += 1
            r3 = "1"
        r2 = "1"
    r1 = "1"  # batter takes 1B
    return r1 + r2 + r3, runs


def transition(state: State, outcome: str) -> tuple[State, int]:
    """Apply ``outcome`` to ``state``; return (new_state, runs_scored_this_PA).

    If the PA produces the third out, returns ``((3, runners_before_out), 0)``
    so the caller can detect inning-over via ``new_state[0] == TERMINAL_OUTS``.
    """
    _assert_valid(state)
    outs, runners = state

    if outcome == "OUT":
        new_outs = outs + 1
        if new_outs == TERMINAL_OUTS:
            return (TERMINAL_OUTS, runners), 0
        return (new_outs, runners), 0

    if outcome == "BB":
        new_runners, runs = _walk(runners)
        return (outs, new_runners), runs

    if outcome == "HR":
        runs_from_runners = runners.count("1")
        return (outs, "000"), runs_from_runners + 1

    if outcome == "1B":
        advanced, runs = _advance(runners, 1)
        # batter takes 1B
        new_runners = "1" + advanced[1:]
        return (outs, new_runners), runs

    if outcome == "2B":
        advanced, runs = _advance(runners, 2)
        new_runners = advanced[0] + "1" + advanced[2]
        return (outs, new_runners), runs

    if outcome == "3B":
        advanced, runs = _advance(runners, 3)
        new_runners = advanced[:2] + "1"
        return (outs, new_runners), runs

    raise ValueError(f"unknown outcome: {outcome!r}")
