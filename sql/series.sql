-- One row per series (franchise), e.g. 35 = Fallout. products.series_id points here.
-- Most products have no series, so skip the empty one.
CREATE OR REPLACE TABLE series AS
SELECT DISTINCT
    series.id AS series_id,
    series.name AS series_name
FROM raw_products
WHERE series.id IS NOT NULL
