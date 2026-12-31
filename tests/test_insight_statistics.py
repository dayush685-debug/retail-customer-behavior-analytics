"""Tests for the statistical functions, using cases with known answers."""

import numpy as np
import pandas as pd
import pytest

from insight_statistics import (
    detectable_difference,
    holm,
    is_leading_block,
    mean_difference,
    permutation_test,
    uniform_p_value,
)

GROUPS = pd.Series(["a"] * 200 + ["b"] * 200)


def test_permutation_finds_a_real_difference():
    noise = pd.Series(np.random.default_rng(1).normal(0, 1, 400))
    _, p = permutation_test(noise + (GROUPS == "b"), GROUPS, np.random.default_rng(2))
    assert p < 0.001


def test_permutation_false_alarm_rate_is_about_five_percent():
    rng = np.random.default_rng(3)
    alarms = [permutation_test(pd.Series(rng.normal(size=400)), GROUPS, rng, shuffles=200)[1] < 0.05
              for _ in range(300)]
    assert 0.02 < np.mean(alarms) < 0.09


def test_holm_matches_a_worked_example():
    assert holm([0.01, 0.04, 0.03]) == pytest.approx([0.03, 0.06, 0.06])


def test_holm_never_exceeds_one():
    assert max(holm([0.5, 0.9, 0.8])) == 1.0


def test_mean_difference_interval_is_centred():
    difference, low, high = mean_difference(pd.Series([3.0, 5, 7]), pd.Series([1.0, 2, 3]))
    assert difference == pytest.approx(3.0)
    assert (low + high) / 2 == pytest.approx(3.0)


def test_detectable_difference_has_the_promised_power():
    """Simulate the smallest detectable gap and count how often it is found."""
    rng = np.random.default_rng(4)
    gap = detectable_difference(10, 300, 200)
    found = 0
    for _ in range(2_000):
        a, b = rng.normal(gap, 10, 300), rng.normal(0, 10, 200)
        _, low, _ = mean_difference(pd.Series(a), pd.Series(b))
        found += low > 0
    assert found / 2_000 == pytest.approx(0.80, abs=0.04)


def test_uniform_check_separates_even_from_skewed_counts():
    rng = np.random.default_rng(5)
    even = pd.Series(rng.integers(1, 51, 3_900))
    skewed = pd.Series(np.clip(rng.geometric(0.1, 3_900), 1, 50))
    assert uniform_p_value(even, 1, 50, rng) > 0.05
    assert uniform_p_value(skewed, 1, 50, rng) < 0.001


@pytest.mark.parametrize("member, expected", [
    ([True, True, False, False], True),
    ([True, False, True, False], False),
    ([False, False, False, False], False),
])
def test_leading_block(member, expected):
    assert is_leading_block(pd.Series([1, 2, 3, 4]), pd.Series(member)) is expected
