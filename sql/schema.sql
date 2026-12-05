-- Star schema DDL for the Retail Sales BI project.
-- Standard SQL; works in SQL Server, PostgreSQL, and (with the boolean
-- in dim_date read as 0/1) SQLite. Load order: dimensions first, then fact.

CREATE TABLE dim_date (
    date_key    INTEGER     NOT NULL PRIMARY KEY,
    date        DATE        NOT NULL,
    year        INTEGER     NOT NULL,
    quarter     INTEGER     NOT NULL,
    month       INTEGER     NOT NULL,
    month_name  VARCHAR(20) NOT NULL,
    year_month  CHAR(7)     NOT NULL,
    day_of_week VARCHAR(20) NOT NULL,
    is_weekend  BOOLEAN     NOT NULL
);

CREATE TABLE dim_product (
    product_key  INTEGER     NOT NULL PRIMARY KEY,
    product_name VARCHAR(100) NOT NULL,
    category     VARCHAR(50) NOT NULL
);

CREATE TABLE dim_region (
    region_key  INTEGER     NOT NULL PRIMARY KEY,
    region_name VARCHAR(50) NOT NULL
);

CREATE TABLE fact_sales (
    order_id    INTEGER       NOT NULL PRIMARY KEY,
    date_key    INTEGER       NOT NULL REFERENCES dim_date (date_key),
    product_key INTEGER       NOT NULL REFERENCES dim_product (product_key),
    region_key  INTEGER       NOT NULL REFERENCES dim_region (region_key),
    units       INTEGER       NOT NULL,
    unit_price  DECIMAL(10,2) NOT NULL,
    unit_cost   DECIMAL(10,2) NOT NULL,
    revenue     DECIMAL(12,2) NOT NULL,
    profit      DECIMAL(12,2) NOT NULL
);

CREATE INDEX ix_fact_sales_date    ON fact_sales (date_key);
CREATE INDEX ix_fact_sales_product ON fact_sales (product_key);
CREATE INDEX ix_fact_sales_region  ON fact_sales (region_key);
