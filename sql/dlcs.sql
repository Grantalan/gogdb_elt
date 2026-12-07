-- One row per game per DLC. Both ids are product ids (see products.id).
-- Some DLC ids have no row in products: GOG DB has no product.json for them.
CREATE OR REPLACE TABLE dlcs AS
SELECT
    id AS product_id,
    unnest(dlcs) AS dlc_id
FROM raw_products
