-- One row per product per price change, from both price files.
-- Prices come in as US cents; NULL means the product wasn't on sale then.
CREATE OR REPLACE TABLE prices AS
SELECT
    product_id,
    pr.date,
    pr.price_base / 100 AS base_usd,
    pr.price_final / 100 AS final_usd
FROM (
    SELECT product_id, unnest(US.USD) AS pr FROM raw_prices
    UNION ALL
    SELECT product_id, unnest(US.USD) AS pr FROM raw_prices_pre2019
)
