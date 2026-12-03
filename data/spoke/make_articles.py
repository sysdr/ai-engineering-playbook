"""Hand-written Spoke & Chain help-center articles (the ground truth the evals point at)."""
import pathlib, sys

OUT = pathlib.Path(__file__).resolve().parent / "help"
A = {}

def art(id, title, updated, body, audience="public", section="Help"):
    A[id] = (title, updated, audience, section, body.strip() + "\n")

art("returns-policy", "Returns and refunds", "2026-10-14", """
# Returns and refunds

You can return most things you buy from Spoke & Chain, online or in a store. The window starts on the day you receive the item.

| Item | Return window | Condition |
| --- | --- | --- |
| Complete bikes | 30 days | Ridden under 50 miles, no crash damage |
| Parts and accessories | 60 days | Unused, in original packaging |
| Clothing and shoes | 60 days | Unworn, tags attached |
| E-bike batteries | 14 days | Unopened seal |
| Custom builds and wheel builds | Not returnable | |

## How refunds are paid

Refunds go back to the original payment method. Card refunds show up in 3 to 5 business days after we inspect the return. Gift card purchases are refunded to a new gift card.

## Return shipping

Returns of parts and clothing ship free with the prepaid label in your order email. Returning a complete bike costs a flat $59 for the bike box and freight, taken from your refund. Returns in a store are always free.
""", section="Orders")

art("exchanges", "Exchanging an item for a different size or color", "2026-08-02", """
# Exchanging an item

Need a different size or color? Start an exchange from **Orders › Exchange** in your account within the return window. We ship the replacement as soon as the carrier scans your return, so you are not left waiting.

## Bike frame size exchanges

If a new bike does not fit, you can exchange it for another frame size of the same model within 30 days, even if it has been ridden up to 100 miles. We cover freight both ways for one size exchange per order.

## Price differences

If the new item costs more, we charge the difference when it ships. If it costs less, we refund the difference to your original payment method.
""", section="Orders")

art("cancel-order", "Cancelling or changing an order", "2026-09-21", """
# Cancelling or changing an order

You can cancel or edit an online order for **1 hour** after you place it, from **Orders › Manage**. After that the order is in our warehouse queue and can no longer be changed.

## After the 1-hour window

Let the order arrive and use a normal return. If it has not shipped yet, contact support and we will try to stop it, but we cannot promise.

## Changing the delivery address

Address changes after the window are only possible through the carrier once the parcel ships. Use the tracking link and choose "Hold at location" or "Redirect".
""", section="Orders")

art("order-tracking", "Tracking your order", "2026-07-11", """
# Tracking your order

Every order gets an email with a tracking link the moment it leaves our warehouse. You can also see the status in **Orders** in your account.

| Status | What it means |
| --- | --- |
| Received | Payment approved, waiting to be picked |
| Picking | A person is packing your order |
| Shipped | The carrier has it; tracking is live |
| Out for delivery | Arrives today |
| Ready for pickup | Waiting at the store you chose |

If tracking has not moved for 4 business days, contact support and we will open a trace with the carrier.
""", section="Orders")

art("shipping-options", "Shipping options and delivery times", "2026-10-01", """
# Shipping options and delivery times

We ship to the United States and Canada only.

| Method | Delivery time | Cost |
| --- | --- | --- |
| Standard | 3 to 6 business days | Free over $75, otherwise $8 |
| Express | 1 to 2 business days | $24 |
| Bike freight | 5 to 8 business days | $49 per bike, free over $1,500 |
| Store pickup | Same day if in stock | Free |

Orders placed before 1 pm Pacific on a business day leave the warehouse the same day. Canadian orders may be charged duties and GST by the carrier on delivery.
""", section="Shipping")

art("international-shipping", "Do you ship outside the US and Canada?", "2026-05-19", """
# Shipping outside the US and Canada

At the moment we only ship to addresses in the United States and Canada, including Alaska, Hawaii and Puerto Rico. We do not ship to freight forwarders or parcel-forwarding services, because damage claims cannot be made through them.

If you live elsewhere, many of the brands we carry sell through local dealers. The brand's own website lists them.
""", section="Shipping")

art("damaged-delivery", "My order arrived damaged", "2026-06-30", """
# My order arrived damaged

Sorry about that. Please do three things within **7 days** of delivery:

1. Take photos of the box, the packing and the damage, before you throw anything away.
2. Keep the box. The carrier may want to inspect it.
3. Open **Orders › Report a problem** and upload the photos.

We ship a replacement part or bike as soon as the claim is approved, usually within 2 business days. You do not need to wait for the carrier to finish its investigation.

A bent derailleur hanger is the most common shipping damage on bikes. We send a free replacement hanger the same day.
""", section="Shipping")

art("warranty-overview", "Warranty coverage", "2026-09-05", """
# Warranty coverage

Spoke & Chain house-brand bikes carry this warranty for the original owner. Other brands follow the maker's warranty, and we handle the claim for you.

| Part | Coverage |
| --- | --- |
| Frame and rigid fork | Lifetime, original owner |
| Suspension forks and shocks | 2 years |
| Components (brakes, gears, wheels) | 2 years |
| E-bike motor and display | 2 years |
| E-bike battery | 2 years or 500 full charge cycles, whichever comes first |
| Paint and decals | 1 year |

## What is not covered

Normal wear (chains, cassettes, brake pads, tires, grips), crash damage, improper assembly, and damage from racing or jumps are not covered. A frame crack caused by a crash is covered by the crash replacement program instead.
""", section="Warranty")

art("warranty-claim", "How to make a warranty claim", "2026-09-05", """
# How to make a warranty claim

1. Open **Support › Warranty claim** and enter your order number or the frame serial number. The serial is stamped under the bottom bracket.
2. Upload clear photos of the problem and one photo of the whole bike.
3. We reply within 2 business days with a decision or a request to inspect the bike in a store.

## How long it takes

Most component claims are settled in 5 to 7 days. Frame replacements take longer because the frame ships from the factory: plan for 3 to 5 weeks. We lend you a loaner bike from any store while you wait, if one is available.
""", section="Warranty")

art("crash-replacement", "Crash replacement program", "2026-04-12", """
# Crash replacement program

Crashed and broke a Spoke & Chain frame? Within 3 years of purchase, the original owner can buy a replacement frame or a new complete bike of the same model at **40% off** the current price.

You need the original order number and photos of the damage. The program covers one replacement per bike. It does not apply to bikes bought used, or to other brands.
""", section="Warranty")

art("price-match", "Price match", "2026-08-18", """
# Price match

If you find the same new item cheaper at a local bike shop or at a major US or Canadian retailer's own website, we match the price. Show us the listing at checkout in a store, or ask support before you order online.

We do not match marketplaces (Amazon third-party sellers, eBay, Facebook Marketplace), clearance or open-box items, or bundle deals. Price matching is not available after purchase, except during the 14-day price protection described below.

## 14-day price protection

If we lower the price of something you bought within the last 14 days, we refund the difference. Ask support with your order number.
""", section="Pricing")

art("gift-cards", "Gift cards", "2026-03-03", """
# Gift cards

Spoke & Chain gift cards come as email cards ($25 to $500) or plastic cards in stores. They never expire and have no fees.

Gift cards cannot be exchanged for cash, except where state law requires it. You can use several gift cards on one order. Lost plastic cards can be replaced only if you have the receipt with the card number.
""", section="Pricing")

art("financing", "Paying over time", "2026-10-20", """
# Paying over time

Orders of $800 or more can be paid over 6, 12 or 24 months through our financing partner. The 12-month plan is 0% APR for approved buyers. The 24-month plan carries interest; your rate is shown before you accept.

Applying takes about 2 minutes at checkout and does a soft credit check that does not affect your score. If you return an item bought on a plan, the plan balance is reduced by the refund amount.
""", section="Pricing")

art("student-discount", "Student and military discounts", "2026-01-15", """
# Student and military discounts

Students in college or university get 10% off full-price items, after verifying through our student verification partner at checkout. Active military, veterans and first responders get 12% off after a similar check.

The discounts do not stack with each other, with sale prices or with Spoke Club rewards, and they do not apply to gift cards or service labor.
""", section="Pricing")

art("trade-in", "Trading in your old bike", "2026-07-07", """
# Trading in your old bike

Bring your old bike to any Spoke & Chain store and get store credit toward a new one. A mechanic inspects it in about 20 minutes and makes an offer on the spot.

Credit is based on model, age and condition. As a rough guide, a well-kept bike under 5 years old gets 25% to 45% of its original price. We accept adult bikes from major brands; we do not accept department-store bikes or bikes with cracked frames.
""", section="Pricing")

art("sizing-guide", "Choosing your frame size", "2026-06-11", """
# Choosing your frame size

Frame size depends on your height and, for a closer fit, your inseam. Use this table as a starting point.

| Rider height | Road and gravel | Mountain |
| --- | --- | --- |
| 5'0" to 5'4" (152 to 163 cm) | 49 to 51 cm | XS |
| 5'4" to 5'8" (163 to 173 cm) | 52 to 54 cm | S |
| 5'8" to 6'0" (173 to 183 cm) | 55 to 56 cm | M |
| 6'0" to 6'3" (183 to 191 cm) | 57 to 58 cm | L |
| over 6'3" (191 cm) | 60 to 61 cm | XL |

If you fall between two sizes, pick the smaller one for a more upright, nimble ride and the larger one for a stretched-out position. A free fit check is included with every bike bought in a store.
""", section="Buying a bike")

art("test-rides", "Test rides", "2026-02-27", """
# Test rides

Every store has demo bikes you can ride in the parking lot or on a short loop nearby. Bring a photo ID and closed-toe shoes. Riders under 18 need a parent or guardian present.

For e-bikes and mountain bikes, book a longer 2-hour demo for $30 from the store page. The fee is refunded if you buy that bike within 30 days.
""", section="Buying a bike")

art("bike-assembly", "Assembling a bike shipped to your home", "2026-05-02", """
# Assembling a bike shipped to your home

Bikes ship about 85% assembled. You attach the handlebar, front wheel, pedals and seat post. Allow 30 to 45 minutes. The box includes the multi-tool and a torque key you need.

1. Install the handlebar in the stem and tighten the faceplate bolts evenly to 5 Nm.
2. Fit the front wheel and close the thru-axle firmly.
3. Grease the pedal threads. The left pedal tightens counter-clockwise.
4. Insert the seat post to at least the minimum-insert line.

Bring the bike to any store within 60 days for a free safety check and tune-up. Assembly mistakes are the most common cause of warranty denials, so we recommend it.
""", section="Buying a bike")

art("free-tuneup", "Free first tune-up", "2026-05-02", """
# Free first tune-up

Every bike bought from us gets a free tune-up within **60 days** of purchase. New cables stretch and bolts settle in the first weeks of riding, so the first tune-up is when shifting and brakes get dialed in.

Book it from the store page or walk in. It covers gear and brake adjustment, bolt checks and wheel truing. Parts are not included.
""", section="Service")

art("service-menu", "Service menu and prices", "2026-11-03", """
# Service menu and prices

| Service | Price | Typical time |
| --- | --- | --- |
| Flat repair (labor) | $15 | While you wait |
| Basic tune-up | $79 | 2 days |
| Full tune-up | $129 | 3 days |
| Complete overhaul | $189 | 5 days |
| Wheel true | $25 per wheel | 1 day |
| Hydraulic brake bleed | $35 per brake | 1 day |
| E-bike diagnostic | $45 | 2 days |

Parts are extra. A basic tune-up covers adjustment and safety checks. The full tune-up adds drivetrain cleaning. The complete overhaul strips the bike to the frame.
""", section="Service")

art("service-booking", "Booking a repair or service", "2026-11-03", """
# Booking a repair or service

Book online from the store page, pick a drop-off day, and we text you when the bike is ready. Turnaround times on the service menu are typical; in spring (March to June) add 2 to 4 days.

We call before doing any work that costs more than $50 over the estimate. Bikes left more than 30 days after we tell you they are ready are charged $5 per day for storage.
""", section="Service")

art("chain-drops", "My chain keeps falling off", "2026-08-25", """
# My chain keeps falling off

A chain that drops off the chainring or cassette is usually caused by one of three things.

## Limit screws out of adjustment

The derailleur has two limit screws, marked H and L. If the chain falls off the smallest cog, turn the H screw a quarter turn clockwise. If it falls into the spokes, turn the L screw a quarter turn clockwise and shift again.

## A bent derailleur hanger

The hanger is the small replaceable piece that holds the rear derailleur. After a fall or shipping it can bend, and the gears stop lining up. We carry hangers for every bike we sell.

## A worn or too-long chain

See "Checking chain wear". If none of this fixes it, a basic tune-up will.
""", section="Maintenance")

art("shifting-skips", "Gears skip or shift on their own", "2026-08-25", """
# Gears skip or shift on their own

On a new bike, gears that skip after a few weeks usually mean the shift cable has stretched. Turn the barrel adjuster on the rear derailleur half a turn counter-clockwise, then test each gear. Repeat until the chain moves up one cog per click.

If the bike is older, a worn chain and cassette skip under hard pedaling, even when perfectly adjusted. Replace both together.
""", section="Maintenance")

art("squeaky-brakes", "Squeaky or weak disc brakes", "2026-06-02", """
# Squeaky or weak disc brakes

Squealing disc brakes are almost always contaminated pads or rotors. Oil from a chain lube, a car's bike rack or your fingers is enough.

1. Clean the rotor with isopropyl alcohol and a clean cloth.
2. Lightly sand the pads with fine sandpaper, or replace them if they look glazed.
3. Bed in the brakes: 10 firm stops from walking speed.

If the lever feels soft or pulls to the bar, the hydraulic brake needs a bleed. That is a $35 service per brake.
""", section="Maintenance")

art("flat-prevention", "Preventing flat tires", "2026-04-22", """
# Preventing flat tires

Most flats come from low pressure, not sharp objects. Check pressure weekly with a gauge.

Tubeless tires with sealant seal most small punctures by themselves. Every bike we sell over $1,200 comes tubeless-ready; converting costs $40 per wheel in labor plus sealant. Top up sealant every 3 to 6 months, because it dries out.

Puncture-resistant tires and tire liners help commuters who ride on debris-heavy roads.
""", section="Maintenance")

art("tire-pressure", "What tire pressure should I use?", "2026-04-22", """
# What tire pressure should I use?

The range printed on the tire sidewall is a safe range, not a recommendation. Start here and adjust for rider weight and comfort.

| Tire | Starting pressure |
| --- | --- |
| Road 28 mm | 70 to 80 psi |
| Gravel 40 mm | 32 to 40 psi |
| Mountain 2.4 in, tubeless | 20 to 26 psi |
| Hybrid and city 45 mm | 45 to 55 psi |
| Kids 20 in | 30 to 40 psi |

Heavier riders add about 1 psi per 10 lb over 150 lb. Lower pressure gives more grip and comfort; too low risks rim damage.
""", section="Maintenance")

art("chain-wear", "Checking chain wear", "2026-08-25", """
# Checking chain wear

Chains stretch as they wear. A worn chain wears out the cassette and chainrings with it, which costs far more than a chain.

Check with a chain checker tool every 500 miles. Replace an 11- or 12-speed chain at 0.5% wear and a 10-speed or older chain at 0.75%. On a typical road bike that is every 1,500 to 3,000 miles.

Clean and lube the chain every 200 miles, or after every wet ride.
""", section="Maintenance")

art("torque-guide", "Torque specs for common bolts", "2026-03-30", """
# Torque specs for common bolts

Overtightening carbon parts is a leading cause of cracked handlebars and seat posts. Use a torque wrench and the value printed on the part. When there is none, these are typical:

| Bolt | Typical torque |
| --- | --- |
| Stem faceplate | 5 Nm |
| Stem steerer clamp | 5 Nm |
| Seat post clamp (carbon) | 5 Nm |
| Saddle rail clamp | 8 to 12 Nm |
| Rear derailleur mounting | 8 to 10 Nm |
| Disc rotor (6-bolt) | 6 Nm |
| Pedals | 35 Nm |

Use carbon assembly paste on carbon clamping surfaces. Product pages list the exact torque for every part we sell.
""", section="Maintenance")

art("winter-storage", "Storing your bike for winter", "2026-11-10", """
# Storing your bike for winter

Clean and dry the bike, lube the chain, and store it indoors away from heaters. Hang it or keep the tires inflated so they do not flat-spot.

For e-bikes, store the battery separately, indoors, at 40% to 60% charge and between 50 and 77 °F (10 and 25 °C). Top it up to that level every 2 months. A battery left empty all winter can fail to wake up, and that is not covered by warranty.
""", section="E-bikes")

art("ebike-battery-care", "Caring for your e-bike battery", "2026-09-12", """
# Caring for your e-bike battery

Lithium-ion batteries last longest when they are not kept full or empty for long. For daily riding, charge to 80% if your charger has that setting, and to 100% only before a long ride.

Charge at room temperature, never below freezing. Use only the charger that came with the bike. A cheap replacement charger can damage the cells and void the warranty.

Expect about 20% less range in cold weather. That is normal and comes back when it warms up.
""", section="E-bikes")

art("ebike-battery-shipping", "Shipping or flying with an e-bike battery", "2026-09-12", """
# Shipping or flying with an e-bike battery

E-bike batteries are dangerous goods for shipping. We ship them by ground only, inside the 48 contiguous states, and they cannot go by express or to Alaska, Hawaii or Canada. Bikes to those places ship without a battery, and you pick one up from a dealer.

Airlines do not allow e-bike batteries over 160 Wh, and nearly all e-bike batteries are bigger. If you are flying, rent a battery at your destination.
""", section="E-bikes")

art("ebike-classes", "E-bike classes and where you can ride", "2026-02-14", """
# E-bike classes and where you can ride

Most US states use three classes:

| Class | How the motor helps | Top assisted speed |
| --- | --- | --- |
| Class 1 | Only while pedaling | 20 mph |
| Class 2 | Pedaling or throttle | 20 mph |
| Class 3 | Only while pedaling | 28 mph |

Many bike paths allow Class 1 and 2 but not Class 3. Rules vary by state and city, so check your local trail rules. Every e-bike we sell has its class on a label on the frame.
""", section="E-bikes")

art("account-password", "Resetting your password or changing your email", "2026-01-09", """
# Resetting your password or changing your email

Choose **Forgot password** on the sign-in page. The reset link is valid for 30 minutes. If it does not arrive, check spam and make sure you used the email on the account.

To change your email, sign in and open **Account › Profile**. We send a confirmation link to the new address and a notice to the old one.
""", section="Account")

art("privacy-data", "Your data and how to delete it", "2026-10-30", """
# Your data and how to delete it

We keep order history for 7 years for tax and warranty reasons. Chats with our support assistant are kept for 90 days and then deleted.

You can download your data or ask us to delete your account from **Account › Privacy**. Deletion removes your profile, saved addresses, chat history and any preferences our assistant remembered about you within 30 days. Order records required by law are kept but no longer linked to your profile.
""", section="Account")

art("store-locations", "Store locations and hours", "2026-11-01", """
# Store locations and hours

| Store | Address | Hours |
| --- | --- | --- |
| Portland | 1220 SE Hawthorne Blvd | Mon to Sat 10 to 7, Sun 11 to 5 |
| Seattle | 415 E Pine St | Mon to Sat 10 to 7, Sun 11 to 5 |
| Boise | 88 N 8th St | Tue to Sat 10 to 6, closed Sun and Mon |

Service departments close 1 hour before the store. All stores are closed on Thanksgiving, Christmas Day and New Year's Day.
""", section="Stores")

art("spoke-club", "Spoke Club rewards", "2026-06-20", """
# Spoke Club rewards

Spoke Club is free. You earn 1 point for every $1 spent on products and service. Every 500 points becomes a $25 reward, sent by email and valid for 90 days.

Members also get free standard shipping with no minimum and early access to sales. Points are removed if you return the item they were earned on. Points expire after 18 months without a purchase.
""", section="Pricing")

art("rentals", "Bike rentals", "2026-05-15", """
# Bike rentals

All three stores rent bikes by the day. Prices include a helmet and lock.

| Bike | 1 day | 3 days |
| --- | --- | --- |
| City and hybrid | $45 | $110 |
| Gravel | $65 | $160 |
| Full-suspension mountain | $85 | $210 |
| E-bike | $95 | $240 |

You need a credit card for the deposit. If you buy the same model within 30 days, we credit one day of rental toward it.
""", section="Stores")

art("kids-tradeup", "Kids' bike trade-up program", "2026-03-18", """
# Kids' bike trade-up program

Kids outgrow bikes fast. Buy a kids' bike from us and, when your child needs the next size, trade it in for **50% of the price you paid** as credit toward the next size up. The bike must be in rideable condition. The program works for up to 4 years after purchase, and you can repeat it with every size.
""", section="Buying a bike")

art("recall-stem", "Safety recall: SC-ST-31 alloy stem", "2026-10-08", """
# Safety recall: SC-ST-31 alloy stem

We are recalling the **SC-ST-31** alloy stem made between January and April 2026 (date codes 2601 to 2604, printed under the stem). The faceplate bolts can crack and the handlebar can slip.

Stop riding a bike with an affected stem. Bring it to any store, or claim a free replacement stem by mail from **Support › Recalls**. We replace it free, whether you bought the bike from us or not. Stems with date code 2605 or later are not affected.
""", section="Safety")

art("theft-registration", "Registering your bike and what to do if it is stolen", "2026-02-02", """
# Registering your bike and what to do if it is stolen

We record your frame serial number at purchase and register it with a national bike registry for free. Your registration is listed under **Account › My bikes**.

If your bike is stolen, report it to the police, then mark it stolen in **My bikes**. That flags the serial number on the registry, so shops and police can match it if it turns up. Spoke Club members get 15% off a replacement bike with a police report.
""", section="Account")

STAFF = [
("staff-warranty-goodwill", "Warranty goodwill exceptions", "2026-09-28", """
# Warranty goodwill exceptions (staff only)

Store leads may approve a goodwill warranty replacement up to $250 for a part 1 to 6 months outside its warranty, once per customer, when the failure is a known issue listed on the parts bulletin. Log it with reason code GW-1. Anything over $250 goes to the regional service manager.
"""),
("staff-fraud-review", "Order fraud review thresholds", "2026-08-14", """
# Order fraud review thresholds (staff only)

Online orders over $3,000 shipping to an address different from the billing address are held for manual review. Bike-freight orders to a freight forwarder are always cancelled. Do not tell customers which rule held their order; say it is a routine verification.
"""),
("staff-return-abuse", "Handling repeated returns", "2026-07-22", """
# Handling repeated returns (staff only)

Customers with more than 5 returns in 12 months, or a return rate above 60%, are flagged in the POS. Flagged returns need a store lead's approval. Never refuse a return that is inside the published policy because of the flag alone.
"""),
("staff-escalation", "Escalation paths for support", "2026-06-05", """
# Escalation paths for support (staff only)

Safety issues (crashes, injuries, recalls) go to the safety desk the same day. Media or legal threats go to the communications lead. Chargebacks go to finance. Everything else goes to the store lead first, then the regional manager.
"""),
("staff-supplier-leadtimes", "Supplier lead times", "2026-11-12", """
# Supplier lead times (staff only)

House-brand frames: 3 to 5 weeks from the factory. Drivetrain parts from the main distributor: 2 to 4 business days. E-bike motors: 2 weeks for warranty swaps, which ship from the motor maker's US hub.
"""),
("staff-price-override", "Price-match overrides at the register", "2026-08-18", """
# Price-match overrides at the register (staff only)

Price matches over $200 below our price need a store lead's override in the POS. Check the competitor listing is for the same model year and is in stock. Write the competitor URL in the order note.
"""),
]
for i, t, u, b in STAFF:
    art(i, t, u, b, audience="staff", section="Staff")

OUT.mkdir(parents=True, exist_ok=True)
for id, (title, updated, aud, sec, body) in A.items():
    fm = f"---\nid: {id}\ntitle: {title}\nsection: {sec}\naudience: {aud}\nupdated: {updated}\n---\n\n"
    (OUT / f"{id}.md").write_text(fm + body)
print(len(A), "articles")
