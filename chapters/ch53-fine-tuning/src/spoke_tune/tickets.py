"""Support tickets with known intents, for training and testing the router.

Each intent has templates used for training and *held-out* templates that
only appear in the test set. Scoring on held-out wording is what tells you
the model learned the intent, not the sentence."""

from __future__ import annotations
import random

INTENTS = ["order", "returns", "refund", "warranty", "sizing", "product", "shipping", "account"]

BIKES = ["Amp City 500", "Amp Trail 750", "Cadence 105", "Commute 3", "Drift GRX",
         "Switchback Trail 2", "Sprout 20", "Amp Cargo 625"]
PARTS = ["chain", "cassette", "rear derailleur", "dropper post", "front light", "saddle",
         "brake pads", "e-bike charger"]

# intent -> (training templates, held-out templates)
TEMPLATES = {
    "order": (["where is order {o}?", "has order {o} shipped yet", "order {o} still says processing",
               "when will my {p} arrive? order {o}", "tracking for {o} hasn't moved in {n} days",
               "can you check on order {o} please"],
              ["it's been {n} days and no sign of {o}", "any update on my {b} order {o}?"]),
    "returns": (["can I return a {p} I opened?", "how long do I have to return the {b}",
                 "what is the return window for e-bikes", "I want to send back the {p}, it's unused",
                 "do returns cost anything", "return policy for a {b} I rode once?"],
                ["is it too late to give back the {b}? bought it {n} days ago",
                 "changed my mind about the {p}, can it go back"]),
    "refund": (["please refund order {o}", "I want my money back for the {p}",
                "refund for {o} hasn't reached my card", "you charged me twice for {o}, refund one",
                "cancel {o} and refund me", "when does my refund for the {b} come through"],
               ["still waiting on the money from {o}", "my card shows the {p} charge, I returned it"]),
    "warranty": (["the frame on my {b} cracked, is it covered", "{p} failed after {n} weeks, warranty?",
                  "does the warranty cover the {b} battery", "my {b} motor makes a grinding noise",
                  "is a bent derailleur hanger a warranty claim", "how do I file a warranty claim"],
                 ["the {p} broke on its own after {n} rides", "paint is bubbling on my {b} frame"]),
    "sizing": (["what size {b} for {h} cm?", "I'm {h} cm, which frame size", "does the {b} run small",
                "my kid is {k} years old, which Sprout fits", "medium or large {b} for {h} cm",
                "is there a size chart for the {b}"],
               ["between sizes at {h} cm, help", "will the {b} fit someone {h} cm tall"]),
    "product": (["what's the range of the {b}?", "does the {b} take wider tires",
                 "is the {p} compatible with the {b}", "how much does the {b} weigh",
                 "which bike is best for gravel", "what gearing does the {b} have"],
                ["can the {b} carry two kids", "which {p} works with an 11-speed setup"]),
    "shipping": (["do you ship to Alaska", "how much is express shipping", "can I pick up the {b} in store",
                  "do you ship e-bike batteries", "how long does standard shipping take",
                  "is shipping free over $50"],
                 ["can the {p} get here by Friday", "what does it cost to send a {b} to Canada"]),
    "account": (["I can't log in", "how do I change my email", "reset my password please",
                 "my account is locked", "delete my account and data", "I never got the sign-in link"],
                ["the site says my password is wrong but it isn't", "update the phone number on my profile"]),
}  # fmt: skip

# Wording from production that the router got wrong and staff corrected
# (Chapter 55 learns from these). Not used in training or testing here.
FEEDBACK = {
    "order": ["my {b} was supposed to be here {n} days ago", "nothing has shown up for {o} yet",
              "is {o} lost? still no package"],
    "returns": ["{p} doesn't fit my bike, how do I send it back", "can I bring the {b} back to the store",
                "need a return label for the {p}"],
    "refund": ["where is my money for the {p}", "I returned {o} weeks ago and got nothing back",
               "you owe me for the {p} I sent back"],
    "warranty": ["the {p} snapped after {n} weeks, will you replace it", "my {b} battery died after a month",
                 "crack near the weld on my {b}"],
    "sizing": ["I'm {h} cm, will a small {b} be too cramped", "which wheel size for a {k} year old",
               "reach feels long on my {b}, should I size down"],
    "product": ["how many gears does the {b} have", "will a {p} fit the {b}",
                "top speed on the {b}?"],
    "shipping": ["can you send the {p} to my office", "how fast can a {b} get to Denver",
                 "do you deliver on weekends"],
    "account": ["the login code never shows up", "I want to use a different email to sign in",
                "can't get into my account on the app"],
}  # fmt: skip


def _fill(t: str, rng: random.Random) -> str:
    return t.format(o=f"SC-{rng.randint(10000, 99999)}", p=rng.choice(PARTS), b=rng.choice(BIKES),
                    n=rng.randint(2, 30), h=rng.randint(150, 195), k=rng.randint(4, 11))


def _mess(s: str, rng: random.Random) -> str:
    """Real tickets are messy: capitals, missing punctuation, a typo."""
    if rng.random() < 0.5:
        s = s[0].upper() + s[1:]
    if rng.random() < 0.3:
        s = s.rstrip("?.")
    if rng.random() < 0.2 and len(s) > 6:
        i = rng.randrange(1, len(s) - 2)
        s = s[:i] + s[i + 1] + s[i] + s[i + 2:]
    return s


def make(n: int, split: str = "train", seed: int = 53) -> list[tuple[str, str]]:
    """n (ticket, intent) pairs, balanced over intents. split: train, test or feedback."""
    rng = random.Random(f"{seed}-{split}")
    pick = {"train": lambda i: TEMPLATES[i][0], "test": lambda i: TEMPLATES[i][1],
            "feedback": lambda i: FEEDBACK[i]}[split]
    out = []
    for i in range(n):
        intent = INTENTS[i % len(INTENTS)]
        out.append((_mess(_fill(rng.choice(pick(intent)), rng), rng), intent))
    rng.shuffle(out)
    return out
