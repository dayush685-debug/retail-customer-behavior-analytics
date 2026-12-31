"""Load and clean the raw customer shopping dataset.

Every function returns a new DataFrame. The raw file and the caller's data are
never modified, and rows are never removed without being reported.
"""

import logging
import re
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

logger = logging.getLogger(__name__)

EXPECTED_COLUMNS = [
    "customer_id", "age", "gender", "item_purchased", "category",
    "purchase_amount", "location", "size", "color", "season", "review_rating",
    "subscription_status", "shipping_type", "discount_applied",
    "promo_code_used", "previous_purchases", "payment_method",
    "frequency_of_purchases",
]
INTEGER_COLUMNS = ["customer_id", "age", "purchase_amount", "previous_purchases"]


@dataclass(frozen=True)
class CleaningSummary:
    """Counts describing what cleaning changed."""

    rows_in: int
    rows_out: int
    duplicates_removed: int
    ratings_imputed: int
    imputation_medians: dict[str, float]
    promo_column_dropped: bool


def to_snake_case(name: str) -> str:
    """Convert a header such as 'Purchase Amount (USD)' to snake_case."""
    return re.sub(r"[^0-9a-z]+", "_", name.strip().lower()).strip("_")


def load_raw(path: Path) -> pd.DataFrame:
    """Read the raw CSV. 'utf-8-sig' removes the file's byte-order mark."""
    if not path.exists():
        raise FileNotFoundError(f"Raw dataset not found: {path}")
    return pd.read_csv(path, encoding="utf-8-sig")


def standardize_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Apply snake_case names and confirm that the schema is as expected."""
    out = df.rename(columns=to_snake_case).rename(
        columns={"purchase_amount_usd": "purchase_amount"}
    )
    if list(out.columns) != EXPECTED_COLUMNS:
        missing = sorted(set(EXPECTED_COLUMNS) - set(out.columns))
        extra = sorted(set(out.columns) - set(EXPECTED_COLUMNS))
        raise ValueError(
            f"Unexpected schema. Missing: {missing}; extra: {extra}; "
            "if both are empty, the column order or count changed."
        )
    return out


def validate_types(df: pd.DataFrame) -> None:
    """Stop if a numeric column was read as text or contains fractions."""
    wrong = [c for c in INTEGER_COLUMNS if not pd.api.types.is_integer_dtype(df[c])]
    if not pd.api.types.is_numeric_dtype(df["review_rating"]):
        wrong.append("review_rating")
    if wrong:
        raise TypeError(f"Columns with an unexpected data type: {wrong}")


def remove_duplicates(df: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    """Remove rows that repeat every field, including customer_id.

    Two different customers may make identical purchases, so rows that match only
    after ignoring customer_id are kept. One ID with conflicting details has no
    safe automatic fix and raises an error.
    """
    exact = df.duplicated()
    out = df.loc[~exact].reset_index(drop=True)
    conflicts = out.loc[out["customer_id"].duplicated(keep=False), "customer_id"]
    if not conflicts.empty:
        raise ValueError(f"Conflicting records for IDs: {sorted(conflicts.unique())}")
    return out, int(exact.sum())


def impute_review_ratings(df: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, float]]:
    """Fill missing ratings with the category median and flag the filled rows."""
    out = df.copy()
    out["is_rating_imputed"] = out["review_rating"].isna()
    row_medians = out.groupby("category")["review_rating"].transform("median")
    out["review_rating"] = out["review_rating"].fillna(row_medians)
    if out["review_rating"].isna().any():
        raise ValueError("A category has no observed ratings to calculate a median from.")
    medians = df.groupby("category")["review_rating"].median().to_dict()
    return out, medians


def drop_redundant_promo(df: pd.DataFrame) -> tuple[pd.DataFrame, bool]:
    """Drop promo_code_used only if it equals discount_applied on every row."""
    differences = int((df["discount_applied"] != df["promo_code_used"]).sum())
    if differences:
        logger.warning("Promo and discount differ on %d rows; keeping both", differences)
        return df.copy(), False
    return df.drop(columns="promo_code_used"), True


def clean(raw: pd.DataFrame) -> tuple[pd.DataFrame, CleaningSummary]:
    """Run all cleaning steps and return the data with a summary of changes."""
    df = standardize_columns(raw)
    validate_types(df)

    # Only review_rating has a rule for missing values; anything else needs a decision.
    missing = df.drop(columns="review_rating").isna().sum()
    if missing.any():
        raise ValueError(f"Unhandled missing values: {missing[missing > 0].to_dict()}")

    df, removed = remove_duplicates(df)
    df, medians = impute_review_ratings(df)
    df, promo_dropped = drop_redundant_promo(df)
    summary = CleaningSummary(
        rows_in=len(raw),
        rows_out=len(df),
        duplicates_removed=removed,
        ratings_imputed=int(df["is_rating_imputed"].sum()),
        imputation_medians=medians,
        promo_column_dropped=promo_dropped,
    )
    logger.info("Cleaning summary: %s", summary)
    return df, summary
