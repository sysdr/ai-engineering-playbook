"""Question -> SQL with a compact schema, a semantic layer and a few examples."""

from __future__ import annotations
import re
import sqlite3
from playbook import llm

# --8<-- [start:semantic]
SEMANTIC_LAYER = """Business definitions (always use these):
- revenue = SUM(order_items.qty * order_items.unit_price_usd)
- "sold" or "sales" excludes orders with status 'cancelled' or 'returned'
- bikes are products whose category starts with 'bike:'  (e.g. 'bike:e-bike')
- a store is named by stores.city; dates are ISO text, compare with BETWEEN
- customers.email is private and cannot be queried"""
# --8<-- [end:semantic]

EXAMPLES = """Q: How many orders were placed online?
SQL: SELECT COUNT(*) FROM orders WHERE channel = 'online'
Q: Service revenue by store
SQL: SELECT s.city, ROUND(SUM(t.price_usd), 2) FROM service_tickets t JOIN stores s ON s.id = t.store_id GROUP BY s.city"""


def schema_text(path: str) -> str:
    """CREATE statements plus 3 sample values per text column, so the model sees real spellings.
    Built by the app on its own connection; the model's queries never get PRAGMA access."""
    con = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    out = []
    for name, ddl in con.execute(
        "SELECT name, sql FROM sqlite_master WHERE type = 'table'"
    ):
        out.append(ddl)
        for col, typ in [
            (r[1], r[2]) for r in con.execute(f"PRAGMA table_info({name})")
        ]:
            if typ == "TEXT" and col not in ("email", "name"):
                vals = [
                    v[0]
                    for v in con.execute(
                        f"SELECT DISTINCT {col} FROM {name} LIMIT 3"
                    )
                ]
                out.append(f"-- {name}.{col} examples: {vals}")
    return "\n".join(out)


SYSTEM = """You write one SQLite SELECT statement that answers the question.
{schema}

{semantic}

Examples:
{examples}

Reply with the SQL only, in a ```sql block."""


def to_sql(question: str, schema: str, model: str = "smart") -> str:
    sys = SYSTEM.format(schema=schema, semantic=SEMANTIC_LAYER, examples=EXAMPLES)
    reply = llm.complete(model, sys, question, max_tokens=400).text
    m = re.search(r"```sql\s*(.*?)```", reply, re.S)
    return (m.group(1) if m else reply).strip()
