"""Derive analytical features from the cleaned dataset."""

import pandas as pd

AGE_GROUP_LABELS = ["Young Adult", "Adult", "Middle-Aged", "Senior"]
SEGMENT_LABELS = ["First-Time", "New", "Returning", "Loyal"]

# Business definitions taken from the brief, not derived from the data.
LOYAL_ABOVE = 10  # Previous purchases.
REPEAT_BUYER_ABOVE = 5  # Previous purchases.

# Representative intervals, not observed gaps between purchases.
FREQUENCY_DAYS = {
    "Weekly": 7,
    "Fortnightly": 14,
    "Bi-Weekly": 14,  # Assumed to mean every two weeks, not twice a week.
    "Monthly": 30,
    "Quarterly": 90,
    "Every 3 Months": 90,
    "Annually": 365,
}


def add_age_group(df: pd.DataFrame) -> pd.DataFrame:
    """Split customers into four age groups of roughly equal size.

    Repeated quartile boundaries raise an error. Dropping them would leave fewer
    than four groups and attach the labels to the wrong ages.
    """
    edges = df["age"].quantile([0, 0.25, 0.5, 0.75, 1])
    if edges.duplicated().any():
        raise ValueError(f"Age quartile boundaries repeat: {edges.tolist()}")
    return df.assign(age_group=pd.qcut(df["age"], q=4, labels=AGE_GROUP_LABELS))


def add_purchase_frequency_days(df: pd.DataFrame) -> pd.DataFrame:
    """Map each frequency label to a representative number of days."""
    unknown = set(df["frequency_of_purchases"].unique()) - set(FREQUENCY_DAYS)
    if unknown:
        raise ValueError(f"Frequency labels without a mapping: {unknown}")
    days = df["frequency_of_purchases"].map(FREQUENCY_DAYS).astype("int64")
    return df.assign(purchase_frequency_days=days)


def add_customer_segment(df: pd.DataFrame) -> pd.DataFrame:
    """Segment by previous purchases: 0, 1, 2 to 10, and more than 10.

    The bins leave no gaps, so every valid count falls in exactly one segment.
    """
    previous = df["previous_purchases"]
    if previous.isna().any() or (previous < 0).any():
        raise ValueError("previous_purchases must be present and not negative")
    segment = pd.cut(
        previous, bins=[-1, 0, 1, LOYAL_ABOVE, float("inf")], labels=SEGMENT_LABELS
    )
    return df.assign(customer_segment=segment)


def add_features(df: pd.DataFrame) -> pd.DataFrame:
    """Add every engineered column."""
    return (
        df.pipe(add_age_group)
        .pipe(add_purchase_frequency_days)
        .pipe(add_customer_segment)
    )
