# Data Dictionary

Star schema built by `src/etl.py` from `data/raw_sales.csv`. All data is
synthetic (generated, not real sales).

## fact_sales

One row per order line.

| Column      | Type    | Description                                  |
|-------------|---------|----------------------------------------------|
| order_id    | integer | Order line identifier from the raw data.     |
| date_key    | integer | FK to dim_date, format YYYYMMDD.             |
| product_key | integer | FK to dim_product.                           |
| region_key  | integer | FK to dim_region.                            |
| units       | integer | Units sold on the order line.                |
| unit_price  | decimal | Price charged per unit.                      |
| unit_cost   | decimal | Cost per unit.                               |
| revenue     | decimal | units * unit_price.                          |
| profit      | decimal | units * (unit_price - unit_cost).            |

## dim_date

One row per calendar date from the first to the last order date.

| Column     | Type    | Description                          |
|------------|---------|--------------------------------------|
| date_key   | integer | Primary key, format YYYYMMDD.        |
| date       | date    | The calendar date.                   |
| year       | integer | Calendar year.                       |
| quarter    | integer | Calendar quarter, 1-4.               |
| month      | integer | Month number, 1-12.                  |
| month_name | text    | Full month name, e.g. March.         |
| year_month | text    | Year and month, format YYYY-MM.      |
| day_of_week| text    | Full day name, e.g. Saturday.        |
| is_weekend | boolean | True for Saturday and Sunday.        |

## dim_product

One row per product.

| Column      | Type    | Description                       |
|-------------|---------|-----------------------------------|
| product_key | integer | Primary key.                      |
| product_name| text    | Product name.                     |
| category    | text    | Product category (Electronics, Apparel, Fitness, Home). |

## dim_region

One row per sales region.

| Column      | Type    | Description                       |
|-------------|---------|-----------------------------------|
| region_key  | integer | Primary key.                      |
| region_name | text    | Northeast, Southeast, Midwest, or West. |
