"""Ten phone screenshots of the kind customers send, drawn with Pillow, and 20 questions about them."""

from __future__ import annotations

from PIL import Image, ImageDraw, ImageFont

W, H = 1179, 2556                       # a common phone screenshot size, in pixels
BIG, BODY, SMALL = 64, 40, 26           # text heights a real app uses at this resolution

# (title, [(text, size)], [(question, answer, size of the text holding the answer)])
SCREENS = [
    ("Order #6705", [("Status: Delayed at carrier", BODY), ("Tracking 1Z 999 AA1 01 2345 6784", SMALL)],
     [("What is the order number?", "6705", BIG), ("What is the tracking number?", "1Z 999 AA1 01 2345 6784", SMALL)]),
    ("Payment failed", [("Your card was declined", BODY), ("Error code 51 - insufficient funds", SMALL)],
     [("What went wrong?", "declined", BODY), ("What is the error code?", "51", SMALL)]),
    ("E-07", [("Check the display manual", BODY), ("Motor temperature high", SMALL)],
     [("What error does the display show?", "E-07", BIG), ("What does the small text say?", "Motor temperature high", SMALL)]),
    ("Return authorized", [("Drop off by Dec 22", BODY), ("RMA 88213", SMALL)],
     [("When is the drop-off deadline?", "Dec 22", BODY), ("What is the RMA number?", "88213", SMALL)]),
    ("My account", [("Club member since 2024", BODY), ("Member ID SC-55109", SMALL)],
     [("Since when is this a club member?", "2024", BODY), ("What is the member ID?", "SC-55109", SMALL)]),
    ("Service booked", [("Drop-off: Sat Dec 19, 10:00", BODY), ("Austin, 2nd St store", SMALL)],
     [("When is the drop-off?", "Dec 19", BODY), ("Which store?", "2nd St", SMALL)]),
    ("Your cart", [("Subtotal $1,349.00", BODY), ("Price match applied -$50.00", SMALL)],
     [("What is the subtotal?", "$1,349.00", BODY), ("How much was the price match?", "$50.00", SMALL)]),
    ("Claim #W-3381", [("Status: Waiting for photos", BODY), ("Opened Nov 28", SMALL)],
     [("What is the claim number?", "W-3381", BIG), ("What is the claim waiting for?", "photos", BODY)]),
    ("Gift card", [("Balance $75.00", BODY), ("Card ending 4471", SMALL)],
     [("What is the balance?", "$75.00", BODY), ("What are the last digits of the card?", "4471", SMALL)]),
    ("Delivered", [("Delivered Dec 3, 2:14 PM", BODY), ("Left at side door", SMALL)],
     [("When was it delivered?", "Dec 3", BODY), ("Where was it left?", "side door", SMALL)]),
]


def draw(i: int) -> Image.Image:
    title, lines, _ = SCREENS[i]
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 140], fill="#F1F5F9")
    d.text((60, 60), "9:41", font=ImageFont.load_default(SMALL), fill="#334155")
    d.text((60, 260), title, font=ImageFont.load_default(BIG), fill="#0F172A")
    y = 420
    for text, size in lines:
        d.text((60, y), text, font=ImageFont.load_default(size), fill="#334155" if size > SMALL else "#64748B")
        y += size * 3
    d.rounded_rectangle([60, H - 300, W - 60, H - 170], radius=30, fill="#2563EB")
    return img


def cases() -> list[dict]:
    return [{"screen": i, "question": q, "answer": a, "size": s}
            for i, (_, _, qs) in enumerate(SCREENS) for q, a, s in qs]
