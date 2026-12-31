"""Test whether group differences exceed chance, and whether the data looks generated.

Usage: python src/insight_statistics.py
"""

import numpy as np
import pandas as pd

from dataset import REPORTS, load_clean
from feature_engineering import LOYAL_ABOVE, REPEAT_BUYER_ABOVE

REPORT_PATH = REPORTS / "insight_statistics.md"
SHUFFLES = 5_000
SEED = 42
SPEND_GROUPS = {
    "gender": "Gender", "age_group": "Age group", "category": "Category",
    "item_purchased": "Product", "season": "Season", "location": "Location",
    "subscription_status": "Subscription", "discount_applied": "Discount",
    "shipping_type": "Shipping type", "payment_method": "Payment method",
    "purchase_frequency_days": "Purchase frequency", "customer_segment": "Customer segment",
}
FILE_BLOCKS = {
    "Men": ("gender", "Male"),
    "Discounted": ("discount_applied", "Yes"),
    "Subscribers": ("subscription_status", "Yes"),
}
UNIFORM_RANGES = {
    "age": ("Age", 18, 70),
    "purchase_amount": ("Purchase amount (USD)", 20, 100),
    "previous_purchases": ("Previous purchases", 1, 50),
}
# 1.96 for 5% two-sided significance plus 0.8416 for 80% power.
POWER_FACTOR = 1.96 + 0.8416


def permutation_test(
    values: pd.Series, groups: pd.Series, rng: np.random.Generator, shuffles: int = SHUFFLES
) -> tuple[float, float]:
    """Return (share of variance explained by the groups, p-value).

    The p-value is the share of random relabellings whose between-group sum of
    squares is at least as large as the observed one.
    """
    y = values.to_numpy(dtype=float)
    y = y - y.mean()
    codes, names = pd.factorize(groups)
    sizes = np.bincount(codes)

    def between(sample: np.ndarray) -> float:
        totals = np.bincount(codes, weights=sample, minlength=len(names))
        return float((totals**2 / sizes).sum())

    observed = between(y)
    # The tolerance counts ties that differ only by floating-point error.
    extreme = sum(between(rng.permutation(y)) >= observed - 1e-9 for _ in range(shuffles))
    return observed / float((y**2).sum()), (extreme + 1) / (shuffles + 1)


def holm(p_values: list[float]) -> list[float]:
    """Adjust p-values for multiple testing with Holm's step-down method."""
    order = np.argsort(p_values)
    adjusted = np.empty(len(p_values))
    largest = 0.0
    for rank, index in enumerate(order):
        largest = max(largest, (len(p_values) - rank) * p_values[index])
        adjusted[index] = min(largest, 1.0)
    return adjusted.tolist()


def mean_difference(a: pd.Series, b: pd.Series) -> tuple[float, float, float]:
    """Return mean(a) - mean(b) with a normal-approximation 95% interval."""
    difference = a.mean() - b.mean()
    margin = 1.96 * np.sqrt(a.var() / len(a) + b.var() / len(b))
    return difference, difference - margin, difference + margin


def detectable_difference(std: float, n_a: int, n_b: int) -> float:
    """Smallest true difference in means that these group sizes find 80% of the time."""
    return float(POWER_FACTOR * std * np.sqrt(1 / n_a + 1 / n_b))


def uniform_p_value(
    values: pd.Series, low: int, high: int, rng: np.random.Generator, draws: int = 5_000
) -> float:
    """Chi-square test, with a simulated p-value, that every integer is equally likely."""
    cells = high - low + 1
    expected = len(values) / cells

    def statistic(counts: np.ndarray) -> np.ndarray:
        return ((counts - expected) ** 2 / expected).sum(axis=-1)

    observed = statistic(np.bincount(values.astype(int) - low, minlength=cells))
    simulated = statistic(rng.multinomial(len(values), np.full(cells, 1 / cells), size=draws))
    return float((np.count_nonzero(simulated >= observed) + 1) / (draws + 1))


def is_leading_block(ids: pd.Series, member: pd.Series) -> bool:
    """True when the members are exactly the lowest IDs in the file."""
    return bool(member.any() and ids[member].max() < ids[~member].min())


def spend_by_group(df: pd.DataFrame, rng: np.random.Generator) -> pd.DataFrame:
    """Test average purchase across every grouping, strongest evidence first."""
    rows = []
    for column, label in SPEND_GROUPS.items():
        means = df.groupby(column)["purchase_amount"].mean()
        explained, p = permutation_test(df["purchase_amount"], df[column], rng)
        rows.append({
            "grouping": label, "groups": len(means),
            "lowest": f"{means.idxmin()} ({money(means.min())})",
            "highest": f"{means.idxmax()} ({money(means.max())})",
            "explained": explained, "p": p,
        })
    result = pd.DataFrame(rows)
    result["adjusted_p"] = holm(result["p"].tolist())
    return result.sort_values("p", ignore_index=True)


def spend_comparisons(df: pd.DataFrame) -> list[tuple[str, pd.Series, pd.Series]]:
    """Pairs of interest. Programs exist only among men, so they are compared among men."""
    spend = df["purchase_amount"]
    men = df["gender"].eq("Male")
    discounted = df["discount_applied"].eq("Yes")
    subscribed = df["subscription_status"].eq("Yes")
    shipping = df["shipping_type"]
    outerwear = df["category"].eq("Outerwear")
    return [
        ("Subscribers vs non-subscribers, discounted men",
         spend[subscribed], spend[men & discounted & ~subscribed]),
        ("Discounted vs not discounted, men", spend[men & discounted], spend[men & ~discounted]),
        ("Express vs Standard", spend[shipping.eq("Express")], spend[shipping.eq("Standard")]),
        ("Women vs men", spend[~men], spend[men]),
        ("Outerwear vs other categories", spend[outerwear], spend[~outerwear]),
    ]


def rate_tests(df: pd.DataFrame, rng: np.random.Generator) -> list[str]:
    """Test outcomes other than spend. Returns Markdown table rows."""
    men = df[df["gender"] == "Male"]
    discounted_men = men[men["discount_applied"] == "Yes"]
    tests = [
        ("Average rating by product", df["review_rating"], df["item_purchased"]),
        ("Discount rate by product, men only",
         men["discount_applied"].eq("Yes"), men["item_purchased"]),
        ("Repeat buyer rate by subscription",
         df["previous_purchases"].gt(REPEAT_BUYER_ABOVE), df["subscription_status"]),
        ("Repeat buyer rate by subscription, discounted men",
         discounted_men["previous_purchases"].gt(REPEAT_BUYER_ABOVE),
         discounted_men["subscription_status"]),
    ]
    rows = []
    for name, values, groups in tests:
        means = values.astype(float).groupby(groups).mean()
        _, p = permutation_test(values.astype(float), groups, rng)
        rows.append(f"| {name} | {means.idxmin()} ({means.min():.3f}) | "
                    f"{means.idxmax()} ({means.max():.3f}) | {p:.3f} |")
    return rows


def money(value: float) -> str:
    return f"-${abs(value):.2f}" if value < 0 else f"${value:.2f}"


def generation_section(df: pd.DataFrame, rng: np.random.Generator) -> list[str]:
    """Evidence on how the file was produced, which limits every other result."""
    lines = [
        "## Does the data look generated?", "",
        "**File order.** In operational data, customer attributes do not line up with ID order.",
        "", "| Group | Customers | ID range | Exactly the first IDs in the file? |",
        "|---|---:|---|---|",
    ]
    for label, (column, value) in FILE_BLOCKS.items():
        member = df[column].eq(value)
        ids = df.loc[member, "customer_id"]
        block = "Yes" if is_leading_block(df["customer_id"], member) else "No"
        lines.append(f"| {label} | {member.sum():,} | {ids.min():,} to {ids.max():,} | {block} |")
    lines += [
        "", "**Even spread.** A high p-value means the column cannot be told apart from "
        "integers drawn with equal probability.", "",
        "| Column | Range | p-value |", "|---|---|---:|",
    ]
    for column, (label, low, high) in UNIFORM_RANGES.items():
        p = uniform_p_value(df[column], low, high, rng)
        lines.append(f"| {label} | {low} to {high} | {p:.3f} |")
    previous = df["previous_purchases"]
    lines += [
        "", "**Consequence for loyalty bands.** If counts are spread evenly from 1 to 50, the "
        "size of a band depends only on its cut-off.", "",
        "| Band | Expected from an even spread | Observed |", "|---|---:|---:|",
        *[f"| More than {cut} ({name}) | {(50 - cut) / 50:.1%} | {previous.gt(cut).mean():.1%} |"
          for cut, name in ((REPEAT_BUYER_ABOVE, "repeat buyer"), (LOYAL_ABOVE, "Loyal"),
                            (40, "possible top tier"))], "",
    ]
    return lines


def build_report(df: pd.DataFrame, rng: np.random.Generator) -> str:
    spend_std = df["purchase_amount"].std()
    needed = int(np.ceil(2 * POWER_FACTOR**2 * spend_std**2 / 2**2))
    spend_tests = spend_by_group(df, rng)
    lines = [
        "# Statistical Checks", "",
        "Generated by `python src/insight_statistics.py`. Do not edit by hand.", "",
        f"Permutation tests use {SHUFFLES:,} shuffles. Adjusted p-values use Holm's method "
        "across the 12 groupings; below 0.05 is treated as a clear difference.", "",
        "## Does average purchase differ between groups?", "",
        "| Grouping | Groups | Lowest average | Highest average | Variance explained | "
        "p-value | Adjusted p-value |", "|---|---:|---|---|---:|---:|---:|",
        *[f"| {r.grouping} | {r.groups} | {r.lowest} | {r.highest} | {r.explained:.2%} | "
          f"{r.p:.3f} | {r.adjusted_p:.3f} |" for r in spend_tests.itertuples()], "",
        "## Selected comparisons of average purchase", "",
        "Detectable difference is the smallest true gap these group sizes would find 80% of "
        "the time. Intervals are not adjusted for multiple comparisons. Outerwear was chosen "
        "because it had the lowest average, so its interval overstates the evidence.", "",
        "| Comparison | Customers | Difference | 95% interval | Detectable difference |",
        "|---|---:|---:|---|---:|",
    ]
    for name, a, b in spend_comparisons(df):
        diff, low, high = mean_difference(a, b)
        lines.append(f"| {name} | {len(a):,} vs {len(b):,} | {money(diff)} | {money(low)} to "
                     f"{money(high)} | {money(detectable_difference(spend_std, len(a), len(b)))} |")
    lines += ["", "## Other differences", "", "These p-values are not adjusted.", "",
              "| Question | Lowest | Highest | p-value |", "|---|---|---|---:|",
              *rate_tests(df, rng), "", *generation_section(df, rng),
              "## Size of a future experiment", "",
              f"Detecting a $2 difference in average purchase needs about {needed:,} customers "
              "per group (5% significance, 80% power). A test judged on conversion or margin "
              "needs its own calculation from real baseline rates.", ""]
    return "\n".join(lines)


def main() -> None:
    report = build_report(load_clean(), np.random.default_rng(SEED))
    REPORT_PATH.write_text(report, encoding="utf-8", newline="\n")
    print(report)


if __name__ == "__main__":
    main()
