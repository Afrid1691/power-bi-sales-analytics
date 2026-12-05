# Retail Sales BI — Power BI + SQL + Python

A small end-to-end business intelligence project. A Python script
generates two years of retail sales orders, a Pandas ETL turns them
into a star schema, SQL queries and a Power BI report (DAX measures
included) answer the same questions from the same tables: revenue and
profit by month, region, and category, year-over-year growth, top
products, and running totals.

**The data is synthetic.** The generator script makes it up with a
seeded random process (with a growth trend and a holiday bump, so the
charts look like real sales). Nothing here is a real company's data.

## Stack

- **Power BI** — report model and pages (see `powerbi/REPORT-GUIDE.md`)
- **DAX** — the report measures, in `powerbi/measures.dax`
- **SQL** — star-schema DDL and analytical queries in `sql/`
- **Python + Pandas** — data generation and ETL in `src/`
- **pytest** — tests for the ETL in `tests/`

## Run the pipeline

```bash
python -m venv .venv
source .venv/bin/activate
pip install pandas numpy matplotlib pytest

python src/generate_data.py   # writes data/raw_sales.csv
python src/etl.py             # writes the star schema CSVs to model/
python src/render_previews.py # writes page previews to powerbi/preview/
pytest                        # runs the ETL tests
```

Then load the four CSVs from `model/` into a SQL database using
`sql/schema.sql`, or into Power BI Desktop following
`powerbi/REPORT-GUIDE.md`.

## Star schema

One fact table, three dimensions. Every fact row is one order line.

```mermaid
erDiagram
    dim_date ||--o{ fact_sales : date_key
    dim_product ||--o{ fact_sales : product_key
    dim_region ||--o{ fact_sales : region_key
    fact_sales {
        int order_id
        int date_key
        int product_key
        int region_key
        int units
        decimal unit_price
        decimal unit_cost
        decimal revenue
        decimal profit
    }
    dim_date {
        int date_key
        date date
        int year
        int quarter
        int month
        string year_month
    }
    dim_product {
        int product_key
        string product_name
        string category
    }
    dim_region {
        int region_key
        string region_name
    }
```

Column-by-column definitions are in `model/DATA-DICTIONARY.md`.

## Report pages

The Power BI report has three pages. Static previews rendered from the
model data (same numbers, drawn with matplotlib):

**Overview** — KPI cards, revenue by month, running total revenue.

![Overview](powerbi/preview/overview.png)

**Regional Performance** — revenue and average order value by region,
revenue by region and year.

![Regional Performance](powerbi/preview/regional_performance.png)

**Product Performance** — top 10 products by revenue, revenue and
profit by category.

![Product Performance](powerbi/preview/product_performance.png)

`powerbi/REPORT-GUIDE.md` describes each page visual by visual so the
report can be rebuilt in Power BI Desktop from the model CSVs.

## DAX measures

Defined in `powerbi/measures.dax`:

| Measure | What it shows |
|---|---|
| Total Revenue | Sum of fact_sales[revenue] |
| Total Profit | Sum of fact_sales[profit] |
| Total Units | Units sold |
| Order Lines | Count of order lines |
| Average Order Value | Total Revenue / Order Lines |
| Profit Margin % | Total Profit / Total Revenue |
| Revenue PY | Total Revenue for the same period last year |
| YoY Revenue Growth % | Growth vs. Revenue PY |
| Running Total Revenue | Cumulative revenue across the period in context |
| Revenue Share % | Share of the selected total (e.g. one region of all regions) |

The SQL queries in `sql/queries.sql` compute the same figures, so the
report numbers can be checked against plain SQL.

## Project layout

```
data/      raw_sales.csv (generated)
model/     star schema CSVs + data dictionary
sql/       schema.sql, queries.sql
powerbi/   measures.dax, REPORT-GUIDE.md, preview/ PNGs
src/       generate_data.py, etl.py, render_previews.py
tests/     pytest tests for the ETL
```

## License

MIT — see `LICENSE`.
