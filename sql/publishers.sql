-- One row per product per publisher (products.publisher is only the main one).
-- A few names have stray spaces, so trim them and drop any duplicates that leaves.
CREATE OR REPLACE TABLE publishers AS
SELECT DISTINCT
    product_id,
    trim(publisher) AS publisher
FROM (SELECT id AS product_id, unnest(publishers) AS publisher FROM raw_products)
