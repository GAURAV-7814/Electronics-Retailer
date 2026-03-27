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
spark = SparkSession.builder.appName('Cleaning Products Data').getOrCreate()

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# CELL ********************

# Load the Products delta table to perform the transformations
products_df = spark.read.format("delta").load("abfss://94c389e5-260d-4d3d-9318-cb2523e591ed@onelake.dfs.fabric.microsoft.com/47f689a1-802c-416c-830e-99fe14e87ce8/Tables/raw/Products")
display(products_df)

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# CELL ********************

# Renaming the Columns to the lowercase with spaces are replaced by underscore
new_columns = [col.lower().replace(" ", "_") for col in products_df.columns]
products_df_cleaned = products_df.toDF(*new_columns)
display(products_df_cleaned)

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# CELL ********************

from pyspark.sql.functions import col, trim, upper, initcap

# Remove null keys
products_df_cleaned = products_df_cleaned.filter(col("productkey").isNotNull())

# trim, upper, initcap
products_df_cleaned = products_df_cleaned.withColumn("product_name", initcap(trim(col("product_name"))))
products_df_cleaned = products_df_cleaned.withColumn("brand", upper(trim(col("brand"))))
products_df_cleaned = products_df_cleaned.withColumn("color", initcap(trim(col("color"))))
products_df_cleaned = products_df_cleaned.withColumn("subcategory", initcap(trim(col("subcategory"))))
products_df_cleaned = products_df_cleaned.withColumn("category", initcap(trim(col("category"))))

# Remove duplicates
products_df_cleaned = products_df_cleaned.dropDuplicates(["productkey"])

display(products_df_cleaned)

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# CELL ********************

from pyspark.sql.functions import regexp_replace

# Remove $ symbol from the price factors
products_df_cleaned = products_df_cleaned.withColumn(
    "unit_cost_usd",
    regexp_replace(col("unit_cost_usd"), "[$,]", "")
)

products_df_cleaned = products_df_cleaned.withColumn(
    "unit_price_usd",
    regexp_replace(col("unit_price_usd"), "[$,]", "")
)

display(products_df_cleaned)

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# CELL ********************

from pyspark.sql.types import StringType, IntegerType, DoubleType

# Mapping data types
target_types = {
    "productkey": IntegerType(),
    "product_name": StringType(),
    "brand": StringType(),
    "color": StringType(),
    "unit_cost_usd": DoubleType(),
    "unit_price_usd": DoubleType(),
    "subcategorykey": IntegerType(),
    "subcategory": StringType(),
    "categorykey": IntegerType(),
    "category": StringType()
}

# Apply casting
products_df_cleaned = products_df_cleaned.select(
    [col(c).cast(target_types[c]).alias(c) for c in target_types.keys()]
)

display(products_df_cleaned)

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# CELL ********************

# Saving the Products delta table in the Silver Lakehouse 
spark.sql("CREATE SCHEMA IF NOT EXISTS silver")
products_df_cleaned.write.mode("overwrite").format("delta").saveAsTable("silver.products")

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }
