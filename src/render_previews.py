"""Render static previews of the three Power BI report pages.

The real report is built in Power BI Desktop (see
powerbi/REPORT-GUIDE.md). This script draws the same pages with
matplotlib from the star-schema CSVs in model/, so anyone can see what
the report looks like without Power BI. Output goes to
powerbi/preview/.

Run:
    python src/render_previews.py
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

BASE = Path(__file__).resolve().parent.parent
MODEL = BASE / "model"
OUT = BASE / "powerbi" / "preview"


def load() -> pd.DataFrame:
    fact = pd.read_csv(MODEL / "fact_sales.csv")
    dates = pd.read_csv(MODEL / "dim_date.csv", parse_dates=["date"])
    products = pd.read_csv(MODEL / "dim_product.csv")
    regions = pd.read_csv(MODEL / "dim_region.csv")
    df = (
        fact.merge(dates, on="date_key")
        .merge(products, on="product_key")
        .merge(regions, on="region_key")
    )
    return df


def overview(df: pd.DataFrame) -> None:
    monthly = df.groupby("year_month", as_index=False)["revenue"].sum()
    monthly["running_total"] = monthly["revenue"].cumsum()

    total_rev = df["revenue"].sum()
    total_profit = df["profit"].sum()
    margin = 100 * total_profit / total_rev
    total_units = df["units"].sum()

    fig, axes = plt.subplots(2, 1, figsize=(11, 7))
    fig.suptitle(
        f"Overview   |   Revenue \\${total_rev:,.0f}   |   Profit \\${total_profit:,.0f}"
        f"   |   Margin {margin:.1f}%   |   Units {total_units:,}",
        fontsize=12,
    )
    axes[0].plot(monthly["year_month"], monthly["revenue"], marker="o", ms=3)
    axes[0].set_title("Total Revenue by Month")
    axes[0].tick_params(axis="x", rotation=90, labelsize=7)
    axes[0].grid(alpha=0.3)
    axes[1].plot(monthly["year_month"], monthly["running_total"], color="darkgreen")
    axes[1].set_title("Running Total Revenue")
    axes[1].tick_params(axis="x", rotation=90, labelsize=7)
    axes[1].grid(alpha=0.3)
    fig.tight_layout(rect=[0, 0, 1, 0.95])
    fig.savefig(OUT / "overview.png", dpi=150)
    plt.close(fig)


def regional(df: pd.DataFrame) -> None:
    by_region = df.groupby("region_name").agg(
        revenue=("revenue", "sum"),
        orders=("order_id", "count"),
    )
    by_region["avg_order_value"] = by_region["revenue"] / by_region["orders"]
    by_region = by_region.sort_values("revenue", ascending=True)

    yearly = (
        df.groupby(["region_name", "year"])["revenue"].sum().unstack(fill_value=0)
    )

    fig, axes = plt.subplots(1, 3, figsize=(14, 5))
    axes[0].barh(by_region.index, by_region["revenue"], color="steelblue")
    axes[0].set_title("Total Revenue by Region")
    axes[1].barh(by_region.index, by_region["avg_order_value"], color="darkorange")
    axes[1].set_title("Average Order Value by Region")
    yearly.plot(kind="bar", ax=axes[2])
    axes[2].set_title("Revenue by Region and Year")
    axes[2].tick_params(axis="x", rotation=0, labelsize=8)
    fig.tight_layout()
    fig.savefig(OUT / "regional_performance.png", dpi=150)
    plt.close(fig)


def product(df: pd.DataFrame) -> None:
    top = (
        df.groupby("product_name")["revenue"].sum()
        .sort_values(ascending=True).tail(10)
    )
    by_cat = df.groupby("category").agg(
        revenue=("revenue", "sum"), profit=("profit", "sum")
    )

    fig, axes = plt.subplots(1, 2, figsize=(13, 5.5))
    axes[0].barh(top.index, top.values, color="seagreen")
    axes[0].set_title("Top 10 Products by Revenue")
    by_cat.plot(kind="bar", ax=axes[1])
    axes[1].set_title("Revenue and Profit by Category")
    axes[1].tick_params(axis="x", rotation=0)
    fig.tight_layout()
    fig.savefig(OUT / "product_performance.png", dpi=150)
    plt.close(fig)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    df = load()
    overview(df)
    regional(df)
    product(df)
    for png in sorted(OUT.glob("*.png")):
        print(f"Wrote {png} ({png.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
