"""Generate a synthetic retail sales dataset.

The data is made up. A seeded NumPy random generator creates about two
years of daily orders across a small product catalog and four regions,
with a mild upward trend and weekly seasonality so the reports have
something interesting to show. Output is a single raw CSV that the ETL
script (src/etl.py) turns into a star schema.

Run:
    python src/generate_data.py
"""

from pathlib import Path

import numpy as np
import pandas as pd

SEED = 42

# product name -> (category, base unit price). Cost is derived per product
# as a fixed margin below price, with a little per-order noise.
PRODUCTS = {
    "Wireless Headphones": ("Electronics", 89.99),
    "Bluetooth Speaker": ("Electronics", 59.99),
    "Laptop Stand": ("Electronics", 39.99),
    "USB-C Cable": ("Electronics", 14.99),
    "Running Shoes": ("Apparel", 119.99),
    "Hoodie": ("Apparel", 49.99),
    "Yoga Mat": ("Fitness", 29.99),
    "Dumbbell Set": ("Fitness", 79.99),
    "Water Bottle": ("Fitness", 19.99),
    "Coffee Maker": ("Home", 69.99),
    "Desk Lamp": ("Home", 34.99),
    "Office Chair": ("Home", 149.99),
}

REGIONS = ["Northeast", "Southeast", "Midwest", "West"]

# Rough share of orders per region; sums to 1.
REGION_WEIGHTS = [0.30, 0.25, 0.20, 0.25]

START_DATE = "2024-01-01"
END_DATE = "2025-12-31"


def generate(seed: int = SEED) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    days = pd.date_range(START_DATE, END_DATE, freq="D")

    product_names = list(PRODUCTS)
    product_weights = rng.dirichlet(np.ones(len(product_names)))

    rows = []
    order_id = 1
    for i, day in enumerate(days):
        # Base volume grows slowly over time, weekends are busier, and
        # November/December get a holiday bump.
        trend = 1.0 + 0.35 * (i / len(days))
        weekend = 1.35 if day.dayofweek >= 5 else 1.0
        holiday = 1.5 if day.month in (11, 12) else 1.0
        lam = 14 * trend * weekend * holiday
        n_orders = rng.poisson(lam)
        for _ in range(n_orders):
            product = rng.choice(product_names, p=product_weights)
            category, base_price = PRODUCTS[product]
            region = rng.choice(REGIONS, p=REGION_WEIGHTS)
            units = int(rng.integers(1, 6))
            # Small per-order price jitter around the catalog price.
            unit_price = round(base_price * float(rng.uniform(0.95, 1.05)), 2)
            # Cost runs 55-75% of price depending on the product.
            cost_ratio = 0.55 + 0.20 * (product_names.index(product) % 5) / 4
            unit_cost = round(unit_price * cost_ratio * float(rng.uniform(0.97, 1.03)), 2)
            rows.append(
                {
                    "order_id": order_id,
                    "order_date": day.date().isoformat(),
                    "product": product,
                    "category": category,
                    "region": region,
                    "units": units,
                    "unit_price": unit_price,
                    "unit_cost": unit_cost,
                }
            )
            order_id += 1

    return pd.DataFrame(rows)


def main() -> None:
    out = Path(__file__).resolve().parent.parent / "data" / "raw_sales.csv"
    df = generate()
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out, index=False)
    print(f"Wrote {len(df):,} rows to {out}")


if __name__ == "__main__":
    main()
