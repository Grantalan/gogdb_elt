-- One row per product per tag: which tags each product has. tag_id -> tags.
CREATE OR REPLACE TABLE product_tags AS
SELECT
    id AS product_id,
    t.id AS tag_id
FROM (SELECT id, unnest(tags) AS t FROM raw_products)
