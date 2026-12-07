-- One row per tag in GOG's genre tree (64 tags).
-- level: 1 = genre, 2 = sub-genre / play style, 3 = theme / setting.
-- The same name can be two tags (Adventure is 87 at level 1 and 69 at level 2), so tag_id is the key.
CREATE OR REPLACE TABLE tags AS
SELECT DISTINCT
    t.id AS tag_id,
    t.name AS tag,
    t.slug,
    t.level
FROM (SELECT unnest(tags) AS t FROM raw_products)
