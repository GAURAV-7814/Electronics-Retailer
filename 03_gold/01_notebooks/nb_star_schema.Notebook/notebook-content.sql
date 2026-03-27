-- Fabric notebook source

-- METADATA ********************

-- META {
-- META   "kernel_info": {
-- META     "name": "sqldatawarehouse"
-- META   },
-- META   "dependencies": {
-- META     "warehouse": {
-- META       "default_warehouse": "6c36ab0a-bc9f-ba44-4e8b-09b7c0e786b0",
-- META       "known_warehouses": [
-- META         {
-- META           "id": "6c36ab0a-bc9f-ba44-4e8b-09b7c0e786b0",
-- META           "type": "Datawarehouse"
-- META         },
-- META         {
-- META           "id": "4c172d77-9a3d-4449-8bcc-f2d085ba0423",
-- META           "type": "Lakewarehouse"
-- META         }
-- META       ]
-- META     }
-- META   }
-- META }

-- MARKDOWN ********************

-- ### **Checking if dimnesion and fact schema is already present**

-- CELL ********************

USE [dwh_business]
GO 

IF NOT EXISTS (SELECT * FROM sys.schemas WHERE name = N'dimensions')
BEGIN
    EXEC('CREATE SCHEMA [dimensions]')
END;
GO

IF NOT EXISTS (SELECT * FROM sys.schemas WHERE name = N'facts')
BEGIN
    EXEC('CREATE SCHEMA [facts]')
END;
GO


-- METADATA ********************

-- META {
-- META   "language": "sql",
-- META   "language_group": "sqldatawarehouse"
-- META }

-- MARKDOWN ********************

-- ### **Creating dim_customer table**

-- CELL ********************

IF OBJECT_ID('dwh_business.dimensions.dim_customer', 'U') IS NULL
BEGIN
    CREATE TABLE dwh_business.dimensions.dim_customer (
        customerkey INT,
        name VARCHAR(100),
        gender VARCHAR(20),
        city VARCHAR(100),
        state VARCHAR(100),
        country VARCHAR(100),
        continent VARCHAR(100),
        birthday DATE
    );
END;

TRUNCATE TABLE dwh_business.dimensions.dim_customer;

WITH customers AS 
(
    SELECT 
        customerkey,
        name,
        gender,
        city,
        state,
        country,
        continent,
        birthday
    FROM [lh_transformations].[silver].[customers]
)
INSERT INTO dwh_business.dimensions.dim_customer
SELECT * FROM customers;

-- METADATA ********************

-- META {
-- META   "language": "sql",
-- META   "language_group": "sqldatawarehouse"
-- META }

-- MARKDOWN ********************

-- ### **Creating dim_product table**

-- CELL ********************

IF OBJECT_ID('dwh_business.dimensions.dim_product', 'U') IS NULL
BEGIN
    CREATE TABLE dwh_business.dimensions.dim_product (
        productkey INT,
        product_name VARCHAR(200),
        brand VARCHAR(100),
        color VARCHAR(50),
        subcategory VARCHAR(100),
        category VARCHAR(100),
        unit_cost_usd FLOAT,
        unit_price_usd FLOAT
    );
END;

TRUNCATE TABLE dwh_business.dimensions.dim_product;

WITH products AS 
(
    SELECT 
        productkey,
        product_name,
        brand,
        color,
        subcategory,
        category,
        unit_cost_usd,
        unit_price_usd
    FROM [lh_transformations].[silver].[products]
)
INSERT INTO dwh_business.dimensions.dim_product
SELECT * FROM products;

-- METADATA ********************

-- META {
-- META   "language": "sql",
-- META   "language_group": "sqldatawarehouse"
-- META }

-- MARKDOWN ********************

-- ### **Creating dim_store table**

-- CELL ********************

IF OBJECT_ID('dwh_business.dimensions.dim_store', 'U') IS NULL
BEGIN
    CREATE TABLE dwh_business.dimensions.dim_store (
        storekey INT,
        country VARCHAR(100),
        state VARCHAR(100),
        store_size INT,
        open_date DATE
    );
END;

TRUNCATE TABLE dwh_business.dimensions.dim_store;

WITH stores AS 
(
    SELECT 
        storekey,
        country,
        state,
        store_size,
        open_date
    FROM [lh_transformations].[silver].[stores]
)
INSERT INTO dwh_business.dimensions.dim_store
SELECT * FROM stores;

-- METADATA ********************

-- META {
-- META   "language": "sql",
-- META   "language_group": "sqldatawarehouse"
-- META }

-- MARKDOWN ********************

-- ### **Creating fact_sales table**

-- CELL ********************

IF OBJECT_ID('dwh_business.facts.fact_sales', 'U') IS NULL
BEGIN
    CREATE TABLE dwh_business.facts.fact_sales (
        order_number INT,
        line_item INT,
        order_date DATE,
        delivery_date DATE,
        customerkey INT,
        productkey INT,
        storekey INT,
        quantity INT,
        currency_code VARCHAR(10),
        unit_price_usd FLOAT,
        exchange FLOAT,
        revenue_usd FLOAT,
        channel VARCHAR(20)
    );
END;

TRUNCATE TABLE dwh_business.facts.fact_sales;

WITH sales AS 
(
    SELECT 
        s.order_number,
        s.line_item,
        s.order_date,
        s.delivery_date,
        s.customerkey,
        s.productkey,
        s.storekey,
        s.quantity,
        s.currency_code,
        p.unit_price_usd,
        e.exchange,

        -- revenue
        (s.quantity * p.unit_price_usd * e.exchange) AS revenue_usd,

        -- channel
        CASE 
            WHEN s.storekey = 0 THEN 'Online'
            ELSE 'Store'
        END AS channel

    FROM [lh_transformations].[silver].[sales] s
    LEFT JOIN [lh_transformations].[silver].[products] p
        ON s.productkey = p.productkey
    LEFT JOIN [lh_transformations].[silver].[exchange_rates] e
        ON s.currency_code = e.currency
       AND s.order_date = e.date
)
INSERT INTO dwh_business.facts.fact_sales
SELECT * FROM sales;

-- METADATA ********************

-- META {
-- META   "language": "sql",
-- META   "language_group": "sqldatawarehouse"
-- META }

-- MARKDOWN ********************

-- ### **Creating sales_cube table**

-- CELL ********************

IF OBJECT_ID('dwh_business.facts.sales_cube', 'U') IS NULL
BEGIN
    CREATE TABLE dwh_business.facts.sales_cube (
        year INT,
        month INT,
        continent VARCHAR(50),
        country VARCHAR(100),
        category VARCHAR(100),
        total_revenue FLOAT,
        total_quantity INT,
        avg_delivery_days FLOAT
    );
END;

TRUNCATE TABLE dwh_business.facts.sales_cube;

INSERT INTO dwh_business.facts.sales_cube(
        year,
        month,
        continent,
        country,
        category,
        total_revenue,
        total_quantity,
        avg_delivery_days 
)
SELECT 
    YEAR(f.order_date) AS year,
    MONTH(f.order_date) AS month,
    c.continent,
    s.country,
    p.category,
    SUM(f.revenue_usd) AS total_revenue,
    SUM(f.quantity) AS total_quantity,
    AVG(CAST(DATEDIFF(DAY,order_date,delivery_date) as float)) AS avg_delivery_days

FROM dwh_business.facts.fact_sales f

JOIN dwh_business.dimensions.dim_customer c
    ON f.customerkey = c.customerkey

JOIN dwh_business.dimensions.dim_product p
    ON f.productkey = p.productkey

JOIN dwh_business.dimensions.dim_store s
    ON f.storekey = s.storekey

GROUP BY CUBE (
    YEAR(f.order_date),
    MONTH(f.order_date),
    c.continent,
    s.country,
    p.category
);

-- METADATA ********************

-- META {
-- META   "language": "sql",
-- META   "language_group": "sqldatawarehouse"
-- META }
