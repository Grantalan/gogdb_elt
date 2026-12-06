-- One row per product per tag (genre / sub-genre).
CREATE OR REPLACE TABLE tags AS
SELECT
    id AS product_id,
    t.id AS tag_id,
    t.name AS tag,
    t.level
FROM (SELECT id, unnest(tags) AS t FROM raw_products)
