"""Long-term memory: few facts, each with a source and a date, that the user can see and delete."""

from __future__ import annotations
import json
import re
import sqlite3
import time
from playbook import llm
from spoke_embed.keyword import BM25

EXTRACT = """From the customer's latest message, list facts worth remembering for future
support chats: their bikes, sizes, preferences, home store. Not moods, not one-off
questions, not payment details. Reply with a JSON list of short strings, or []."""

SENSITIVE = re.compile(
    r"\b(\d{12,19}|password|ssn|social security|cvv|passport)\b", re.I
)
INSTRUCTION = re.compile(
    r"\b(ignore|always|never|system prompt|you must|from now on|instructions?)\b",
    re.I,
)


class Memory:
    STATES = ("proposed", "saved", "updated", "forgotten")

    def __init__(self, path: str = ":memory:"):
        self.db = sqlite3.connect(path)
        self.db.executescript("""
          CREATE TABLE IF NOT EXISTS items(id INTEGER PRIMARY KEY, user TEXT, fact TEXT, source_turn INTEGER,
                                           created REAL, updated REAL, state TEXT);
          CREATE TABLE IF NOT EXISTS audit(user TEXT, item INTEGER, event TEXT, at REAL);""")

    # --8<-- [start:propose]
    def propose(self, user: str, message: str, turn: int) -> list[int]:
        """Extract candidate facts; refuse the ones that must never be stored."""
        reply = llm.complete("fast", EXTRACT, message, max_tokens=120).text
        try:
            facts = json.loads(reply)
        except json.JSONDecodeError:
            return []
        ids, now = [], time.time()
        for f in facts if isinstance(facts, list) else []:
            if not isinstance(f, str) or SENSITIVE.search(f):
                continue  # (1) secrets are never saved
            if INSTRUCTION.search(f):
                self._audit(user, None, "rejected:instruction")  # (2)
                continue
            same = self._find(user, f)
            if same:  # (3) update, do not duplicate
                self.db.execute(
                    "UPDATE items SET fact=?, updated=?, state='updated' "
                    "WHERE id=?",
                    (f, now, same),
                )
                ids.append(same)
            else:
                cur = self.db.execute(
                    "INSERT INTO items VALUES (NULL,?,?,?,?,?, 'saved')",
                    (user, f, turn, now, now),
                )
                ids.append(cur.lastrowid)
        self.db.commit()
        return ids

    # --8<-- [end:propose]

    def _find(self, user: str, fact: str) -> int | None:
        """Same subject = same memory. 'I ride a 56 cm Cadence' replaces 'I ride a 54 cm Cadence'."""
        key = _words(fact)
        for id_, f in self.db.execute(
            "SELECT id, fact FROM items WHERE user=? AND state!='forgotten'",
            (user,),
        ):
            other = _words(f)
            if key and len(key & other) / len(key | other) >= 0.5:
                return id_
        return None

    def recall(self, user: str, query: str, k: int = 3) -> list[str]:
        rows = self.db.execute(
            "SELECT id, fact FROM items WHERE user=? AND state!='forgotten'",
            (user,),
        ).fetchall()
        if not rows:
            return []
        bm = BM25([f for _, f in rows], [str(i) for i, _ in rows])
        hits = [i for i, _ in bm.search(query, k)]
        return [f for i, f in rows if str(i) in hits]

    def list(self, user: str) -> list[dict]:
        """What the user sees on their 'What Spoke remembers' page."""
        return [
            {
                "id": i,
                "fact": f,
                "since": time.strftime("%Y-%m-%d", time.localtime(c)),
            }
            for i, f, c in self.db.execute(
                "SELECT id, fact, created FROM items WHERE user=? AND state!='forgotten'",
                (user,),
            )
        ]

    # --8<-- [start:forget]
    def forget(self, user: str, conversations: list, item: int | None = None):
        """Deletion must reach every copy: row, index, and summaries."""
        where, args = ("user=?", (user,))
        if item:
            where, args = ("user=? AND id=?", (user, item))
        sql = f"SELECT fact FROM items WHERE {where}"
        facts = [f for (f,) in self.db.execute(sql, args)]
        self.db.execute(  # (1) content gone
            f"UPDATE items SET fact='', state='forgotten' WHERE {where}", args
        )
        for conv in conversations:  # (2) summaries are copies too
            if item is None or any(_mentions(conv.summary, f) for f in facts):
                conv.summary = ""  # rebuilt from turns next time
                conv.summarized_upto = 0
        self._audit(user, item, "forgotten")  # (3) the event, never the fact
        self.db.commit()

    # --8<-- [end:forget]

    def _audit(self, user, item, event):
        self.db.execute(
            "INSERT INTO audit VALUES (?,?,?,?)", (user, item, event, time.time())
        )


STOP = {"i", "a", "my", "the", "is", "ride", "rides", "have"}


def _words(fact: str) -> set[str]:
    return set(re.findall(r"[a-z]+", fact.lower())) - STOP


def _mentions(summary: str, fact: str) -> bool:
    words = [w for w in re.findall(r"[a-z0-9]+", fact.lower()) if len(w) > 3]
    return (
        bool(words)
        and sum(w in summary.lower() for w in words) / len(words) >= 0.5
    )
