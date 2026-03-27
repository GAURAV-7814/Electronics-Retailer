CREATE TABLE [facts].[fact_sales] (

	[order_number] bigint NULL, 
	[line_item] int NULL, 
	[order_date] date NULL, 
	[delivery_date] date NULL, 
	[customerkey] bigint NULL, 
	[productkey] int NULL, 
	[storekey] int NULL, 
	[quantity] int NULL, 
	[currency_code] varchar(8000) NULL, 
	[unit_price_usd] float NULL, 
	[exchange] real NULL, 
	[revenue_usd] float NULL, 
	[channel] varchar(6) NOT NULL
);