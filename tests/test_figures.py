"""Check that the charts show the numbers they claim to show."""

import matplotlib.pyplot as plt
import pandas as pd
import pytest

import make_figures as mf


@pytest.fixture
def df() -> pd.DataFrame:
    n = 400
    levels = {c: [v[i % len(v)] for i in range(n)] for c, v in mf.SPEND_LEVELS.items()}
    return pd.DataFrame({
        **levels, "customer_id": range(1, n + 1),
        "purchase_amount": [20 + i % 80 for i in range(n)],
        "previous_purchases": [1 + i % 50 for i in range(n)],
        "discount_applied": ["Yes"] * 100 + ["No"] * 300,
        "subscription_status": ["Yes", "No"] * 200,
    })


@pytest.fixture(autouse=True)
def close_figures():
    yield
    plt.close("all")


def test_spend_chart_marks_the_calculated_gap(df):
    ax = mf.spend_differences(df).axes[0]
    labels = [t.get_text() for t in ax.get_yticklabels()]
    assert labels[0] == "Female" and "Male" not in labels
    points = [line.get_xdata()[0] for line in ax.lines if line.get_marker() == "o"]
    spend = df.groupby("gender")["purchase_amount"].mean()
    assert points[0] == pytest.approx(spend["Female"] - spend["Male"])
    assert len(points) == len(labels)


def test_block_chart_shows_scattered_members_as_separate_runs(df):
    ax = mf.file_blocks(df).axes[0]
    runs = [len(c.patches) for c in ax.containers]
    # Background and runs alternate: gender alternates, discounts are one block.
    assert runs == [1, 200, 1, 1, 1, 200]


def test_histogram_counts_every_customer(df):
    ax = mf.previous_purchases(df).axes[0]
    assert sum(p.get_height() for p in ax.patches) == len(df)
