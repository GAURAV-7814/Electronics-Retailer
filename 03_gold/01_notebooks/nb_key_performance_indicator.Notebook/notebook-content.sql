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

-- CELL ********************

SELECT 
    YEAR(f.order_date) AS year,
    MONTH(f.order_date) AS month,
    SUM(f.revenue_usd) AS revenue_usd
FROM dwh_business.facts.fact_sales f
WHERE YEAR(f.order_date) = 2017
GROUP BY 
    YEAR(f.order_date),
    MONTH(f.order_date)
ORDER BY month;

-- METADATA ********************

-- META {
-- META   "language": "sql",
-- META   "language_group": "sqldatawarehouse"
-- META }

-- CELL ********************

WITH monthly AS 
(
    SELECT 
        MONTH(f.order_date) AS month,
        SUM(f.revenue_usd) AS revenue
    FROM dwh_business.facts.fact_sales f
    WHERE YEAR(f.order_date) = 2017
    GROUP BY MONTH(f.order_date)
),
total AS 
(
    SELECT SUM(revenue) AS total_revenue FROM monthly
)
SELECT TOP 3
    m.month,
    m.revenue AS revenue_usd,
    (m.revenue / t.total_revenue) * 100 AS percent_of_total
FROM monthly m
CROSS JOIN total t
ORDER BY m.revenue DESC;    

-- METADATA ********************

-- META {
-- META   "language": "sql",
-- META   "language_group": "sqldatawarehouse"
-- META }

-- CELL ********************

WITH monthly AS 
(
    SELECT TOP 3
        MONTH(f.order_date) AS month,
        SUM(f.revenue_usd) AS revenue
    FROM dwh_business.facts.fact_sales f
    WHERE YEAR(f.order_date) = 2017
    GROUP BY MONTH(f.order_date)
    ORDER BY revenue DESC
),
category_sales AS
(
    SELECT 
        p.category,
        SUM(f.revenue_usd) AS peak_month_revenue
    FROM dwh_business.facts.fact_sales f
    JOIN dwh_business.dimensions.dim_product p
        ON f.productkey = p.productkey
    WHERE YEAR(f.order_date) = 2017
      AND MONTH(f.order_date) IN (SELECT month FROM monthly)
    GROUP BY p.category
),
total AS 
(
    SELECT SUM(peak_month_revenue) AS total_revenue FROM category_sales
)
SELECT TOP 3
    s.category,
    s.peak_month_revenue,
    (s.peak_month_revenue  / t.total_revenue) * 100 AS percent_of_peak_total
FROM category_sales s
cross join total t
ORDER BY peak_month_revenue DESC;

-- METADATA ********************

-- META {
-- META   "language": "sql",
-- META   "language_group": "sqldatawarehouse"
-- META }

-- CELL ********************

SELECT 
    AVG(CAST(DATEDIFF(DAY,order_date,delivery_date) as float)) AS average_days,
    COUNT(DISTINCT f.order_number) AS total_orders
FROM dwh_business.facts.fact_sales f;

-- METADATA ********************

-- META {
-- META   "language": "sql",
-- META   "language_group": "sqldatawarehouse"
-- META }

-- CELL ********************

SELECT TOP 5
    s.country,
    AVG(CAST(DATEDIFF(DAY,order_date,delivery_date) as float)) AS avg_days,
    COUNT(DISTINCT f.order_number) AS order_count
FROM dwh_business.facts.fact_sales f
JOIN dwh_business.dimensions.dim_store s
    ON f.storekey = s.storekey
GROUP BY s.country
ORDER BY avg_days DESC;

-- METADATA ********************

-- META {
-- META   "language": "sql",
-- META   "language_group": "sqldatawarehouse"
-- META }

-- CELL ********************

SELECT 
    c.continent,
    SUM(CASE WHEN f.channel = 'Online' THEN f.revenue_usd END) / COUNT(DISTINCT CASE WHEN f.channel = 'Online' THEN f.order_number END) AS AOV_Online,
    SUM(CASE WHEN f.channel = 'Store' THEN f.revenue_usd END) / COUNT(DISTINCT CASE WHEN f.channel = 'Store' THEN f.order_number END) AS AOV_Store,
    COUNT(DISTINCT CASE WHEN f.channel = 'Online' THEN f.order_number END) AS Online_Orders,
    COUNT(DISTINCT CASE WHEN f.channel = 'Store' THEN f.order_number END) AS Store_Orders
FROM dwh_business.facts.fact_sales f
JOIN dwh_business.dimensions.dim_customer c
    ON f.customerkey = c.customerkey
GROUP BY c.continent;

-- METADATA ********************

-- META {
-- META   "language": "sql",
-- META   "language_group": "sqldatawarehouse"
-- META }

-- CELL ********************

WITH total_units AS 
(
    SELECT SUM(quantity) AS total_units
    FROM dwh_business.facts.fact_sales
)
SELECT TOP 5
    ROW_NUMBER() OVER (ORDER BY SUM(f.quantity) DESC) AS rank,
    p.category,
    SUM(f.quantity) AS units_sold,
    SUM(f.quantity) * 100.0 / t.total_units AS percent_of_total_units
FROM dwh_business.facts.fact_sales f
JOIN dwh_business.dimensions.dim_product p
    ON f.productkey = p.productkey
CROSS JOIN total_units t
GROUP BY p.category, t.total_units
ORDER BY units_sold DESC;

-- METADATA ********************

-- META {
-- META   "language": "sql",
-- META   "language_group": "sqldatawarehouse"
-- META }

-- CELL ********************

WITH total_revenue AS 
(
    SELECT SUM(revenue_usd) AS total_revenue
    FROM dwh_business.facts.fact_sales
)
SELECT TOP 5
    ROW_NUMBER() OVER (ORDER BY SUM(f.revenue_usd) DESC) AS rank,
    p.category,
    SUM(f.revenue_usd) AS revenue_usd,
    SUM(f.revenue_usd) * 100.0 / t.total_revenue AS percent_of_total_revenue
FROM dwh_business.facts.fact_sales f
JOIN dwh_business.dimensions.dim_product p
    ON f.productkey = p.productkey
CROSS JOIN total_revenue t
GROUP BY p.category, t.total_revenue
ORDER BY revenue_usd DESC;

-- METADATA ********************

-- META {
-- META   "language": "sql",
-- META   "language_group": "sqldatawarehouse"
-- META }

-- CELL ********************

SELECT 
    c.continent,
    c.gender,
    COUNT(DISTINCT c.customerkey) AS customer_count,
    SUM(f.revenue_usd) AS total_spend_usd,
    SUM(f.revenue_usd)  / COUNT(DISTINCT c.customerkey) AS avg_spend_per_customer
FROM dwh_business.facts.fact_sales f
JOIN dwh_business.dimensions.dim_customer c
    ON f.customerkey = c.customerkey
GROUP BY c.continent, c.gender;

-- METADATA ********************

-- META {
-- META   "language": "sql",
-- META   "language_group": "sqldatawarehouse"
-- META }

-- CELL ********************

WITH customer_orders AS 
(
    SELECT 
        c.continent,
        f.customerkey,
        COUNT(DISTINCT f.order_number) AS order_count
    FROM dwh_business.facts.fact_sales f
    JOIN dwh_business.dimensions.dim_customer c
        ON f.customerkey = c.customerkey
    GROUP BY c.continent, f.customerkey
),
totals AS 
(
    SELECT 
        continent,
        COUNT(customerkey) AS unique_customers,
        SUM(CASE WHEN order_count >= 2 THEN 1 ELSE 0 END) AS repeat_customers
    FROM customer_orders
    GROUP BY continent
)
SELECT 
    continent,
    repeat_customers * 100.0 / unique_customers AS repeat_rate_percent,
    unique_customers,
    repeat_customers
FROM totals;

-- METADATA ********************

-- META {
-- META   "language": "sql",
-- META   "language_group": "sqldatawarehouse"
-- META }

-- CELL ********************

SELECT 
    YEAR(f.order_date) AS year,
    MONTH(f.order_date) AS month,
    c.continent,
    s.country,
    p.category,
    SUM(f.revenue_usd) AS total_revenue,
    SUM(f.quantity) AS total_quantity,
    AVG(CAST(DATEDIFF(DAY,order_date,delivery_date) as float)) AS avg_delivery_days

INTO dwh_business.facts.sales_cube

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
