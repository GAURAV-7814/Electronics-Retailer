CREATE TABLE [dimensions].[dim_product] (

	[productkey] int NULL, 
	[product_name] varchar(8000) NULL, 
	[brand] varchar(8000) NULL, 
	[color] varchar(8000) NULL, 
	[subcategory] varchar(8000) NULL, 
	[category] varchar(8000) NULL, 
	[unit_cost_usd] float NULL, 
	[unit_price_usd] float NULL
);