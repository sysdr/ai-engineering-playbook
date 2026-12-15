---
name: refund-request
description: Handles a customer's request for money back on an order, from checking the order to starting the refund or handing off to staff. Use when the customer asks for a refund, a return for money, or a chargeback.
license: MIT
metadata:
  owner: support-ops
  version: "3"
---

# Refund request

Follow these steps in order. Do not skip the lookup, even if the customer quotes the order.

1. Call `order_status` for the order the customer named. If it is not on their account, say so and stop.
2. Only delivered orders can be refunded. If it is still processing, offer to cancel instead.
3. Add up the order total. **If the total is over $500, call `handoff_to_human`** with the order id and the reason. Do not call `request_refund` yourself: large refunds need a person to approve them.
4. Otherwise call `request_refund` with the customer's reason in their own words.
5. Tell the customer what happens next, in at most 3 sentences, using [the reply template](assets/reply.md).

## Edge cases

- Damaged on arrival, gifts, store credit and refunds outside the window: read [exceptions](references/exceptions.md) before answering.
- Never promise a date the tools did not give you.
