-- Analytical queries against the Retail Sales BI star schema.
-- Standard SQL. These are the same numbers the Power BI report shows;
-- the DAX measures in powerbi/measures.dax are the report-side version.

-- 1. Revenue and profit by month ------------------------------------------------
SELECT
    d.year_month,
    SUM(f.revenue) AS total_revenue,
    SUM(f.profit)  AS total_profit,
    ROUND(100.0 * SUM(f.profit) / SUM(f.revenue), 2) AS profit_margin_pct
FROM fact_sales f
JOIN dim_date d ON d.date_key = f.date_key
GROUP BY d.year_month
ORDER BY d.year_month;

-- 2. Revenue by region ---------------------------------------------------------
SELECT
    r.region_name,
    SUM(f.revenue) AS total_revenue,
    SUM(f.units)   AS units_sold
FROM fact_sales f
JOIN dim_region r ON r.region_key = f.region_key
GROUP BY r.region_name
ORDER BY total_revenue DESC;

-- 3. Revenue by category --------------------------------------------------------
SELECT
    p.category,
    SUM(f.revenue) AS total_revenue,
    SUM(f.profit)  AS total_profit
FROM fact_sales f
JOIN dim_product p ON p.product_key = f.product_key
GROUP BY p.category
ORDER BY total_revenue DESC;

-- 4. Year-over-year revenue growth by month -------------------------------------
WITH monthly AS (
    SELECT
        d.year,
        d.month,
        d.month_name,
        SUM(f.revenue) AS revenue
    FROM fact_sales f
    JOIN dim_date d ON d.date_key = f.date_key
    GROUP BY d.year, d.month, d.month_name
)
SELECT
    cur.year,
    cur.month_name,
    cur.revenue AS revenue_this_year,
    prev.revenue AS revenue_last_year,
    ROUND(100.0 * (cur.revenue - prev.revenue) / prev.revenue, 2) AS yoy_growth_pct
FROM monthly cur
LEFT JOIN monthly prev
    ON prev.year = cur.year - 1
   AND prev.month = cur.month
ORDER BY cur.year, cur.month;

-- 5. Top 10 products by revenue --------------------------------------------------
SELECT
    p.product_name,
    p.category,
    SUM(f.units)   AS units_sold,
    SUM(f.revenue) AS total_revenue,
    SUM(f.profit)  AS total_profit
FROM fact_sales f
JOIN dim_product p ON p.product_key = f.product_key
GROUP BY p.product_name, p.category
ORDER BY total_revenue DESC
LIMIT 10;

-- 6. Running total of revenue by month -------------------------------------------
WITH monthly AS (
    SELECT
        d.year_month,
        SUM(f.revenue) AS revenue
    FROM fact_sales f
    JOIN dim_date d ON d.date_key = f.date_key
    GROUP BY d.year_month
)
SELECT
    year_month,
    revenue,
    SUM(revenue) OVER (ORDER BY year_month) AS running_total_revenue
FROM monthly
ORDER BY year_month;

-- 7. Average order value by region ----------------------------------------------
SELECT
    r.region_name,
    COUNT(*) AS order_lines,
    ROUND(SUM(f.revenue) / COUNT(*), 2) AS avg_order_value
FROM fact_sales f
JOIN dim_region r ON r.region_key = f.region_key
GROUP BY r.region_name
ORDER BY avg_order_value DESC;
