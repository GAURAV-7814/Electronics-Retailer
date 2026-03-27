# 📊 Electronics Retailer Data Engineering Project (Microsoft Fabric)

---

## 🧾 1. Project Overview

This project builds an end-to-end **data engineering pipeline** using **Microsoft Fabric** to analyze retail sales data.

The objective is to transform raw CSV data into meaningful business insights using a **Medallion Architecture (Bronze → Silver → Gold)**.

### 🎯 Key Business Insights:
- Sales performance  
- Customer behavior  
- Product trends  
- Delivery efficiency  
- Channel comparison (Online vs Store)  

---

## 🏗️ 2. Architecture

### 🔹 Medallion Architecture

```
Azure Blob Storage
        ↓
Bronze Layer (lh_ingestion)
        ↓
Silver Layer (lh_transformations)
        ↓
Gold Layer (dwh_business)
        ↓
KPIs / Analytics
```

---

## 🔹 Layers Description

### 🟤 Bronze Layer (Raw Data)
- Source: Azure Blob Storage (.CSV files)  
- Ingestion: Fabric Pipeline (Copy Data)  
- Load Type: **Overwrite**  
- Purpose: Store raw data  

---

### ⚪ Silver Layer (Cleaned Data)
- Tool: PySpark (Notebooks)  
- Transformations:
  - Date conversion  
  - Null handling  
  - String standardization (**UPPER, TRIM, INITCAP**)  
  - Duplicate removal  
- Output: Cleaned structured data  

---

### 🟡 Gold Layer (Business Layer)
- Tool: T-SQL (Fabric Warehouse)  
- Model: **Star Schema**

#### ⭐ Fact Table:
- `fact_sales`

#### 📦 Dimension Tables:
- `dim_customer`  
- `dim_product`  
- `dim_store`  

---

## 🧩 3. Data Modeling

### ⭐ Fact Table: `fact_sales` (and Data Cube)
- order_number  
- line_item  
- order_date  
- delivery_date  
- productkey  
- customerkey  
- storekey  
- quantity  
- currency_code  
- unit_price_usd  
- exchange  
- revenue_usd  
- channel  

Additionally, a **sales data cube** is created for multi-dimensional analytics using the `CUBE` operator, aggregating by:
- Year & Month  
- Customer Continent  
- Store Country  
- Product Category  

Measures calculated in the cube:
- Total Revenue (`SUM(revenue_usd)`)  
- Total Quantity (`SUM(quantity)`)  
- Average Delivery Days (`AVG(DATEDIFF(DAY, order_date, delivery_date))`) 

---

### 📦 Dimension Tables

#### 👤 `dim_customer`
- customerkey, name, gender, city, state, country, continent, birthday  

#### 📦 `dim_product`
- productkey, product_name, category, subcategory, brand, color, unit_cost_usd, unit_price_usd  

#### 🏬 `dim_store`
- storekey, country, state, store_size, open_date  

---

## 🔄 4. Data Transformation

### Key Transformations:
- **Data Cube Creation:**  
  Built a multi-dimensional sales cube using SQL `CUBE` operator to support aggregation by time, geography, and product category.

- Date conversion:
```python
to_date(order_date)
```

- Data standardization:
```python
upper(), trim(), initcap()
```

- Duplicate removal:
```python
dropDuplicates(["order_number", "line_item"])
```

- Channel creation:
```sql
CASE WHEN storekey = 0 THEN 'Online' ELSE 'Store'
```

---

## 📊 5. KPI Outputs

The following KPIs were implemented:

1. Monthly Revenue Trend  
2. Peak Month Analysis  
3. Holiday Drivers  
4. Delivery Performance  
5. Country Delivery Issues  
6. Channel Performance (AOV)  
7. Volume Leaders  
8. Revenue Leaders  
9. Customer Profile  
10. Customer Loyalty  

- All KPIs (Monthly Revenue, Peak Month, Holiday Drivers, etc.) can be calculated efficiently from the pre-aggregated **sales_cube**.

---

## 🔁 6. Orchestration

### Pipeline Flow:

```
pl_orchestration
   ↓
pl_ingestion (Bronze)
   ↓
pl_transformations (Silver)
   ↓
pl_gold (Gold)
```

- Built using Fabric Pipelines  
- Automated execution  
- Trigger: **Scheduled**  

---

## 📁 7. Folder Structure

```
01_bronze/
├── 01_notebooks/
├── 02_pipelines/
└── 03_lakehouse/

02_silver/
├── 01_notebooks/
├── 02_pipelines/
└── 03_lakehouse/

03_gold/
├── 01_notebooks/
├── 02_pipelines/
└── 03_warehouse/

04_orchestration/
└── pl_orchestration
```

---

## 🧑‍💻 8. Coding Standards

- Naming convention: `snake_case`  
- Clean and formatted SQL & PySpark code  
- Modular notebooks  
- Meaningful naming conventions  

---

## 🔗 9. Version Control

- Repository: Azure DevOps  

### Includes:
- Notebooks  
- Pipelines  
- SQL scripts  
- Lakehouse/Warehouse configurations  
- Documentation  

---

## 🎯 10. Conclusion

This project demonstrates:
- End-to-end data pipeline implementation  
- Medallion architecture design  
- Star schema modeling  
- Business KPI generation using SQL  

---

## 🚀 Key Highlights

✔ End-to-end pipeline  
✔ Clean architecture  
✔ Star schema modeling  
✔ Automated orchestration  
✔ Business-driven KPIs  

---
