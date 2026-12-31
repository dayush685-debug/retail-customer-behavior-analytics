"""Tests for cleaning rules, engineered features and the real dataset."""

import pandas as pd
import pytest

import data_cleaning as dc
import dataset as ds
import feature_engineering as fe
import run_pipeline as rp
import validation as v

needs_data = pytest.mark.skipif(not ds.RAW_PATH.exists(), reason="raw dataset not downloaded")


@pytest.fixture
def sample() -> pd.DataFrame:
    """Eight valid rows with raw headers; customer 3 has no rating."""
    n = 8
    return pd.DataFrame({
        "Customer ID": range(1, n + 1),
        "Age": [18, 25, 32, 40, 45, 50, 60, 70],
        "Gender": ["Male", "Female"] * 4,
        "Item Purchased": ["Shirt"] * 4 + ["Boots"] * 4,
        "Category": ["Clothing"] * 4 + ["Footwear"] * 4,
        "Purchase Amount (USD)": [20, 30, 40, 50, 60, 70, 80, 90],
        "Location": ["Ohio"] * n,
        "Size": ["M"] * n,
        "Color": ["Red"] * n,
        "Season": ["Fall"] * n,
        "Review Rating": [2.0, 3.0, None, 5.0, 1.0, 1.0, 1.0, 1.0],
        "Subscription Status": ["Yes", "No"] * 4,
        "Shipping Type": ["Express"] * n,
        "Discount Applied": ["Yes", "No"] * 4,
        "Promo Code Used": ["Yes", "No"] * 4,
        "Previous Purchases": [0, 1, 2, 10, 11, 20, 30, 50],
        "Payment Method": ["Cash"] * n,
        "Frequency of Purchases": ["Weekly"] * n,
    })


@pytest.fixture(scope="module")
def real():
    raw = dc.load_raw(ds.RAW_PATH)
    cleaned, summary = dc.clean(raw)
    return dc.standardize_columns(raw), fe.add_features(cleaned), summary


# Cleaning rules

def test_headers_become_snake_case():
    assert dc.to_snake_case(" Purchase Amount (USD) ") == "purchase_amount_usd"


def test_missing_column_is_rejected(sample):
    with pytest.raises(ValueError, match="Unexpected schema"):
        dc.clean(sample.drop(columns="Age"))


def test_text_in_numeric_column_is_rejected(sample):
    sample["Age"] = sample["Age"].astype(object)
    sample.loc[0, "Age"] = "eighteen"
    with pytest.raises(TypeError, match="age"):
        dc.clean(sample)


def test_rating_uses_own_category_median_and_is_flagged(sample):
    cleaned, summary = dc.clean(sample)
    row = cleaned.set_index("customer_id").loc[3]
    assert row["review_rating"] == 3.0  # Clothing median; the overall median is 1.0.
    assert row["is_rating_imputed"]
    assert summary.ratings_imputed == cleaned["is_rating_imputed"].sum() == 1


def test_category_without_ratings_is_rejected(sample):
    sample.loc[sample["Category"] == "Clothing", "Review Rating"] = None
    with pytest.raises(ValueError, match="no observed ratings"):
        dc.clean(sample)


def test_other_missing_values_are_rejected(sample):
    sample.loc[0, "Location"] = None
    with pytest.raises(ValueError, match="location"):
        dc.clean(sample)


def test_exact_duplicate_is_removed_and_counted(sample):
    cleaned, summary = dc.clean(pd.concat([sample, sample.iloc[[0]]], ignore_index=True))
    assert (len(cleaned), summary.duplicates_removed) == (8, 1)


def test_same_id_with_different_details_is_rejected(sample):
    sample.loc[1, "Customer ID"] = 1
    with pytest.raises(ValueError, match="Conflicting"):
        dc.clean(sample)


def test_identical_purchases_by_different_customers_are_kept(sample):
    twin = sample.iloc[[0]].assign(**{"Customer ID": 9})
    cleaned, _ = dc.clean(pd.concat([sample, twin], ignore_index=True))
    assert len(cleaned) == 9


def test_promo_is_kept_when_it_differs(sample):
    sample.loc[0, "Promo Code Used"] = "No"
    cleaned, summary = dc.clean(sample)
    assert "promo_code_used" in cleaned and not summary.promo_column_dropped


def test_cleaning_does_not_modify_its_input(sample):
    original = sample.copy(deep=True)
    dc.clean(sample)
    pd.testing.assert_frame_equal(sample, original)


# Features

@pytest.mark.parametrize("previous, expected", [
    (0, "First-Time"), (1, "New"), (2, "Returning"),
    (10, "Returning"), (11, "Loyal"), (500, "Loyal"),
])
def test_segment_boundaries(previous, expected):
    df = fe.add_customer_segment(pd.DataFrame({"previous_purchases": [previous]}))
    assert df["customer_segment"].iloc[0] == expected


def test_negative_previous_purchases_are_rejected():
    with pytest.raises(ValueError, match="not negative"):
        fe.add_customer_segment(pd.DataFrame({"previous_purchases": [-1]}))


def test_repeated_age_boundaries_are_rejected():
    with pytest.raises(ValueError, match="repeat"):
        fe.add_age_group(pd.DataFrame({"age": [30] * 9 + [40]}))


def test_unknown_frequency_is_rejected():
    with pytest.raises(ValueError, match="Daily"):
        fe.add_purchase_frequency_days(pd.DataFrame({"frequency_of_purchases": ["Daily"]}))


# The checks must be able to fail

@pytest.mark.parametrize("column, bad_value, check_name", [
    ("age", 17, "Age is 18 to 100"),
    ("purchase_amount", 0, "Purchase amount is positive"),
    ("review_rating", 5.1, "Review rating is 1 to 5"),
    ("previous_purchases", -1, "Previous purchases is not negative"),
    ("location", "Atlantis", "Location is a US state"),
    ("gender", "male", "Valid values: gender"),
    ("customer_id", 2, "Customer IDs are unique"),
    ("category", "Footwear", "Each item has one category"),
])
def test_quality_checks_detect_bad_values(sample, column, bad_value, check_name):
    cleaned, _ = dc.clean(sample)
    cleaned.loc[0, column] = bad_value
    failed = {c.name for c in v.check_quality(cleaned) if not c.passed}
    assert check_name in failed


def test_reconciliation_detects_a_changed_value(sample):
    before = dc.standardize_columns(sample)
    cleaned, _ = dc.clean(sample)
    assert all(c.passed for c in v.check_reconciliation(before, cleaned))
    cleaned.loc[0, "purchase_amount"] += 1
    assert not all(c.passed for c in v.check_reconciliation(before, cleaned))


def test_feature_checks_detect_a_wrong_segment(sample):
    cleaned, _ = dc.clean(sample)
    df = fe.add_features(cleaned)
    assert all(c.passed for c in v.check_features(df))
    df.loc[0, "customer_segment"] = "Loyal"
    assert not all(c.passed for c in v.check_features(df))


# Real dataset

@needs_data
def test_raw_file_is_the_documented_version():
    rp.verify_raw_file(ds.RAW_PATH)


@needs_data
def test_real_data_passes_every_check(real):
    before, after, _ = real
    checks = (v.check_quality(after) + v.check_features(after)
              + v.check_reconciliation(before, after))
    assert [c for c in checks if not c.passed] == []


@needs_data
def test_real_data_matches_known_totals(real):
    _, after, summary = real
    assert after.shape == (3900, 21)
    assert after["purchase_amount"].sum() == 233_081
    assert summary.ratings_imputed == 37
    assert summary.promo_column_dropped


@needs_data
@pytest.mark.skipif(not ds.CLEAN_PATH.exists(), reason="pipeline has not been run")
def test_saved_csv_matches_a_fresh_run(real):
    _, after, _ = real
    expected = after.to_csv(index=False, lineterminator="\n").encode("utf-8")
    assert ds.CLEAN_PATH.read_bytes() == expected
