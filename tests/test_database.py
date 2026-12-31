"""Tests against the live database. Skipped when it is not reachable."""

import pandas as pd
import pytest
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError, OperationalError, ProgrammingError

import load_to_postgres as loader
from database import get_engine, read_named_queries
from dataset import CLEAN_PATH, ROOT, load_clean

QUERIES = read_named_queries(ROOT / "sql" / "business_analysis.sql")


@pytest.fixture(scope="module")
def reader():
    try:
        with get_engine("reader").connect() as connection:
            yield connection
    except (OperationalError, RuntimeError) as error:
        pytest.skip(f"Database not available: {type(error).__name__}")


@pytest.fixture(scope="module")
def df() -> pd.DataFrame:
    if not CLEAN_PATH.exists():
        pytest.skip("Run src/run_pipeline.py first")
    return load_clean()


def run(reader, name: str) -> pd.DataFrame:
    return pd.read_sql(text(QUERIES[name]), reader)


def test_every_cell_matches_the_csv(reader, df):
    assert loader.count_differences(df, reader) == 0


def test_validation_queries_pass(reader):
    assert loader.failed_checks(reader) == []


def test_reader_cannot_change_data(reader):
    # Lift the role's read-only default to prove that permissions alone block it.
    reader.rollback()
    reader.execute(text("SET TRANSACTION READ WRITE"))
    with pytest.raises(ProgrammingError, match="permission denied"):
        reader.execute(text("DELETE FROM customer"))
    reader.rollback()


@pytest.mark.parametrize("column, bad_value", [
    ("age", 5), ("purchase_amount", 0), ("review_rating", 6),
    ("gender", "'Unknown'"), ("location", "NULL"), ("customer_id", 2),
])
@pytest.mark.usefixtures("reader")
def test_constraints_reject_bad_values(column, bad_value):
    statement = text(f"UPDATE customer SET {column} = {bad_value} WHERE customer_id = 1")
    with get_engine("owner").connect() as owner, pytest.raises(IntegrityError):
        owner.execute(statement)  # Never committed.


# Each query is compared with a separate pandas calculation.

@pytest.mark.parametrize("name, column", [
    ("q01_purchase_value_by_gender", "gender"),
    ("q05_subscription_summary", "subscription_status"),
    ("q10_purchase_value_by_age_group", "age_group"),
    ("s02_purchase_value_by_category", "category"),
])
def test_purchase_value_breakdowns(reader, df, name, column):
    result = run(reader, name).set_index(column)
    grouped = df.groupby(column)["purchase_amount"]
    assert result["purchase_value"].to_dict() == grouped.sum().to_dict()
    assert result["average_purchase"].to_dict() == pytest.approx(
        grouped.mean().to_dict(), abs=0.0051)
    assert result["purchase_value"].sum() == df["purchase_amount"].sum()


def test_q02_discounted_at_or_above_average(reader, df):
    expected = df[(df["discount_applied"] == "Yes")
                  & (df["purchase_amount"] >= df["purchase_amount"].mean())]
    result = run(reader, "q02_discounted_customers_at_or_above_average")
    assert set(result["customer_id"]) == set(expected["customer_id"])


def test_q03_top_rated(reader, df):
    means = df.groupby("item_purchased")["review_rating"].mean()
    result = run(reader, "q03_top_rated_products").set_index("item_purchased")
    assert list(result.index) == list(means.nlargest(5).index)
    assert result["average_rating"].to_dict() == pytest.approx(
        means.nlargest(5).to_dict(), abs=0.00051)


def test_q04_shipping(reader, df):
    means = df.groupby("shipping_type")["purchase_amount"].mean()[["Express", "Standard"]]
    result = run(reader, "q04_express_versus_standard_shipping").set_index("shipping_type")
    assert result["average_purchase"].to_dict() == pytest.approx(means.to_dict(), abs=0.0051)


def test_q06_discount_rate(reader, df):
    rates = df["discount_applied"].eq("Yes").groupby(df["item_purchased"]).mean() * 100
    result = run(reader, "q06_products_with_highest_discount_rate")
    assert list(result["item_purchased"]) == list(rates.nlargest(5).index)


def test_q07_segments_include_the_empty_one(reader, df):
    result = run(reader, "q07_customer_segments").set_index("segment")["customers"]
    expected = df["customer_segment"].value_counts().reindex(result.index, fill_value=0)
    assert result.to_dict() == expected.to_dict()
    assert result["First-Time"] == 0
    assert result.sum() == len(df)  # Every customer falls in exactly one segment.


def test_q08_top_three(reader, df):
    counts = df.groupby(["category", "item_purchased"]).size().rename("purchases").reset_index()
    counts = counts.sort_values(["category", "purchases", "item_purchased"],
                                ascending=[True, False, True])
    expected = counts.groupby("category").head(3)
    result = run(reader, "q08_top_three_products_per_category")
    columns = ["category", "item_purchased", "purchases"]
    assert result[columns].values.tolist() == expected[columns].values.tolist()


def test_q09_repeat_buyers(reader, df):
    expected = df[df["previous_purchases"] > 5].groupby("subscription_status").size()
    result = run(reader, "q09_repeat_buyers_by_subscription").set_index("subscription_status")
    assert result["repeat_buyers"].to_dict() == expected.to_dict()


def test_supporting_queries(reader, df):
    men = df[(df["gender"] == "Male") & (df["discount_applied"] == "Yes")]
    result = run(reader, "s01_subscription_comparison_among_discounted_men")
    assert result.set_index("subscription_status")["customers"].to_dict() == (
        men.groupby("subscription_status").size().to_dict())
    frequency = run(reader, "s03_purchase_frequency")
    assert frequency.set_index("typical_interval_days")["customers"].to_dict() == (
        df.groupby("purchase_frequency_days").size().to_dict())


def test_category_purchases_per_product(reader, df):
    grouped = df.groupby("category")
    expected = grouped.size() / grouped["item_purchased"].nunique()
    result = run(reader, "s02_purchase_value_by_category").set_index("category")
    assert result["purchases_per_product"].to_dict() == pytest.approx(expected.to_dict(), abs=0.051)


def test_headline_totals(reader, df):
    row = run(reader, "s04_headline_totals").iloc[0]
    assert (row["purchases"], row["purchase_value"]) == (len(df), df["purchase_amount"].sum())
    assert row["average_purchase"] == pytest.approx(df["purchase_amount"].mean(), abs=0.0051)
    assert row["discounted_pct"] == pytest.approx(
        100 * df["discount_applied"].eq("Yes").mean(), abs=0.051)


def test_discounts_among_men(reader, df):
    men = df[df["gender"] == "Male"].groupby("discount_applied")["purchase_amount"]
    result = run(reader, "s05_discount_comparison_among_men").set_index("discount_applied")
    assert result["purchase_value"].to_dict() == men.sum().to_dict()
    assert result["average_purchase"].to_dict() == pytest.approx(men.mean().to_dict(), abs=0.0051)
