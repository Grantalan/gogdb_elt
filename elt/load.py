"""Load: read the landed backup from RustFS into DuckDB, AS-IS.

DuckDB can't read inside a ``.tar.xz``, so we unpack it into a temporary
folder that is deleted as soon as the load finishes. Each JSON file type lands
in its own ``raw_`` table; nested fields land as structs and lists.

Docs:
  - DuckDB JSON: https://duckdb.org/docs/data/json/overview
"""

from __future__ import annotations

import tarfile
import tempfile
from pathlib import Path

import duckdb

from elt.config import S3_BUCKET, get_s3_client

# The DuckDB database file the whole pipeline shares. (data/ is git-ignored.)
DB_PATH = Path("data/gogdb.duckdb")

# The product id is the folder name, e.g. products/1207658924/prices.json
PRODUCT_ID = r"regexp_extract(filename, 'products/(\d+)/', 1)::BIGINT AS product_id"


def connect(db_path: Path = DB_PATH) -> duckdb.DuckDBPyConnection:
    """Open (creating it if needed) the DuckDB database and return the connection."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    return duckdb.connect(
        str(db_path), config={"storage_compatibility_version": "v1.3.0"}
    )


def load_ids(con: duckdb.DuckDBPyConnection, raw: str) -> int:
    con.execute(f"CREATE OR REPLACE TABLE raw_ids AS SELECT json AS product_id FROM read_json_auto('{raw}/ids.json')")
    return con.execute("SELECT count(*) FROM raw_ids").fetchall()[0][0]


# Only the product.json columns the transforms use. Skipping the heavy ones
# (download file lists, builds, description, screenshots...) makes this ~2.5x faster.
PRODUCT_COLUMNS = """
    id, title, slug, type, access, added_on, last_updated, global_date, store_date,
    store_state, is_in_development, is_using_dosbox, age_rating, user_rating,
    rank_bestselling, rank_trending, publisher, publishers, copyright, developers,
    image_background, image_boxart, image_galaxy_background, image_icon,
    image_icon_square, image_logo, link_forum, link_store, link_support,
    series, tags, features, dlcs, comp_systems
"""


def load_products(con: duckdb.DuckDBPyConnection, raw: str) -> int:
    con.execute(f"CREATE OR REPLACE TABLE raw_products AS SELECT {PRODUCT_COLUMNS} FROM read_json_auto('{raw}/products/*/product.json')")
    return con.execute("SELECT count(*) FROM raw_products").fetchall()[0][0]


def load_prices(con: duckdb.DuckDBPyConnection, raw: str) -> int:
    con.execute(f"CREATE OR REPLACE TABLE raw_prices AS SELECT {PRODUCT_ID}, US FROM read_json_auto('{raw}/products/*/prices.json', filename = true)")
    return con.execute("SELECT count(*) FROM raw_prices").fetchall()[0][0]


def load_prices_pre2019(con: duckdb.DuckDBPyConnection, raw: str) -> int:
    con.execute(f"CREATE OR REPLACE TABLE raw_prices_pre2019 AS SELECT {PRODUCT_ID}, US FROM read_json_auto('{raw}/products/*/prices_pre2019.json', filename = true)")
    return con.execute("SELECT count(*) FROM raw_prices_pre2019").fetchall()[0][0]


def load_changes(con: duckdb.DuckDBPyConnection, raw: str) -> int:
    con.execute(f"CREATE OR REPLACE TABLE raw_changes AS SELECT * FROM read_json_auto('{raw}/products/*/changes.json')")
    return con.execute("SELECT count(*) FROM raw_changes").fetchall()[0][0]


def load_builds(con: duckdb.DuckDBPyConnection, raw: str) -> int:
    con.execute(f"CREATE OR REPLACE TABLE raw_builds AS SELECT {PRODUCT_ID}, json FROM read_json_objects('{raw}/products/*/builds/*.json', filename = true)")
    return con.execute("SELECT count(*) FROM raw_builds").fetchall()[0][0]


def load_all(con: duckdb.DuckDBPyConnection, key: str) -> dict[str, int]:
    """Load the backup at ``key`` into one raw table per file type; return the row counts.

    Each table loads on its own: if one fails, it's printed and skipped.
    """
    loads = {
        "raw_ids": load_ids,
        "raw_products": load_products,
        "raw_prices": load_prices,
        "raw_prices_pre2019": load_prices_pre2019,
        "raw_changes": load_changes,
        "raw_builds": load_builds,
    }
    counts = {}
    with tempfile.TemporaryDirectory() as raw:
        body = get_s3_client().get_object(Bucket=S3_BUCKET, Key=key)["Body"]
        with tarfile.open(fileobj=body, mode="r|xz") as tar:
            tar.extractall(raw, filter="data")

        for table, load in loads.items():
            try:
                counts[table] = load(con, raw)
            except duckdb.Error as e:
                print(f"{table} failed to load: {e}")
    return counts


if __name__ == "__main__":
    # uv run python -m elt.load
    from elt.extract import extract

    con = connect()
    print("loaded:", load_all(con, extract()))
    con.close()
