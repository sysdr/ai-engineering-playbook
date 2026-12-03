---
name: warranty-claim
description: Opens a warranty claim for a part or frame that failed in normal use. Use when the customer reports a crack, a dead e-bike battery, a broken part, or asks whether something is under warranty.
metadata:
  owner: service
---

# Warranty claim

1. Call `order_status` to find when the item was bought.
2. Check the term in [warranty terms](references/terms.md). If it has run out, offer a paid repair instead.
3. Ask for one photo of the damage and the serial number (frames and batteries only).
4. Call `handoff_to_human` with the order id, the part and "warranty" as the reason. Service staff decide; you never promise a replacement.
