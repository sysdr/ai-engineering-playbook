"""The raw material for Spoke's context: help articles split into sections, and long chats."""

from __future__ import annotations

import random
import re

from playbook.data import spoke_data

SYSTEM = ("You are Spoke, the support assistant for Spoke & Chain. Answer from the help sections and the "
          "case notes below. Quote policy numbers exactly. At most 3 sentences. If unsure, pass the "
          "conversation to a colleague. Never promise a refund or repair outcome.")


def tokens(text: str) -> int:
    """Rough count for English; live code should use the provider's token counter."""
    return max(1, round(len(text) / 4))


def sections() -> list[dict]:
    out = []
    for path in sorted((spoke_data() / "help").glob("*.md")):
        body = path.read_text().split("---", 2)[2]
        if "audience: staff" in path.read_text():
            continue
        title = re.search(r"^# (.+)$", body, re.M).group(1)
        for i, part in enumerate(re.split(r"\n(?=## )", body)):
            text = part.strip()
            if len(text) > 40:
                out.append({"id": f"{path.stem}#{i}", "title": title, "text": text})
    return out


# (question, article the answer lives in, fact the reply needs)
QUESTIONS = [
    ("How much will you take off my refund if I mail the bike back?", "returns-policy", "$59"),
    ("When does the card refund show up after you get it?", "returns-policy", "3 to 5 business days"),
    ("How long do I have to report the damage?", "damaged-delivery", "7 days"),
    ("Can the spare battery ship to my cousin in Hawaii?", "ebike-battery-shipping", "48 contiguous"),
    ("Is the first tune-up free and until when?", "free-tuneup", "60 days"),
    ("The price dropped last week, do I get the difference?", "price-match", "14 days"),
    ("Can I swap it for a bigger frame instead?", "exchanges", "return window"),
    ("Do the gift cards they gave me expire?", "gift-cards", "never expire"),
    ("How do I fix the chain falling off on the big ring?", "chain-drops", "limit screw"),
    ("How long will the service take if I drop it off in April?", "service-booking", "2 to 4 days"),
]
PRODUCTS = ["Drift GRX", "Tern GSD cargo bike", "Volt City e-bike", "Ridge 29 trail bike", "kids' Hopper 20"]
CHATTER = ["ok thanks", "one sec, finding it", "I mostly ride on weekends with my daughter",
           "the weather has been terrible so I have not ridden much",
           "I bought it because my old bike was stolen outside the library last spring",
           "sorry, my phone keeps dropping the connection", "we are going on a trip next month",
           "is this a real person or a bot?", "the shop staff in store were really nice by the way",
           "I also looked at a few other brands before choosing yours"]


SPOKE_SAYS = ["Understood, take your time. I am here whenever you are ready to continue.",
              "No problem at all. Let me know what else you would like to check while we are here.",
              "Thanks for telling me. That helps me understand how you use the bike day to day.",
              "Happy to help with that. Is there anything else on the order you want me to look at?"]


def chats(n: int = 20, seed: int = 11) -> list[dict]:
    rng = random.Random(seed)
    out = []
    for i in range(n):
        q, article, fact = QUESTIONS[i % len(QUESTIONS)]
        order, product = rng.randint(3000, 9999), rng.choice(PRODUCTS)
        turns = [("customer", f"Hi, it's about order #{order}, the {product} I got on the 3rd."),
                 ("spoke", f"Thanks, I can see order #{order}. How can I help?")]
        for _ in range(rng.randint(25, 40)):
            turns.append(("customer", rng.choice(CHATTER)))
            turns.append(("spoke", rng.choice(SPOKE_SAYS)))
        out.append({"turns": turns, "question": q, "article": article,
                    "needs": [f"#{order}", fact], "order": order})
    return out
