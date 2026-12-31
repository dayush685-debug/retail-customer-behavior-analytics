"""Print a read-only audit of the raw customer shopping dataset.

Usage: python src/audit_raw_data.py [path/to/file.csv]
The raw file is never modified, and no cleaning is performed here.
"""

import hashlib
import sys
from pathlib import Path

import pandas as pd

DEFAULT_PATH = (
    Path(__file__).resolve().parents[1] / "data" / "raw" / "customershoppingbehavior.csv"
)
ID = "Customer ID"


def section(title: str) -> None:
    print(f"\n=== {title} ===")


def main(path: Path) -> None:
    digest_before = hashlib.sha256(path.read_bytes()).hexdigest()
    df = pd.read_csv(path, encoding="utf-8-sig")
    # Second read keeps every cell as text, so parsing cannot hide anything.
    raw = pd.read_csv(path, encoding="utf-8-sig", dtype=str, keep_default_na=False)
    text_cols = df.select_dtypes(include="object").columns

    section("File")
    print(f"path: {path.name}\nsha256: {digest_before}\nshape: {df.shape}")

    section("Columns, types, missing, unique")
    print(
        pd.DataFrame(
            {
                "dtype": df.dtypes.astype(str),
                "missing": df.isna().sum(),
                "missing_pct": (df.isna().mean() * 100).round(2),
                "empty_text": raw.eq("").sum(),
                "unique": df.nunique(),
            }
        ).to_string()
    )

    section("Duplicates")
    print("full-row duplicates:", df.duplicated().sum())
    print("duplicate customer IDs:", df[ID].duplicated().sum())
    print("rows identical apart from ID:", df.drop(columns=ID).duplicated(keep=False).sum())
    print("IDs are exactly 1..n:", df[ID].tolist() == list(range(1, len(df) + 1)))

    section("Numeric summary")
    print(df.drop(columns=ID).describe().round(2).T.to_string())
    print("purchase amount total:", df["Purchase Amount (USD)"].sum())
    for col in df.select_dtypes("number").columns.drop(ID):
        q1, q3 = df[col].quantile([0.25, 0.75])
        spread = 1.5 * (q3 - q1)
        outliers = (~df[col].dropna().between(q1 - spread, q3 + spread)).sum()
        print(f"{col}: IQR outliers={outliers}, skew={df[col].skew():.3f}")
    print("zero previous purchases:", (df["Previous Purchases"] == 0).sum())

    section("Text consistency")
    for col in text_cols:
        values = df[col].dropna()
        padded = (values != values.str.strip()).sum()
        case_variants = values.nunique() - values.str.strip().str.lower().nunique()
        print(f"{col}: padded={padded}, case_variants={case_variants}")

    section("Category values")
    for col in text_cols:
        print(f"\n[{col}]")
        print(df[col].value_counts(dropna=False).to_string())

    section("Items mapped to more than one category")
    per_item = df.groupby("Item Purchased")["Category"].nunique()
    print(per_item[per_item > 1].to_dict() or "none")

    section("Relationships")
    print("discount == promo on every row:",
          df["Discount Applied"].equals(df["Promo Code Used"]))
    for other in ["Discount Applied", "Gender"]:
        print(pd.crosstab(df["Subscription Status"], df[other], margins=True).to_string())
    print(pd.crosstab(df["Gender"], df["Discount Applied"]).to_string())
    print("\nMissing ratings by category:")
    print(df["Review Rating"].isna().groupby(df["Category"]).agg(["sum", "count"]).to_string())
    print("\nMissing rating row IDs:", df.loc[df["Review Rating"].isna(), ID].tolist())
    print("\nCorrelations:")
    print(df.drop(columns=ID).corr(numeric_only=True).round(3).to_string())

    section("Row-order patterns (first and last ID per value)")
    for col in ["Gender", "Subscription Status", "Discount Applied"]:
        print(df.groupby(col)[ID].agg(["min", "max", "count"]).to_string())

    section("Quartile boundaries for age")
    print(df["Age"].quantile([0, 0.25, 0.5, 0.75, 1]).to_dict())

    assert digest_before == hashlib.sha256(path.read_bytes()).hexdigest()
    print("\nraw file unchanged: True")


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_PATH)
