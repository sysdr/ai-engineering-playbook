"""Generate the Spoke & Chain product catalog pages and the shop database.

Deterministic: running it twice gives byte-identical files.

    python data/spoke/make_catalog.py
"""
from __future__ import annotations
import json, pathlib, random, sqlite3
from datetime import date, timedelta

HERE = pathlib.Path(__file__).resolve().parent
R = random.Random(2026)

BIKES = [
    # model, family, builds [(build, price, groupset)], sizes, hanger, e-bike class
    ("Cadence", "road", [("105", 1899, "Shimano 105 12-speed"), ("Ultegra", 3299, "Shimano Ultegra Di2 12-speed"), ("Rival", 2699, "SRAM Rival AXS 12-speed")], "49 52 54 56 58 61", "SC-HG-01", None),
    ("Drift", "gravel", [("GRX", 1999, "Shimano GRX 2x12"), ("Apex", 1749, "SRAM Apex 1x12"), ("Rival XPLR", 2899, "SRAM Rival XPLR 1x13")], "49 52 54 56 58 61", "SC-HG-02", None),
    ("Switchback", "mountain", [("Trail 1", 2199, "Shimano Deore 1x12"), ("Trail 2", 3499, "Shimano XT 1x12"), ("Enduro", 4799, "SRAM GX Transmission")], "XS S M L XL", "UDH", None),
    ("Commute", "city", [("3", 749, "Shimano Altus 1x8"), ("7", 1099, "Shimano Nexus 7 internal hub")], "S M L", "SC-HG-04", None),
    ("Amp City", "e-bike", [("500", 2899, "Shimano Cues 1x10")], "S M L", "SC-HG-04", "Class 1"),
    ("Amp Cargo", "e-bike", [("625", 4299, "Enviolo stepless hub")], "one size", "none (hub gear)", "Class 2"),
    ("Amp Trail", "e-bike", [("750", 5499, "Shimano Deore 1x12")], "S M L XL", "UDH", "Class 1"),
    ("Amp Speed", "e-bike", [("625", 3999, "Shimano Cues 1x11")], "S M L", "SC-HG-04", "Class 3"),
    ("Sprout", "kids", [("16", 289, "single speed"), ("20", 399, "Shimano Tourney 1x7"), ("24", 499, "microSHIFT 1x8")], "16in 20in 24in", "SC-HG-05", None),
]

PARTS = [
    # sku, name, category, price, spec rows, torque, fits
    ("SC-DR-11", "Rear derailleur, 11-speed road", "drivetrain", 89, {"Speeds": "11", "Max cog": "34T", "Cable pull": "Shimano road 11"}, "8 to 10 Nm", "Cadence 105 (2023 to 2024 model years)"),
    ("SC-DR-12", "Rear derailleur, 12-speed road", "drivetrain", 119, {"Speeds": "12", "Max cog": "34T", "Cable pull": "Shimano road 12"}, "8 to 10 Nm", "Cadence 105, Drift GRX"),
    ("SC-DR-1X", "Rear derailleur, 12-speed mountain", "drivetrain", 99, {"Speeds": "12", "Max cog": "51T", "Clutch": "yes"}, "8 to 10 Nm", "Switchback Trail 1, Amp Trail"),
    ("SC-CH-11", "Chain, 11-speed", "drivetrain", 32, {"Speeds": "11", "Links": "116", "Connector": "quick link included"}, "n/a", "any 11-speed drivetrain"),
    ("SC-CH-12", "Chain, 12-speed", "drivetrain", 45, {"Speeds": "12", "Links": "126", "Connector": "quick link included"}, "n/a", "any Shimano 12-speed drivetrain"),
    ("SC-CS-1134", "Cassette 11-34, 11-speed", "drivetrain", 59, {"Range": "11-34T", "Freehub": "Shimano HG"}, "40 Nm lockring", "road and gravel 11-speed"),
    ("SC-CS-1236", "Cassette 11-36, 12-speed", "drivetrain", 79, {"Range": "11-36T", "Freehub": "Shimano HG L2"}, "40 Nm lockring", "Cadence 105, Drift GRX"),
    ("SC-CS-1051", "Cassette 10-51, 12-speed", "drivetrain", 139, {"Range": "10-51T", "Freehub": "Micro Spline"}, "40 Nm lockring", "Switchback Trail 1 and 2"),
    ("SC-HG-01", "Derailleur hanger 01", "frame", 24, {"Material": "6061 alloy", "Axle": "12 mm thru-axle"}, "1.5 Nm hanger bolts", "Cadence (all builds)"),
    ("SC-HG-02", "Derailleur hanger 02", "frame", 24, {"Material": "6061 alloy", "Axle": "12 mm thru-axle"}, "1.5 Nm hanger bolts", "Drift (all builds)"),
    ("SC-HG-04", "Derailleur hanger 04", "frame", 22, {"Material": "6061 alloy", "Axle": "quick release"}, "1.5 Nm hanger bolts", "Commute 3, Amp City, Amp Speed"),
    ("SC-HG-05", "Derailleur hanger 05", "frame", 18, {"Material": "steel", "Axle": "bolt-on"}, "1.5 Nm hanger bolts", "Sprout 20 and 24"),
    ("SC-ST-31", "Alloy stem 31.8 mm", "cockpit", 49, {"Clamp": "31.8 mm", "Lengths": "70 to 120 mm", "Rise": "±6°"}, "5 Nm faceplate and steerer", "most road, gravel and city bikes. See the safety recall for date codes 2601 to 2604"),
    ("SC-ST-35", "Trail stem 35 mm", "cockpit", 59, {"Clamp": "35 mm", "Lengths": "40 and 50 mm"}, "5 Nm faceplate, 6 Nm steerer", "Switchback, Amp Trail"),
    ("SC-HB-42C", "Carbon road handlebar", "cockpit", 219, {"Width": "38 to 44 cm", "Drop": "125 mm", "Weight": "245 g"}, "5 Nm max at stem", "Cadence Ultegra and Rival"),
    ("SC-HB-780", "Alloy riser bar 780 mm", "cockpit", 59, {"Width": "780 mm", "Rise": "20 mm"}, "5 Nm at stem", "Switchback, Amp Trail"),
    ("SC-SP-27C", "Carbon seat post 27.2", "cockpit", 129, {"Diameter": "27.2 mm", "Setback": "15 mm"}, "5 Nm clamp, carbon paste required", "Cadence, Drift"),
    ("SC-DP-150", "Dropper post 150 mm", "cockpit", 249, {"Travel": "150 mm", "Diameter": "31.6 mm", "Remote": "included"}, "6 Nm clamp", "Switchback, Amp Trail"),
    ("SC-BP-R", "Resin disc brake pads", "brakes", 22, {"Compound": "resin", "Fits": "Shimano 2-piston road and gravel"}, "n/a", "Cadence, Drift, Amp City"),
    ("SC-BP-M", "Metal disc brake pads", "brakes", 28, {"Compound": "sintered metal", "Fits": "Shimano 4-piston"}, "n/a", "Switchback, Amp Trail, Amp Cargo"),
    ("SC-RT-160", "Disc rotor 160 mm", "brakes", 39, {"Mount": "Center Lock", "Size": "160 mm"}, "40 Nm lockring", "road, gravel and city bikes"),
    ("SC-RT-203", "Disc rotor 203 mm", "brakes", 54, {"Mount": "6-bolt", "Size": "203 mm"}, "6 Nm per bolt", "Switchback Enduro, Amp Trail"),
    ("SC-TR-2840", "Road tire 700x28", "wheels", 54, {"Size": "700x28c", "Tubeless": "yes", "Weight": "290 g"}, "n/a", "Cadence"),
    ("SC-TR-4040", "Gravel tire 700x40", "wheels", 62, {"Size": "700x40c", "Tubeless": "yes", "Tread": "file center, knobbed sides"}, "n/a", "Drift"),
    ("SC-TR-2924", "Trail tire 29x2.4", "wheels", 79, {"Size": "29x2.4", "Tubeless": "yes", "Casing": "reinforced"}, "n/a", "Switchback, Amp Trail"),
    ("SC-TU-700", "Inner tube 700x28-35", "wheels", 9, {"Size": "700x28 to 35", "Valve": "Presta 48 mm"}, "n/a", "Cadence, Commute"),
    ("SC-SL-120", "Tubeless sealant 120 ml", "wheels", 14, {"Volume": "120 ml", "Life": "3 to 6 months"}, "n/a", "any tubeless tire"),
    ("SC-PD-FL", "Flat pedals", "contact", 49, {"Platform": "105 x 100 mm", "Pins": "10 per side"}, "35 Nm", "any bike"),
    ("SC-PD-SPD", "Clipless pedals, 2-bolt", "contact", 79, {"System": "SPD-compatible", "Float": "4°"}, "35 Nm", "any bike"),
    ("SC-SD-143", "Saddle 143 mm", "contact", 89, {"Width": "143 mm", "Rails": "chromoly"}, "8 to 12 Nm rail clamp", "any bike"),
    ("SC-BT-500", "E-bike battery 500 Wh", "e-bike", 649, {"Capacity": "500 Wh", "Voltage": "36 V", "Weight": "2.9 kg", "Charge time": "4.5 h with SC-CG-4A"}, "n/a", "Amp City"),
    ("SC-BT-625", "E-bike battery 625 Wh", "e-bike", 799, {"Capacity": "625 Wh", "Voltage": "36 V", "Weight": "3.4 kg", "Charge time": "5.5 h with SC-CG-4A"}, "n/a", "Amp Cargo, Amp Speed"),
    ("SC-BT-750", "E-bike battery 750 Wh", "e-bike", 899, {"Capacity": "750 Wh", "Voltage": "36 V", "Weight": "4.1 kg"}, "n/a", "Amp Trail"),
    ("SC-CG-4A", "E-bike charger 4 A", "e-bike", 119, {"Output": "4 A", "Input": "100 to 240 V"}, "n/a", "all Amp e-bikes"),
    ("SC-LT-F800", "Front light 800 lumen", "accessories", 69, {"Output": "800 lm", "Runtime": "1.5 h high, 10 h low", "Charging": "USB-C"}, "n/a", "any 31.8 or 35 mm bar"),
    ("SC-LT-R", "Rear light with brake sensing", "accessories", 39, {"Output": "100 lm", "Runtime": "8 h"}, "n/a", "any seat post"),
    ("SC-LK-U", "U-lock with cable", "accessories", 79, {"Shackle": "16 mm hardened steel", "Rating": "high security"}, "n/a", "any bike"),
    ("SC-HM-R", "Road helmet", "accessories", 129, {"Sizes": "S M L", "Rotational system": "yes", "Weight": "260 g"}, "n/a", "replace after any crash"),
    ("SC-TL-MT", "Multi-tool 16-in-1", "tools", 29, {"Bits": "2 to 8 mm hex, T25, T30", "Chain tool": "yes"}, "n/a", "included with every bike shipped"),
    ("SC-TL-TK", "Torque key 4, 5 and 6 Nm", "tools", 24, {"Presets": "4, 5, 6 Nm", "Bit": "4 mm hex"}, "n/a", "included with every bike shipped"),
    ("SC-TL-CC", "Chain checker", "tools", 15, {"Reads": "0.5% and 0.75%"}, "n/a", "8- to 12-speed chains"),
]

def slug(s): return s.lower().replace(" ", "-").replace("/", "-")

def bike_pages():
    out = {}
    for model, fam, builds, sizes, hanger, eclass in BIKES:
        for build, price, group in builds:
            pid = f"bike-{slug(model)}-{slug(build)}"
            weight = round(R.uniform(8.1, 9.8) if fam == "road" else R.uniform(9.4, 11.5) if fam == "gravel"
                           else R.uniform(13.0, 16.2) if fam == "mountain" else R.uniform(11.5, 14.0) if fam == "city"
                           else R.uniform(7.5, 11.0) if fam == "kids" else R.uniform(21.0, 33.0), 1)
            rows = [("Price", f"${price:,}"), ("Drivetrain", group), ("Sizes", sizes), ("Weight", f"{weight} kg"),
                    ("Derailleur hanger", hanger)]
            if eclass:
                bat = {"Amp City": "SC-BT-500", "Amp Cargo": "SC-BT-625", "Amp Speed": "SC-BT-625", "Amp Trail": "SC-BT-750"}[model]
                rng = {"SC-BT-500": "35 to 70 mi", "SC-BT-625": "40 to 85 mi", "SC-BT-750": "30 to 60 mi (trail)"}[bat]
                rows += [("E-bike class", eclass), ("Battery", bat), ("Range", rng)]
            body = f"# {model} {build}\n\nThe {model} {build} is a Spoke & Chain " + ("e-bike" if fam == "e-bike" else f"{fam} bike")
            body += {"road": " built for fast group rides and long days on pavement.",
                     "gravel": " that is as happy on dirt roads as on the commute.",
                     "mountain": " for singletrack, with a modern long-and-slack geometry.",
                     "city": " for commuting and errands, with fenders and a rack mount.",
                     "kids": " sized for young riders, with short-reach brake levers.",
                     "e-bike": " with a mid-drive motor and an integrated battery."}[fam]
            body += "\n\n## Specs\n\n| Spec | Value |\n| --- | --- |\n" + "".join(f"| {a} | {b} |\n" for a, b in rows)
            body += f"\n## Fit and sizing\n\nSee \"Choosing your frame size\". Available sizes: {sizes}.\n"
            out[pid] = (f"{model} {build}", "Bikes", body)
    return out

def part_pages():
    out = {}
    for sku, name, cat, price, spec, torque, fits in PARTS:
        pid = f"part-{sku.lower()}"
        body = f"# {name} ({sku})\n\n"
        body += "| Spec | Value |\n| --- | --- |\n" + f"| Part number | {sku} |\n| Price | ${price} |\n"
        body += "".join(f"| {a} | {b} |\n" for a, b in spec.items())
        body += f"| Torque | {torque} |\n\n## Fits\n\n{fits}.\n"
        out[pid] = (f"{name} ({sku})", "Parts", body)
    return out

def write_pages():
    d = HERE / "products"
    d.mkdir(exist_ok=True)
    pages = {**bike_pages(), **part_pages()}
    for pid, (title, sec, body) in pages.items():
        fm = f"---\nid: {pid}\ntitle: {title}\nsection: {sec}\naudience: public\nupdated: 2026-11-01\n---\n\n"
        (d / f"{pid}.md").write_text(fm + body)
    return pages

FIRST = "Ava Liam Noah Mia Zoe Leo Ivy Eli Ruby Kai Nora Owen Lila Finn Maya Jude Iris Theo Cora Sam".split()
LAST = "Park Nguyen Silva Okafor Larsen Haddad Kim Rossi Patel Brennan Moreau Tanaka Weber Quinn Alvarez".split()

def write_db(pages):
    db = HERE / "spoke.db"
    if db.exists():
        db.unlink()
    con = sqlite3.connect(db)
    con.executescript("""
    CREATE TABLE stores(id INTEGER PRIMARY KEY, city TEXT NOT NULL, state TEXT NOT NULL);
    CREATE TABLE customers(id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT NOT NULL, home_store INTEGER REFERENCES stores(id),
                           club_member INTEGER NOT NULL, joined DATE NOT NULL);
    CREATE TABLE products(sku TEXT PRIMARY KEY, name TEXT NOT NULL, category TEXT NOT NULL, price_usd REAL NOT NULL);
    CREATE TABLE orders(id INTEGER PRIMARY KEY, customer_id INTEGER REFERENCES customers(id), store_id INTEGER REFERENCES stores(id),
                        channel TEXT NOT NULL CHECK(channel IN ('online','store')), status TEXT NOT NULL, ordered_at DATE NOT NULL);
    CREATE TABLE order_items(order_id INTEGER REFERENCES orders(id), sku TEXT REFERENCES products(sku), qty INTEGER NOT NULL,
                             unit_price_usd REAL NOT NULL);
    CREATE TABLE service_tickets(id INTEGER PRIMARY KEY, customer_id INTEGER REFERENCES customers(id), store_id INTEGER REFERENCES stores(id),
                                 service TEXT NOT NULL, price_usd REAL NOT NULL, opened DATE NOT NULL, closed DATE);
    """)
    con.executemany("INSERT INTO stores VALUES (?,?,?)", [(1, "Portland", "OR"), (2, "Seattle", "WA"), (3, "Boise", "ID")])
    prods = []
    for model, fam, builds, *_ in BIKES:
        for build, price, _g in builds:
            prods.append((f"BK-{slug(model)}-{slug(build)}".upper(), f"{model} {build}", "bike:" + fam, float(price)))
    for sku, name, cat, price, *_ in PARTS:
        prods.append((sku, name, cat, float(price)))
    con.executemany("INSERT INTO products VALUES (?,?,?,?)", prods)
    custs = []
    for i in range(1, 401):
        name = f"{R.choice(FIRST)} {R.choice(LAST)}"
        custs.append((i, name, f"customer{i}@example.com", R.choice([1, 1, 2, 2, 3]), int(R.random() < 0.35),
                      str(date(2022, 1, 1) + timedelta(days=R.randrange(0, 1400)))))
    con.executemany("INSERT INTO customers VALUES (?,?,?,?,?,?)", custs)
    oid = 0
    items = []
    orders = []
    start = date(2025, 1, 1)
    for _ in range(2400):
        oid += 1
        c = R.choice(custs)
        d = start + timedelta(days=R.randrange(0, 700))
        ch = "online" if R.random() < 0.55 else "store"
        st = R.choices(["delivered", "shipped", "returned", "cancelled", "processing"], [80, 6, 7, 3, 4])[0]
        orders.append((oid, c[0], c[3], ch, st, str(d)))
        for _k in range(R.choice([1, 1, 1, 2, 2, 3])):
            p = R.choice(prods) if R.random() < 0.2 else R.choice([p for p in prods if not p[2].startswith("bike")])
            items.append((oid, p[0], 1 if p[2].startswith("bike") else R.choice([1, 1, 2]), p[3]))
    con.executemany("INSERT INTO orders VALUES (?,?,?,?,?,?)", orders)
    con.executemany("INSERT INTO order_items VALUES (?,?,?,?)", items)
    svc = [("Flat repair", 15), ("Basic tune-up", 79), ("Full tune-up", 129), ("Complete overhaul", 189),
           ("Wheel true", 25), ("Hydraulic brake bleed", 35), ("E-bike diagnostic", 45)]
    tickets = []
    for t in range(1, 901):
        c = R.choice(custs)
        s, p = R.choices(svc, [20, 30, 15, 6, 12, 10, 7])[0]
        o = date(2025, 1, 1) + timedelta(days=R.randrange(0, 700))
        cl = None if R.random() < 0.05 else str(o + timedelta(days=R.randrange(0, 7)))
        tickets.append((t, c[0], R.choice([1, 2, 3]), s, float(p), str(o), cl))
    con.executemany("INSERT INTO service_tickets VALUES (?,?,?,?,?,?,?)", tickets)
    con.commit()
    con.close()

if __name__ == "__main__":
    pages = write_pages()
    write_db(pages)
    print(len(pages), "product pages; spoke.db written")
