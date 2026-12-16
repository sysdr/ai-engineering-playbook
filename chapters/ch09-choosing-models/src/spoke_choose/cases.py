"""Thirty Spoke & Chain cases in three tasks, ten each, with what a right answer must contain.

`difficulty` is used only by the offline simulated models (sims.py); graders never read it."""

from __future__ import annotations

INTENTS = ["refund", "return", "order_status", "repair_booking", "product_question", "warranty"]

TRIAGE = [
    ("Where is my order 4471? It said shipped on Monday.", "order_status", 0.05),
    ("I want my money back for the helmet, it never arrived.", "refund", 0.30),
    ("Can I book a brake bleed for Saturday at the Austin store?", "repair_booking", 0.05),
    ("Does the Drift GRX fit a 700x45 tire?", "product_question", 0.10),
    ("The jersey is too small. How do I send it back?", "return", 0.10),
    ("My frame cracked at the weld after four months of commuting.", "warranty", 0.35),
    ("You charged me twice for the same pump.", "refund", 0.45),
    ("Is the Tern cargo bike in stock in Denver or should I wait?", "product_question", 0.20),
    ("Bike shifts badly since the free tune-up, can you look again?", "repair_booking", 0.62),
    ("Got the wrong color gloves, want to swap or just return them, whichever is easier.", "return", 0.80),
]

REPLY = [
    ("How long do I have to return a bike?", ["30 days", "50 miles"], 0.10),
    ("Can I return clothing?", ["60 days", "tags"], 0.10),
    ("When will my card refund show up?", ["3 to 5 business days"], 0.15),
    ("What does it cost to return a complete bike by mail?", ["$59"], 0.25),
    ("Can you ship an e-bike battery to Hawaii?", ["ground", "48"], 0.40),
    ("My bike arrived with a bent part. What do I do?", ["7 days", "photos"], 0.45),
    ("Do gift cards expire?", ["never expire"], 0.10),
    ("Do you match an eBay price?", ["marketplace"], 0.55),
    ("When is my free tune-up due?", ["60 days"], 0.30),
    ("Can I return an e-bike battery I opened?", ["14 days", "unopened"], 0.75),
]

REFUND = [
    ("Bike $1,999 returned by mail, ridden 12 miles. Refund?", 1940.00, 0.30),
    ("Bike $1,999 returned in store, ridden 12 miles. Refund?", 1999.00, 0.20),
    ("Pedals $89 and shoes $140, both unused, returned by mail. Refund?", 229.00, 0.25),
    ("Bike $2,450 returned by mail after 70 miles. Refund?", 0.00, 0.55),
    ("Helmet bought at $120 nine days ago, now on sale at $96. Refund?", 24.00, 0.45),
    ("Helmet bought at $120 twenty days ago, now on sale at $96. Refund?", 0.00, 0.60),
    ("Bike $1,299 by mail plus lock $45 by mail, both within window, bike ridden 5 miles. Refund?",
     1285.00, 0.65),
    ("E-bike battery $649, seal opened, day 3, returned in store. Refund?", 0.00, 0.70),
    ("Custom wheel build $780, unused, day 2. Refund?", 0.00, 0.50),
    ("Bike $3,100 bought 25 days ago, price dropped to $2,900 eight days ago; customer now returns it "
     "by mail, ridden 20 miles. Refund?", 3041.00, 0.90),
]


def all_cases() -> list[dict]:
    out = []
    for task, rows in (("triage", TRIAGE), ("reply", REPLY), ("refund", REFUND)):
        for i, (text, expect, diff) in enumerate(rows, 1):
            out.append({"id": f"{task}-{i:02d}", "task": task, "input": text, "expect": expect,
                        "difficulty": diff})
    return out
