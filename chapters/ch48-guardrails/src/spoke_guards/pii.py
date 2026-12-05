"""Redact payment cards before a message reaches logs, traces or the model.

Customers paste card numbers into chat. They also paste tracking numbers,
GPS-tracker IMEIs from e-bikes, bank references and gift cards. A regex for
"13 to 19 digits" catches the cards and a lot of everything else."""

from __future__ import annotations
import random
import re

RUN = re.compile(r"(?<![\w-])\d(?:[ -]?\d){12,18}(?![\w-])")
EMAIL = re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.]+\b")
PHONE = re.compile(r"(?<!\d)(?:\+91[ -]?)?[6-9]\d{4}[ -]?\d{5}(?!\d)|\(\d{3}\) ?\d{3}-\d{4}")
BRANDS = [  # (prefixes, lengths)
    (("4",), (13, 16, 19)),  # Visa
    (tuple(str(p) for p in range(51, 56)) + tuple(str(p) for p in range(2221, 2721)), (16,)),
    (("34", "37"), (15,)),  # Amex
    (("6011", "65"), (16, 19)),  # Discover
    (tuple(str(p) for p in range(3528, 3590)), (16, 19)),  # JCB
]


# --8<-- [start:luhn]
def luhn(digits: str) -> bool:
    total = 0
    for i, d in enumerate(reversed(digits)):
        n = int(d) * (2 if i % 2 else 1)
        total += n - 9 if n > 9 else n
    return total % 10 == 0


def looks_like_card(digits: str, need_luhn: bool = True) -> bool:
    brand = any(digits.startswith(p) and len(digits) in lens
                for prefixes, lens in BRANDS for p in prefixes)
    return brand and (luhn(digits) or not need_luhn)


def redact(text: str, level: str = "brand") -> str:
    def card(m):
        d = re.sub(r"\D", "", m.group())
        hit = {"naive": True, "luhn": luhn(d), "brand": looks_like_card(d),
               "brand, no Luhn": looks_like_card(d, need_luhn=False)}[level]  # fmt: skip
        return "[CARD]" if hit else m.group()

    text = RUN.sub(card, text)
    return PHONE.sub("[PHONE]", EMAIL.sub("[EMAIL]", text))
# --8<-- [end:luhn]


def _with_check(prefix: str, length: int, rng: random.Random) -> str:
    body = prefix + "".join(str(rng.randrange(10)) for _ in range(length - len(prefix) - 1))
    return body + next(str(c) for c in range(10) if luhn(body + str(c)))


def _spaced(d: str, rng: random.Random) -> str:
    sep = rng.choice(["", " ", "-"])
    return sep.join(d[i : i + 4] for i in range(0, len(d), 4))


def corpus(n: int = 2000, seed: int = 48):
    """(kind, message) pairs. Kinds that are cards should be redacted."""
    rng, out = random.Random(seed), []
    for _ in range(n):
        r = rng.random()
        if r < 0.20:
            p, L = rng.choice([("4", 16), ("53", 16), ("2223", 16), ("37", 15), ("6011", 16)])
            d = _with_check(p, L, rng)
            kind = "card"
            if rng.random() < 0.06:  # a typo: one digit wrong
                i = rng.randrange(len(d))
                d, kind = d[:i] + str((int(d[i]) + 1) % 10) + d[i + 1 :], "card with a typo"
            out.append((kind, f"my card is {_spaced(d, rng)}, can you charge the rest?"))
        elif r < 0.40:
            imei = _with_check(rng.choice(["35", "86"]), 15, rng)  # IMEIs pass Luhn by design
            out.append(("e-bike tracker IMEI", f"the GPS tracker on my Volt shows {imei}"))
        elif r < 0.60:
            ref = "".join(str(rng.randrange(10)) for _ in range(16))
            out.append(("bank reference", f"I paid by transfer, reference {ref}"))
        elif r < 0.75:
            out.append(("order number", f"where is order {rng.randint(100, 9999)}?"))
        elif r < 0.90:
            phone = f"+91 9{rng.randint(1000, 9999)} {rng.randint(10000, 99999)}"
            out.append(("phone", f"call me on {phone} after 6"))
        else:
            out.append(("frame serial", f"frame serial WTU{rng.randint(10**8, 10**9 - 1)}C"))
    return out


def scoreboard(level: str, seed: int = 48):
    rows: dict[str, list[int]] = {}
    for kind, msg in corpus(seed=seed):
        hit = "[CARD]" in redact(msg, level)
        rows.setdefault(kind, [0, 0])
        rows[kind][0] += hit
        rows[kind][1] += 1
    return rows
