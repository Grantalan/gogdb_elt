-- One row per product per supported operating system: windows, osx or linux.
CREATE OR REPLACE TABLE comp_systems AS
SELECT
    id AS product_id,
    unnest(comp_systems) AS os
FROM raw_products
