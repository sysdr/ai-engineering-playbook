"""Typed reads over the catalog. Every function takes what it needs and returns plain data."""

from __future__ import annotations

import logging
import sqlite3
from dataclasses import dataclass

from .settings import Settings

log = logging.getLogger("spoke_tool.catalog")


# --8<-- [start:catalog]
@dataclass(frozen=True)
class Product:
    sku: str
    name: str
    category: str
    price_usd: float


class NotFound(LookupError):
    pass


def connect(s: Settings) -> sqlite3.Connection:
    # (1) read-only: a lookup tool can never change the data
    return sqlite3.connect(f"file:{s.db}?mode=ro", uri=True)


def get(con: sqlite3.Connection, sku: str) -> Product:
    sql = "SELECT sku, name, category, price_usd FROM products WHERE sku = ?"
    row = con.execute(sql, (sku.upper(),)).fetchone()  # (2) parameters, never f-strings
    if row is None:
        raise NotFound(sku)
    return Product(*row)


def search(con: sqlite3.Connection, term: str, limit: int) -> list[Product]:
    rows = con.execute(
        "SELECT sku, name, category, price_usd FROM products "
        "WHERE name LIKE ? OR category LIKE ? ORDER BY price_usd LIMIT ?",
        (f"%{term}%", f"%{term}%", limit),
    ).fetchall()
    log.info("search term=%r hits=%d", term, len(rows))
    return [Product(*r) for r in rows]


# --8<-- [end:catalog]
