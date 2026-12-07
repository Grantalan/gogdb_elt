"""Transform: flatten the raw_ tables into clean tables in the same DuckDB.

Each table's SQL lives in its own file under ``sql/``:

    products      one row per product (plain columns, series_id -> series)
    series        one row per series
    tags          one row per tag
    product_tags  one row per product per tag
    prices        one row per product per price change (both price files)
    dlcs          one row per game per DLC
    publishers    one row per product per publisher
    comp_systems  one row per product per supported OS

Docs:
  - DuckDB unnest: https://duckdb.org/docs/stable/sql/query_syntax/unnest
"""

from __future__ import annotations

from pathlib import Path

import duckdb

# Where the .sql files live.
SQL_DIR = Path(__file__).resolve().parents[1] / "sql"


def read_sql(name: str) -> str:
    """Read ``sql/<name>.sql`` and return its text."""
    return (SQL_DIR / f"{name}.sql").read_text()


def products(con: duckdb.DuckDBPyConnection) -> int:
    """Build ``products`` from ``raw_products``; return its row count."""
    con.execute(read_sql("products"))
    return con.execute("SELECT count(*) FROM products").fetchall()[0][0]


def series(con: duckdb.DuckDBPyConnection) -> int:
    """Build ``series`` from ``raw_products``; return its row count."""
    con.execute(read_sql("series"))
    return con.execute("SELECT count(*) FROM series").fetchall()[0][0]


def tags(con: duckdb.DuckDBPyConnection) -> int:
    """Build ``tags`` from ``raw_products``; return its row count."""
    con.execute(read_sql("tags"))
    return con.execute("SELECT count(*) FROM tags").fetchall()[0][0]


def product_tags(con: duckdb.DuckDBPyConnection) -> int:
    """Build ``product_tags`` from ``raw_products``; return its row count."""
    con.execute(read_sql("product_tags"))
    return con.execute("SELECT count(*) FROM product_tags").fetchall()[0][0]


def prices(con: duckdb.DuckDBPyConnection) -> int:
    """Build ``prices`` from ``raw_prices`` and ``raw_prices_pre2019``; return its row count."""
    con.execute(read_sql("prices"))
    return con.execute("SELECT count(*) FROM prices").fetchall()[0][0]


def dlcs(con: duckdb.DuckDBPyConnection) -> int:
    """Build ``dlcs`` from ``raw_products``; return its row count."""
    con.execute(read_sql("dlcs"))
    return con.execute("SELECT count(*) FROM dlcs").fetchall()[0][0]


def publishers(con: duckdb.DuckDBPyConnection) -> int:
    """Build ``publishers`` from ``raw_products``; return its row count."""
    con.execute(read_sql("publishers"))
    return con.execute("SELECT count(*) FROM publishers").fetchall()[0][0]


def comp_systems(con: duckdb.DuckDBPyConnection) -> int:
    """Build ``comp_systems`` from ``raw_products``; return its row count."""
    con.execute(read_sql("comp_systems"))
    return con.execute("SELECT count(*) FROM comp_systems").fetchall()[0][0]


def run_transforms(con: duckdb.DuckDBPyConnection) -> dict[str, int]:
    """Run every transform and return ``{table_name: row_count}``."""
    return {
        "products": products(con),
        "series": series(con),
        "tags": tags(con),
        "product_tags": product_tags(con),
        "prices": prices(con),
        "dlcs": dlcs(con),
        "publishers": publishers(con),
        "comp_systems": comp_systems(con),
    }


if __name__ == "__main__":
    # uv run python -m elt.transform
    from elt.load import connect

    con = connect()
    try:
        print("transformed:", run_transforms(con))
    finally:
        con.close()
