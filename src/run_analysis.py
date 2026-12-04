"""
Execute every query in sql/ against data/olist.db, print the results, save them as
CSVs, and build the charts used in the README.

Run:  python src/run_analysis.py
"""
from __future__ import annotations

import math
import sqlite3
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "olist.db"
SQL_DIR = ROOT / "sql"
OUT = ROOT / "output"
QOUT = OUT / "queries"

plt.rcParams.update(
    {
        "figure.dpi": 140,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.titlesize": 11,
        "axes.titleweight": "bold",
        "font.size": 9,
    }
)
NAVY = "#1F3B57"
ACCENT = "#C8553D"


def run_queries(conn: sqlite3.Connection) -> dict[str, pd.DataFrame]:
    QOUT.mkdir(parents=True, exist_ok=True)
    results: dict[str, pd.DataFrame] = {}

    for path in sorted(SQL_DIR.glob("*.sql")):
        name = path.stem
        sql = path.read_text(encoding="utf-8")
        df = pd.read_sql_query(sql, conn)
        results[name] = df
        df.to_csv(QOUT / f"{name}.csv", index=False)

        print(f"\n=== {name} ({len(df)} rows) ===")
        with pd.option_context("display.width", 160, "display.max_columns", 20):
            print(df.to_string(index=False))

    return results


def chart_delivery_vs_review(r: dict[str, pd.DataFrame]) -> None:
    df = r["01_delivery_vs_review"]
    fig, ax = plt.subplots(figsize=(5.6, 3.6))
    bars = ax.bar(df["delivery_status"], df["avg_review_score"], color=[NAVY, ACCENT], width=0.5)
    for b, v in zip(bars, df["avg_review_score"]):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.06, f"{v:.2f}", ha="center", fontweight="bold")
    ax.set_ylim(0, 5)
    ax.set_ylabel("Average review score (1-5)")
    ax.set_title("Late delivery costs roughly a full star")
    fig.tight_layout()
    fig.savefig(OUT / "delivery_vs_review.png")
    plt.close(fig)


def chart_delay_buckets(r: dict[str, pd.DataFrame]) -> None:
    df = r["02_delay_buckets"]
    labels = [x.split(". ", 1)[-1] for x in df["delay_bucket"]]
    fig, ax = plt.subplots(figsize=(7.2, 3.6))
    ax.bar(labels, df["avg_review_score"], color=NAVY, width=0.6)
    for i, v in enumerate(df["avg_review_score"]):
        ax.text(i, v + 0.06, f"{v:.2f}", ha="center", fontsize=8, fontweight="bold")
    ax.set_ylim(0, 5)
    ax.set_ylabel("Average review score")
    ax.set_title("Review score falls steadily as the delay grows")
    ax.tick_params(axis="x", rotation=20)
    fig.tight_layout()
    fig.savefig(OUT / "delay_buckets.png")
    plt.close(fig)


def chart_monthly(r: dict[str, pd.DataFrame]) -> None:
    df = r["05_monthly_revenue"]
    fig, ax = plt.subplots(figsize=(7.2, 3.4))
    ax.plot(df["month"], df["revenue"], marker="o", ms=3, color=NAVY, lw=1.8)
    ax.set_ylabel("Revenue (BRL)")
    ax.set_title("Monthly delivered revenue")
    step = max(1, len(df) // 10)
    ax.set_xticks(range(0, len(df), step))
    ax.set_xticklabels(df["month"][::step], rotation=45, ha="right")
    fig.tight_layout()
    fig.savefig(OUT / "monthly_revenue.png")
    plt.close(fig)


def chart_states(r: dict[str, pd.DataFrame]) -> None:
    df = r["03_late_rate_by_state"].head(10).iloc[::-1]
    fig, ax = plt.subplots(figsize=(6.4, 4.0))
    ax.barh(df["customer_state"], df["pct_late"], color=NAVY)
    for i, v in enumerate(df["pct_late"]):
        ax.text(v + 0.3, i, f"{v:.1f}%", va="center", fontsize=8)
    ax.set_xlabel("% of orders delivered late")
    ax.set_title("Worst 10 states by late-delivery rate")
    fig.tight_layout()
    fig.savefig(OUT / "late_by_state.png")
    plt.close(fig)


def chart_categories(r: dict[str, pd.DataFrame]) -> None:
    df = r["04_revenue_by_category"].head(10).iloc[::-1]
    fig, ax = plt.subplots(figsize=(6.6, 4.0))
    ax.barh(df["category"], df["revenue"] / 1000, color=NAVY)
    ax.set_xlabel("Revenue (thousand BRL)")
    ax.set_title("Top 10 categories by delivered revenue")
    fig.tight_layout()
    fig.savefig(OUT / "revenue_by_category.png")
    plt.close(fig)


def two_proportion_z(x1: int, n1: int, x2: int, n2: int) -> tuple[float, float]:
    """Two-sided z-test for a difference in proportions. Returns (z, p)."""
    p1, p2 = x1 / n1, x2 / n2
    pooled = (x1 + x2) / (n1 + n2)
    se = math.sqrt(pooled * (1 - pooled) * (1 / n1 + 1 / n2))
    if se == 0:
        return 0.0, 1.0
    z = (p1 - p2) / se
    p = math.erfc(abs(z) / math.sqrt(2))  # two-sided
    return z, p


def report_significance(r: dict[str, pd.DataFrame]) -> None:
    df = r["11_first_order_experience"]
    row_late = df[df["first_experience"] == "first order late"].iloc[0]
    row_ok = df[df["first_experience"] == "first order on time"].iloc[0]

    x1 = round(row_late["pct_placed_second_order"] / 100 * row_late["customers"])
    x2 = round(row_ok["pct_placed_second_order"] / 100 * row_ok["customers"])
    z, p = two_proportion_z(int(x1), int(row_late["customers"]), int(x2), int(row_ok["customers"]))
    print(f"\nQ11 two-proportion z-test: z = {z:.2f}, p = {p:.4f}")
    print(f"  late first order:     {x1:,}/{int(row_late['customers']):,} = {row_late['pct_placed_second_order']:.2f}%")
    print(f"  on-time first order:  {x2:,}/{int(row_ok['customers']):,} = {row_ok['pct_placed_second_order']:.2f}%")


def chart_first_order_repeat(r: dict[str, pd.DataFrame]) -> None:
    df = r["11_first_order_experience"]
    fig, ax = plt.subplots(figsize=(5.6, 3.4))
    colors = [ACCENT, NAVY]
    bars = ax.bar(df["first_experience"], df["pct_placed_second_order"], color=colors, width=0.5)
    for b, v in zip(bars, df["pct_placed_second_order"]):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.05, f"{v:.2f}%", ha="center", fontweight="bold")
    ax.set_ylim(0, 4)
    ax.set_ylabel("% who placed a second order")
    ax.set_title("A late first delivery cuts the repeat rate by ~17%")
    fig.tight_layout()
    fig.savefig(OUT / "first_order_repeat.png")
    plt.close(fig)


def main() -> None:
    if not DB.exists():
        raise SystemExit("data/olist.db not found - run src/build_db.py first")

    OUT.mkdir(exist_ok=True)
    conn = sqlite3.connect(DB)
    results = run_queries(conn)
    conn.close()

    chart_delivery_vs_review(results)
    chart_delay_buckets(results)
    chart_monthly(results)
    chart_states(results)
    chart_categories(results)
    chart_first_order_repeat(results)
    report_significance(results)

    print(f"\nwrote {len(results)} query CSVs and 6 charts to {OUT}")


if __name__ == "__main__":
    main()
