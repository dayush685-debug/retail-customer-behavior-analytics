"""Create the charts used in the README and project report.

Usage: python src/make_figures.py
"""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from dataset import REPORTS, ROOT, load_clean
from feature_engineering import LOYAL_ABOVE
from insight_statistics import FILE_BLOCKS, mean_difference

FIGURES = REPORTS / "figures"
BLUE, GRAY, INK, MUTED = "#257de0", "#d5d9de", "#191919", "#5f5f5f"
SPEND_LEVELS = {
    "gender": ["Female", "Male"],
    "age_group": ["Young Adult", "Adult", "Middle-Aged", "Senior"],
    "customer_segment": ["New", "Returning", "Loyal"],
    "category": ["Clothing", "Accessories", "Footwear", "Outerwear"],
    "season": ["Spring", "Summer", "Fall", "Winter"],
}
STYLE = {
    "font.family": "sans-serif", "font.sans-serif": ["Segoe UI", "Arial", "DejaVu Sans"],
    "font.size": 10, "text.color": INK, "axes.labelcolor": MUTED,
    "xtick.color": MUTED, "ytick.color": INK, "axes.edgecolor": GRAY,
    "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False,
    "ytick.major.size": 0,
}


def titled(ax: plt.Axes, title: str, subtitle: str) -> None:
    ax.set_title(f"{subtitle}\n", loc="left", fontsize=10, color=MUTED, pad=0)
    ax.annotate(title, (0, 1), xytext=(0, 32), xycoords="axes fraction",
                textcoords="offset points", fontsize=13, weight="bold")


def signed_dollars(value: float, _position: int) -> str:
    sign = "-" if value < 0 else "+" if value > 0 else ""
    return f"{sign}${abs(value):.0f}"


def spend_differences(df: pd.DataFrame) -> plt.Figure:
    """Gap between each group's average purchase and that of all other customers."""
    rows = []
    for column, levels in SPEND_LEVELS.items():
        # With only two groups, the second interval would mirror the first.
        is_binary = len(levels) == 2
        for level in levels[:1] if is_binary else levels:
            member = df[column].eq(level)
            spend = df["purchase_amount"]
            rows.append((level, *mean_difference(spend[member], spend[~member])))
        rows.append(None)  # Blank line between groupings.
    rows.pop()

    fig, ax = plt.subplots(figsize=(8, 6))
    ax.axvline(0, color=MUTED, linewidth=1)
    labels = {}
    for y, row in enumerate(rows):
        if row is None:
            continue
        labels[y], gap, low, high = row
        ax.plot([low, high], [y, y], color=BLUE, linewidth=2, solid_capstyle="round")
        ax.plot(gap, y, "o", color=BLUE, markersize=7)
    ax.set_yticks(list(labels), list(labels.values()))
    ax.invert_yaxis()
    ax.set_xlim(-8, 8)
    ax.xaxis.set_major_formatter(signed_dollars)
    ax.set_xlabel("Difference in average purchase from all other customers, with 95% interval")
    titled(ax, "Each group shown averages within $3 of all other customers",
           f"Overall average: ${df['purchase_amount'].mean():.2f}. "
           "With 16 intervals, some miss zero by chance.")
    return fig


def file_blocks(df: pd.DataFrame) -> plt.Figure:
    """Where men, discounts and subscribers sit in the file."""
    fig, ax = plt.subplots(figsize=(8, 2.6))
    df = df.sort_values("customer_id")
    ids = df["customer_id"]
    for y, (column, value) in enumerate(FILE_BLOCKS.values()):
        member = df[column].eq(value)
        # Draw each run of consecutive members, so scattered members would show as gaps.
        run = member.ne(member.shift()).cumsum()
        ax.barh(y, len(df), color=GRAY, height=0.5)
        spans = ids[member].groupby(run[member]).agg(["min", "max"])
        ax.barh([y] * len(spans), spans["max"] - spans["min"] + 1, left=spans["min"] - 1,
                color=BLUE, height=0.5)
        ax.text(ids[member].max() + 40, y, f"last ID {ids[member].max():,}", va="center")
    ax.set_yticks(range(len(FILE_BLOCKS)), list(FILE_BLOCKS))
    ax.invert_yaxis()
    ax.set_xlim(0, len(df))
    ax.xaxis.set_major_formatter("{x:,.0f}")
    ax.set_xlabel("Customer ID (file order)")
    titled(ax, "Men, discounts and subscribers each fill one unbroken block of rows",
           "Blue marks customers in each group.")
    return fig


def previous_purchases(df: pd.DataFrame) -> plt.Figure:
    """Even spread of purchase counts, which fixes the size of the Loyal segment."""
    counts = df["previous_purchases"].value_counts().reindex(range(1, 51), fill_value=0)
    loyal = counts.index > LOYAL_ABOVE
    fig, ax = plt.subplots(figsize=(8, 3.2))
    ax.bar(counts.index, counts, color=[BLUE if x else GRAY for x in loyal], width=0.8)
    ax.axhline(len(df) / 50, color=INK, linewidth=1, linestyle="--")
    ax.set_xlim(0.3, 50.7)
    ax.set_xticks([1, 10, 20, 30, 40, 50])
    ax.set_xlabel("Previous purchases")
    ax.set_ylabel("Customers")
    titled(ax, "“Loyal” covers 80% of customers because counts are spread evenly",
           f"Blue: more than {LOYAL_ABOVE} previous purchases. "
           "Dashed line: an even spread from 1 to 50.")
    return fig


def main() -> None:
    df = load_clean()
    FIGURES.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update(STYLE)
    for name, draw in {
        "spend_differences": spend_differences,
        "file_blocks": file_blocks,
        "previous_purchases": previous_purchases,
    }.items():
        figure = draw(df)
        path = FIGURES / f"{name}.png"
        figure.savefig(path, dpi=160, bbox_inches="tight", facecolor="white",
                       metadata={"Software": None})
        plt.close(figure)
        print(f"Wrote {path.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
