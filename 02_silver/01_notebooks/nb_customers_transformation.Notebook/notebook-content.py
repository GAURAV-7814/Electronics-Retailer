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
spark = SparkSession.builder.appName('Cleaning Customers Data').getOrCreate()

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# CELL ********************

# Load the Customers delta table to perform the transformations
customers_df = spark.read.format("delta").load("abfss://94c389e5-260d-4d3d-9318-cb2523e591ed@onelake.dfs.fabric.microsoft.com/47f689a1-802c-416c-830e-99fe14e87ce8/Tables/raw/Customers")
display(customers_df)

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# CELL ********************

# Renaming the Columns to the lowercase with spaces are replaced by underscore
new_columns = [col.lower().replace(" ", "_") for col in customers_df.columns]
customers_df_cleaned = customers_df.toDF(*new_columns)
display(customers_df_cleaned)

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# CELL ********************

from pyspark.sql.functions import coalesce, col, to_date, to_timestamp

customers_df_cleaned = customers_df_cleaned.withColumn(
    "birthday",
    coalesce(
        to_date(to_timestamp(col("birthday"), "M/d/yyyy")),
        to_date(to_timestamp(col("birthday"), "dd-MM-yyyy")),
        to_date(to_timestamp(col("birthday"), "yyyy/MM/dd")),
        to_date(to_timestamp(col("birthday"), "yyyy-MM-dd")),
        to_date(to_timestamp(col("birthday"), "MM-dd-yyyy"))
    )
)

display(customers_df_cleaned)

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# CELL ********************

from pyspark.sql.types import StringType, IntegerType, DateType
from pyspark.sql.functions import to_date,date_format

# Mapping data type for each column
target_types = {"customerkey": IntegerType(), "gender": StringType(), "name": StringType(), "city": StringType(), "state_code": StringType(), "state": StringType(), "zip_code": IntegerType(), "country": StringType(), "continent": StringType(), "birthday": DateType()}

# Apply type casting to all columns
customers_df_cleaned = customers_df_cleaned.select([col(c).cast(target_types[c]).alias(c) for c in customers_df_cleaned.columns])
display(customers_df_cleaned)

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }
