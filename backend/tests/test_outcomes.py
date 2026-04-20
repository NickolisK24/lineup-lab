import numpy as np
import pytest

from app.sim.outcomes import (
    OUTCOMES,
    InvalidStatsError,
    OutcomeDist,
    outcome_dist_from_stats,
)


def test_probabilities_sum_to_one_and_are_non_negative():
    d = outcome_dist_from_stats(pa=600, bb=60, h=150, doubles=30, triples=3, hr=20)
    probs = d.probs
    assert probs.sum() == pytest.approx(1.0, abs=1e-12)
    assert (probs >= 0).all()
    # shape aligns with OUTCOMES
    assert probs.shape == (len(OUTCOMES),)


def test_formulas_match_spec():
    pa, bb, h, d, t, hr = 600, 60, 150, 30, 3, 20
    singles = h - d - t - hr
    dist = outcome_dist_from_stats(pa, bb, h, d, t, hr).as_dict()
    assert dist["BB"] == pytest.approx(bb / pa)
    assert dist["1B"] == pytest.approx(singles / pa)
    assert dist["2B"] == pytest.approx(d / pa)
    assert dist["3B"] == pytest.approx(t / pa)
    assert dist["HR"] == pytest.approx(hr / pa)
    assert dist["OUT"] == pytest.approx(
        1 - (bb + singles + d + t + hr) / pa
    )


def test_rejects_negative_singles():
    # More XBH than hits -> singles < 0
    with pytest.raises(InvalidStatsError):
        outcome_dist_from_stats(pa=600, bb=60, h=10, doubles=20, triples=0, hr=5)


def test_rejects_zero_pa():
    with pytest.raises(InvalidStatsError):
        outcome_dist_from_stats(pa=0, bb=0, h=0, doubles=0, triples=0, hr=0)


def test_rejects_impossible_total_above_one():
    # bb alone exceeds pa -> p_BB > 1, p_OUT < 0
    with pytest.raises(InvalidStatsError):
        outcome_dist_from_stats(pa=100, bb=150, h=10, doubles=0, triples=0, hr=0)


def test_sample_matches_distribution_over_many_draws():
    rng = np.random.default_rng(42)
    d = outcome_dist_from_stats(pa=600, bb=60, h=150, doubles=30, triples=3, hr=20)
    n = 200_000
    draws = np.array([OUTCOMES.index(d.sample(rng)) for _ in range(n)])
    observed = np.bincount(draws, minlength=len(OUTCOMES)) / n
    # 3-sigma tolerance per bucket
    assert np.allclose(observed, d.probs, atol=0.01)


def test_outcome_dist_is_frozen():
    d = OutcomeDist(probs=np.array([0.1, 0.1, 0.1, 0.1, 0.1, 0.5]))
    with pytest.raises(Exception):
        d.probs = np.zeros(6)  # type: ignore[misc]
