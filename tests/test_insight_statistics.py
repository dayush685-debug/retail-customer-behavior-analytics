"""Tests for the statistical functions, using cases with known answers."""

import numpy as np
import pandas as pd
import pytest

from insight_statistics import holm, mean_difference, permutation_test

GROUPS = pd.Series(["a"] * 200 + ["b"] * 200)


def test_permutation_finds_a_real_difference():
    noise = pd.Series(np.random.default_rng(1).normal(0, 1, 400))
    _, p = permutation_test(noise + (GROUPS == "b"), GROUPS, np.random.default_rng(2))
    assert p < 0.001


def test_permutation_false_alarm_rate_is_about_five_percent(monkeypatch):
    monkeypatch.setattr("insight_statistics.SHUFFLES", 200)
    rng = np.random.default_rng(3)
    alarms = [permutation_test(pd.Series(rng.normal(size=400)), GROUPS, rng)[1] < 0.05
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
