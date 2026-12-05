"""ETL: raw sales CSV -> star schema CSVs.

Reads data/raw_sales.csv and writes four tables to model/:

    fact_sales.csv   one row per order line, with foreign keys and measures
    dim_date.csv     one row per calendar date in the data range
    dim_product.csv  one row per product (with its category)
    dim_region.csv   one row per region

Dimension keys are small integers assigned in sorted order, so the
output is deterministic. fact_sales carries revenue and profit as
stored measures (units * unit_price, units * (unit_price - unit_cost))
so the SQL queries and the DAX measures have something to check
against each other.

Run:
    python src/etl.py
"""

from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parent.parent
RAW_PATH = BASE / "data" / "raw_sales.csv"
MODEL_DIR = BASE / "model"


def build_star_schema(raw: pd.DataFrame) -> dict[str, pd.DataFrame]:
    raw = raw.copy()
    raw["order_date"] = pd.to_datetime(raw["order_date"])

    # --- dimensions -----------------------------------------------------
    dates = pd.date_range(raw["order_date"].min(), raw["order_date"].max(), freq="D")
    dim_date = pd.DataFrame({"date": dates})
    dim_date["date_key"] = dim_date["date"].dt.strftime("%Y%m%d").astype(int)
    dim_date["year"] = dim_date["date"].dt.year
    dim_date["quarter"] = dim_date["date"].dt.quarter
    dim_date["month"] = dim_date["date"].dt.month
    dim_date["month_name"] = dim_date["date"].dt.strftime("%B")
    dim_date["year_month"] = dim_date["date"].dt.strftime("%Y-%m")
    dim_date["day_of_week"] = dim_date["date"].dt.strftime("%A")
    dim_date["is_weekend"] = dim_date["date"].dt.dayofweek >= 5
    dim_date = dim_date[
        ["date_key", "date", "year", "quarter", "month", "month_name",
         "year_month", "day_of_week", "is_weekend"]
    ]

    dim_product = (
        raw[["product", "category"]]
        .drop_duplicates()
        .sort_values("product")
        .reset_index(drop=True)
    )
    dim_product.insert(0, "product_key", range(1, len(dim_product) + 1))
    dim_product = dim_product.rename(columns={"product": "product_name"})

    dim_region = (
        raw[["region"]].drop_duplicates().sort_values("region").reset_index(drop=True)
    )
    dim_region.insert(0, "region_key", range(1, len(dim_region) + 1))
    dim_region = dim_region.rename(columns={"region": "region_name"})

    # --- fact -----------------------------------------------------------
    product_keys = dim_product.set_index("product_name")["product_key"]
    region_keys = dim_region.set_index("region_name")["region_key"]

    fact = pd.DataFrame(
        {
            "order_id": raw["order_id"].astype(int),
            "date_key": raw["order_date"].dt.strftime("%Y%m%d").astype(int),
            "product_key": raw["product"].map(product_keys).astype(int),
            "region_key": raw["region"].map(region_keys).astype(int),
            "units": raw["units"].astype(int),
            "unit_price": raw["unit_price"].astype(float),
            "unit_cost": raw["unit_cost"].astype(float),
        }
    )
    fact["revenue"] = (fact["units"] * fact["unit_price"]).round(2)
    fact["profit"] = (fact["units"] * (fact["unit_price"] - fact["unit_cost"])).round(2)
    fact = fact.sort_values("order_id").reset_index(drop=True)

    return {
        "fact_sales": fact,
        "dim_date": dim_date,
        "dim_product": dim_product,
        "dim_region": dim_region,
    }


def main() -> None:
    raw = pd.read_csv(RAW_PATH)
    tables = build_star_schema(raw)
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    for name, df in tables.items():
        out = MODEL_DIR / f"{name}.csv"
        df.to_csv(out, index=False)
        print(f"Wrote {len(df):,} rows to {out}")


if __name__ == "__main__":
    main()
