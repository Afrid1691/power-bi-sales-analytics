# Power BI Report Guide

How to rebuild the report in Power BI Desktop from the files in this
repo. No .pbix is checked in on purpose: the model CSVs plus this guide
are the source, and the report can be rebuilt from them in a few
minutes.

## 1. Load the model

1. Run the pipeline first (`python src/generate_data.py`, then
   `python src/etl.py`) so the CSVs in `model/` are current.
2. In Power BI Desktop: Home > Get Data > Text/CSV, and load all four
   files from `model/`:
   - fact_sales.csv
   - dim_date.csv
   - dim_product.csv
   - dim_region.csv
3. Check the column types: keys and units as whole numbers,
   unit_price / unit_cost / revenue / profit as decimal numbers,
   dim_date[date] as a date.

## 2. Relationships

In Model view, create these relationships (all single direction,
dimension filters fact):

| From (one side)     | To (many side)        |
|---------------------|-----------------------|
| dim_date[date_key]  | fact_sales[date_key]  |
| dim_product[product_key] | fact_sales[product_key] |
| dim_region[region_key]   | fact_sales[region_key]  |

Right-click dim_date and choose "Mark as date table", using
dim_date[date] as the date column. The year-over-year measures need
this to work correctly.

Hide the key columns and the raw unit_price / unit_cost columns in
fact_sales so report builders work with measures, not raw columns.

## 3. Measures

Create a measure table (Enter Data with a single dummy column, name it
`_Measures`), then add each measure from `powerbi/measures.dax`:

- Total Revenue
- Total Profit
- Total Units
- Order Lines
- Average Order Value
- Profit Margin % (format as percentage)
- Revenue PY
- YoY Revenue Growth % (format as percentage)
- Running Total Revenue
- Revenue Share % (format as percentage)

Format Total Revenue, Total Profit, Average Order Value, and Running
Total Revenue as currency.

## 4. Report pages

### Page 1 - Overview

- Card: Total Revenue
- Card: Total Profit
- Card: Profit Margin %
- Card: Total Units
- Line chart: dim_date[year_month] on the axis, Total Revenue as the
  value. Shows the trend and the November/December lift.
- Line chart: dim_date[year_month] on the axis, Running Total Revenue
  as the value.
- Slicers: dim_date[year], dim_region[region_name],
  dim_product[category].

### Page 2 - Regional Performance

- Bar chart: dim_region[region_name] by Total Revenue.
- Bar chart: dim_region[region_name] by Average Order Value.
- Matrix: rows dim_region[region_name], columns dim_date[year],
  values Total Revenue and YoY Revenue Growth %.
- Map or bar chart: Revenue Share % by dim_region[region_name].
- Slicer: dim_date[year_month].

### Page 3 - Product Performance

- Bar chart: top 10 dim_product[product_name] by Total Revenue
  (use the visual-level Top N filter).
- Bar chart: dim_product[category] by Total Revenue and Total Profit
  (clustered).
- Scatter chart: Total Units on X, Total Revenue on Y, each point a
  product, Profit Margin % as a tooltip/detail.
- Table: product_name, category, Total Units, Total Revenue,
  Total Profit, Profit Margin %.

## 5. Check the numbers

The SQL queries in `sql/queries.sql` compute the same figures from the
same tables. If a visual looks off, run the matching query and compare:
query 1 is the Overview trend, query 2 the regional bars, query 4 the
YoY column, query 5 the top 10 products, and query 6 the running total.

Static previews of the three pages, rendered from the model data by
`src/render_previews.py`, live in `powerbi/preview/`.
