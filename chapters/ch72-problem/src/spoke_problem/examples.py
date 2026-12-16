"""Twenty real repair requests from shop inboxes, labeled by the mechanic who took the job."""

INTAKE = [
    ("Rear tire goes flat every morning.", "puncture"),
    ("Front brake squeals and barely stops me.", "brakes"),
    ("Gears skip when I push hard uphill.", "gears"),
    ("Chain fell off twice on the way to work.", "chain"),
    ("Back wheel wobbles side to side.", "wheel"),
    ("E-bike battery dies after 10 km now.", "battery"),
    ("Fork feels harsh and leaks oil.", "suspension"),
    ("Not serviced in two years, it feels tired.", "service"),
    ("Creaking from the pedal area on every stroke.", "bottom bracket"),
    ("Handlebars knock when I brake hard.", "headset"),
    ("Shifter cable snapped.", "gears"),
    ("Disc brake rubs constantly.", "brakes"),
    ("Slow leak in the front tube.", "puncture"),
    ("Rusty chain makes a grinding noise.", "chain"),
    ("Clicking noise somewhere when I ride.", "inspect"),
    ("Charger light blinks red and the battery won't charge.", "battery"),
    ("Rear shock bottoms out on small bumps.", "suspension"),
    ("Want a full tune-up before a sportive.", "service"),
    ("Spokes keep breaking on the rear wheel.", "wheel"),
    ("My breaks feel spongy.", "brakes"),
]
JOBS = sorted({j for _, j in INTAKE} - {"inspect"})
