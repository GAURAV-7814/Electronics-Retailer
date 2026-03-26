# Fabric notebook source

# METADATA ********************

# META {
# META   "kernel_info": {
# META     "name": "synapse_pyspark"
# META   },
# META   "dependencies": {
# META     "lakehouse": {
# META       "default_lakehouse": "9ea1f321-fc96-424e-a69b-64516194c17a",
# META       "default_lakehouse_name": "lh_transformations",
# META       "default_lakehouse_workspace_id": "94c389e5-260d-4d3d-9318-cb2523e591ed",
# META       "known_lakehouses": [
# META         {
# META           "id": "9ea1f321-fc96-424e-a69b-64516194c17a"
# META         }
# META       ]
# META     }
# META   }
# META }

# CELL ********************

# Welcome to your new notebook
# Type here in the cell editor to add code!

# Created the Session
from pyspark.sql import SparkSession
spark = SparkSession.builder.appName('Cleaning Sales Data').getOrCreate()

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# CELL ********************

# Load the Customers delta table to perform the transformations
sales_df = spark.read.format("delta").load("abfss://94c389e5-260d-4d3d-9318-cb2523e591ed@onelake.dfs.fabric.microsoft.com/47f689a1-802c-416c-830e-99fe14e87ce8/Tables/raw/Sales")
display(sales_df)

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# CELL ********************

# Renaming the Columns to the lowercase with spaces are replaced by underscore
new_columns = [col.lower().replace(" ", "_") for col in sales_df.columns]
sales_df_cleaned = sales_df.toDF(*new_columns)
display(sales_df_cleaned)

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# CELL ********************

from pyspark.sql.functions import coalesce, col, to_date, upper, trim, when

# Convert dates (handle multiple formats if needed)
sales_df_cleaned = sales_df_cleaned.withColumn(
    "order_date",
    coalesce(
        to_date(col("order_date"), "M/d/yyyy"),
        to_date(col("order_date"), "dd-MM-yyyy"))
)

sales_df_cleaned = sales_df_cleaned.withColumn(
    "delivery_date",
    coalesce(
        to_date(col("delivery_date"), "M/d/yyyy"),
        to_date(col("delivery_date"), "dd-MM-yyyy"))
)

# Remove null keys (important for fact table)
sales_df_cleaned = sales_df_cleaned.filter(col("order_number").isNotNull())
sales_df_cleaned = sales_df_cleaned.filter(col("customerkey").isNotNull())

# Trim and standardize currency
sales_df_cleaned = sales_df_cleaned.withColumn(
    "currency_code",
    upper(trim(col("currency_code")))
)

# Remove duplicates based on business key
sales_df_cleaned = sales_df_cleaned.dropDuplicates(["order_number"])

# Remove invalid quantities
sales_df_cleaned = sales_df_cleaned.filter(col("quantity") > 0)

# Ensure delivery is after order
sales_df_cleaned = sales_df_cleaned.filter(
    (col("delivery_date").isNull()) | 
    (col("delivery_date") >= col("order_date"))
)

# setting delivering date as order date for those customers who buy the products from offline stores
sales_df_cleaned = sales_df_cleaned.withColumn(
    "delivery_date",
    when(col("delivery_date").isNull(), col("order_date"))
    .otherwise(col("delivery_date"))
)

display(sales_df_cleaned)

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# CELL ********************

from pyspark.sql.types import StringType, IntegerType, DateType, LongType

# Mapping data type for each column
target_types = {
    "order_number": LongType(),
    "line_item": IntegerType(),
    "order_date": DateType(),
    "delivery_date": DateType(),
    "customerkey": LongType(),
    "storekey": IntegerType(),
    "productkey": IntegerType(),
    "quantity": IntegerType(),
    "currency_code": StringType()
}

# Apply type casting
sales_df_cleaned = sales_df_cleaned.select(
    [col(c).cast(target_types[c]).alias(c) for c in target_types.keys()]
)

display(sales_df_cleaned)

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# CELL ********************

spark.sql("CREATE SCHEMA IF NOT EXISTS silver")
sales_df_cleaned.write.mode("overwrite").format("delta").saveAsTable("silver.sales")

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }
