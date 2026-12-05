"""Tests for the Retail Sales BI ETL (src/etl.py).

Run from the project root:
    pytest
"""

import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from etl import build_star_schema  # noqa: E402
from generate_data import generate  # noqa: E402


@pytest.fixture(scope="module")
def raw() -> pd.DataFrame:
    return generate(seed=42)


@pytest.fixture(scope="module")
def tables(raw) -> dict:
    return build_star_schema(raw)


def test_fact_row_count_matches_raw(raw, tables):
    assert len(tables["fact_sales"]) == len(raw)


def test_dimension_row_counts(raw, tables):
    assert len(tables["dim_product"]) == raw["product"].nunique()
    assert len(tables["dim_region"]) == raw["region"].nunique()
    expected_days = (
        pd.to_datetime(raw["order_date"]).max()
        - pd.to_datetime(raw["order_date"]).min()
    ).days + 1
    assert len(tables["dim_date"]) == expected_days


def test_dimension_keys_unique(tables):
    assert tables["dim_date"]["date_key"].is_unique
    assert tables["dim_product"]["product_key"].is_unique
    assert tables["dim_region"]["region_key"].is_unique


def test_fact_foreign_keys_join_cleanly(tables):
    fact = tables["fact_sales"]
    assert fact["date_key"].isin(tables["dim_date"]["date_key"]).all()
    assert fact["product_key"].isin(tables["dim_product"]["product_key"]).all()
    assert fact["region_key"].isin(tables["dim_region"]["region_key"]).all()


def test_no_nulls_in_fact_foreign_keys(tables):
    fact = tables["fact_sales"]
    for col in ("date_key", "product_key", "region_key"):
        assert fact[col].notna().all(), col


def test_revenue_math_spot_check(raw, tables):
    fact = tables["fact_sales"].set_index("order_id")
    for order_id in (1, 2, 3, 100, 5000):
        row = raw.loc[raw["order_id"] == order_id].iloc[0]
        f = fact.loc[order_id]
        assert f["units"] == row["units"]
        assert f["revenue"] == pytest.approx(
            round(row["units"] * row["unit_price"], 2), abs=0.01
        )
        assert f["profit"] == pytest.approx(
            round(row["units"] * (row["unit_price"] - row["unit_cost"]), 2), abs=0.01
        )


def test_revenue_total_matches_raw(raw, tables):
    expected = (raw["units"] * raw["unit_price"]).sum()
    assert tables["fact_sales"]["revenue"].sum() == pytest.approx(expected, abs=1.0)


def test_product_dimension_keeps_category(raw, tables):
    merged = tables["dim_product"].merge(
        raw[["product", "category"]].drop_duplicates(),
        left_on="product_name",
        right_on="product",
    )
    assert (merged["category_x"] == merged["category_y"]).all()
