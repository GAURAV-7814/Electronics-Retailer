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
spark = SparkSession.builder.appName('Cleaning Stores Data').getOrCreate()

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# CELL ********************

# Load the Customers delta table to perform the transformations
stores_df = spark.read.format("delta").load("abfss://94c389e5-260d-4d3d-9318-cb2523e591ed@onelake.dfs.fabric.microsoft.com/47f689a1-802c-416c-830e-99fe14e87ce8/Tables/raw/Stores")
display(stores_df)

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# CELL ********************

# Renaming the Columns to the lowercase with spaces are replaced by underscore
new_columns = [col.lower().replace(" ", "_") for col in stores_df.columns]
stores_df_cleaned = stores_df.toDF(*new_columns)
display(stores_df_cleaned)

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# CELL ********************

from pyspark.sql.functions import coalesce, col, to_date, initcap, upper, trim

# Convert Dates
stores_df_cleaned = stores_df_cleaned.withColumn(
    "open_date",
    coalesce(
        to_date(col("open_date"), "M/d/yyyy"),
        to_date(col("open_date"), "dd-MM-yyyy"))
)

# Remove null keys
stores_df_cleaned = stores_df_cleaned.filter(col("storekey").isNotNull())

# Trim
stores_df_cleaned = stores_df_cleaned.withColumn("country", upper(trim(col("country"))))
stores_df_cleaned = stores_df_cleaned.withColumn("state", initcap(trim(col("state"))))

# Remove duplicates
stores_df_cleaned = stores_df_cleaned.dropDuplicates(["storekey"])

# renaming column name
stores_df_cleaned = stores_df_cleaned.withColumnRenamed("square_meters", "store_size")

display(stores_df_cleaned)

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# CELL ********************

from pyspark.sql.types import StringType, IntegerType, DateType

# Mapping data types
target_types = {
    "storekey": IntegerType(),
    "country": StringType(),
    "state": StringType(),
    "store_size": IntegerType(),
    "open_date": DateType()
}

# Apply casting
stores_df_cleaned = stores_df_cleaned.select(
    [col(c).cast(target_types[c]).alias(c) for c in target_types.keys()]
)

display(stores_df_cleaned)

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# CELL ********************

# Saving the Stores delta table in the Silver Lakehouse 
spark.sql("CREATE SCHEMA IF NOT EXISTS silver")
stores_df_cleaned.write.mode("overwrite").format("delta").saveAsTable("silver.stores")

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }
