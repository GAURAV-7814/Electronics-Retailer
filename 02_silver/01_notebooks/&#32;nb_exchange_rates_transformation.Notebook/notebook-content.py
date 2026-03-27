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
spark = SparkSession.builder.appName('Cleaning Exchange Rates Data').getOrCreate()

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# CELL ********************

# Load the Exchange Rates delta table to perform the transformations
exchange_rates_df = spark.read.format("delta").load("abfss://94c389e5-260d-4d3d-9318-cb2523e591ed@onelake.dfs.fabric.microsoft.com/47f689a1-802c-416c-830e-99fe14e87ce8/Tables/raw/Exchange_Rates")
display(exchange_rates_df)

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# CELL ********************

# Renaming the Columns to the lowercase with spaces are replaced by underscore
new_columns = [col.lower().replace(" ", "_") for col in exchange_rates_df.columns]
exchange_rates_df_cleaned = exchange_rates_df.toDF(*new_columns)
display(exchange_rates_df_cleaned)

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# CELL ********************

from pyspark.sql.functions import to_date, col, upper, trim

# Convert Dates
exchange_rates_df_cleaned = exchange_rates_df_cleaned.withColumn("date", to_date(col("date"), "M/d/yyyy"))

# upper, trim
exchange_rates_df_cleaned = exchange_rates_df_cleaned.withColumn("currency", upper(trim(col("currency"))))

# Remove duplicates
exchange_rates_df_cleaned = exchange_rates_df_cleaned.dropDuplicates(["date", "currency"])

display(exchange_rates_df_cleaned)

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# CELL ********************

from pyspark.sql.types import StringType, IntegerType, DateType, FloatType

# Mapping data type
target_types = {"date": DateType(), "currency": StringType(), "exchange": FloatType()}

# Apply casting
exchange_rates_df_cleaned = exchange_rates_df_cleaned.select([col(c).cast(target_types[c]).alias(c) for c in exchange_rates_df_cleaned.columns])
display(exchange_rates_df_cleaned)

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# CELL ********************

# Conversion rate cannot be 0
exchange_rates_df_cleaned = exchange_rates_df_cleaned.filter(col("exchange") > 0)
display(exchange_rates_df_cleaned)

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# CELL ********************

# Saving the Exchange Rates delta table in the Silver Lakehouse 
spark.sql("CREATE SCHEMA IF NOT EXISTS silver")
exchange_rates_df_cleaned.write.mode("overwrite").format("delta").saveAsTable("silver.exchange_rates")

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }
