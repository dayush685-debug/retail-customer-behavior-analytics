"""Data quality checks for the raw and cleaned datasets."""

from dataclasses import dataclass

import pandas as pd

from feature_engineering import AGE_GROUP_LABELS, FREQUENCY_DAYS

ALLOWED_VALUES = {
    "gender": {"Male", "Female"},
    "category": {"Clothing", "Accessories", "Footwear", "Outerwear"},
    "size": {"S", "M", "L", "XL"},
    "season": {"Spring", "Summer", "Fall", "Winter"},
    "subscription_status": {"Yes", "No"},
    "discount_applied": {"Yes", "No"},
    "shipping_type": {
        "Free Shipping", "Standard", "Store Pickup", "Next Day Air",
        "Express", "2-Day Shipping",
    },
    "payment_method": {
        "PayPal", "Credit Card", "Cash", "Debit Card", "Venmo", "Bank Transfer",
    },
    "frequency_of_purchases": set(FREQUENCY_DAYS),
}
US_STATES = {
    "Alabama", "Alaska", "Arizona", "Arkansas", "California", "Colorado", "Connecticut",
    "Delaware", "Florida", "Georgia", "Hawaii", "Idaho", "Illinois", "Indiana", "Iowa",
    "Kansas", "Kentucky", "Louisiana", "Maine", "Maryland", "Massachusetts", "Michigan",
    "Minnesota", "Mississippi", "Missouri", "Montana", "Nebraska", "Nevada",
    "New Hampshire", "New Jersey", "New Mexico", "New York", "North Carolina",
    "North Dakota", "Ohio", "Oklahoma", "Oregon", "Pennsylvania", "Rhode Island",
    "South Carolina", "South Dakota", "Tennessee", "Texas", "Utah", "Vermont",
    "Virginia", "Washington", "West Virginia", "Wisconsin", "Wyoming",
}


@dataclass(frozen=True)
class Check:
    """One check and the number of rows or values that failed it."""

    name: str
    failures: int

    @property
    def passed(self) -> bool:
        return self.failures == 0


def check_quality(df: pd.DataFrame) -> list[Check]:
    """Check a dataset with standardized column names, before or after cleaning.

    Missing values fail only the missing-value check, so problems are not
    counted twice.
    """
    rating = df["review_rating"].dropna()
    checks = [
        Check("No missing values", int(df.isna().sum().sum())),
        Check("No duplicate rows", int(df.duplicated().sum())),
        Check("Customer IDs are unique", int(df["customer_id"].duplicated().sum())),
        Check("Age is 18 to 100", int((~df["age"].between(18, 100)).sum())),
        Check("Purchase amount is positive", int((df["purchase_amount"] <= 0).sum())),
        Check("Review rating is 1 to 5", int((~rating.between(1, 5)).sum())),
        Check("Previous purchases is not negative",
              int((df["previous_purchases"] < 0).sum())),
        Check("Location is a US state", int((~df["location"].isin(US_STATES)).sum())),
        Check("Each item has one category",
              int((df.groupby("item_purchased")["category"].nunique() > 1).sum())),
    ]
    checks += [
        Check(f"Valid values: {column}", int((~df[column].isin(allowed)).sum()))
        for column, allowed in ALLOWED_VALUES.items()
    ]
    return checks


def _expected_segment(previous: int) -> str:
    """Restate the segment rule with literal limits, independently of the pipeline."""
    if previous == 0:
        return "First-Time"
    if previous == 1:
        return "New"
    return "Returning" if previous <= 10 else "Loyal"


def check_features(df: pd.DataFrame) -> list[Check]:
    """Check engineered columns against independently calculated values."""
    ages = df.groupby("age_group", observed=False)["age"].agg(["min", "max"])
    ages = ages.reindex(AGE_GROUP_LABELS)
    overlaps = int((ages["min"].iloc[1:].values <= ages["max"].iloc[:-1].values).sum())
    shares = df["age_group"].value_counts(normalize=True)
    segments = df["previous_purchases"].map(_expected_segment)
    days = df["frequency_of_purchases"].map(FREQUENCY_DAYS)
    return [
        Check("Age groups are in order without overlap",
              overlaps + int(ages.isna().any(axis=None))),
        Check("Each age group holds 20% to 30% of customers",
              int((~shares.between(0.20, 0.30)).sum())),
        Check("Segments follow the documented rule",
              int((df["customer_segment"].astype(str) != segments).sum())),
        Check("Frequency days follow the mapping",
              int((df["purchase_frequency_days"] != days).sum())),
    ]


def check_reconciliation(before: pd.DataFrame, after: pd.DataFrame) -> list[Check]:
    """Confirm that cleaning changed only what it was meant to change.

    `before` has standardized column names but is otherwise untouched.
    """
    left = before.drop_duplicates().set_index("customer_id").sort_index()
    right = after.set_index("customer_id").sort_index()
    if not left.index.equals(right.index):
        changed = len(left.index.symmetric_difference(right.index))
        return [Check("Same customers before and after", max(changed, 1))]
    shared = [c for c in left.columns if c in right.columns and c != "review_rating"]
    observed = left["review_rating"].notna()
    return [
        Check("Same customers before and after", 0),
        Check("Values other than ratings are unchanged",
              int((left[shared] != right[shared]).sum().sum())),
        Check("Observed ratings are unchanged",
              int((left.loc[observed, "review_rating"]
                   != right.loc[observed, "review_rating"]).sum())),
        Check("Imputation flag matches missing ratings",
              int((right["is_rating_imputed"] == observed).sum())),
    ]
