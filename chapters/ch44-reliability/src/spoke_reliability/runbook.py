"""The incident runbook, kept next to the code it describes, and checked by a test."""

RUNBOOK = """# Runbook: Spoke answers are failing or slow

## Alarms that page
- Answered rate below 99% for 5 minutes (any tenant)
- p95 time to answer above 8 s for 10 minutes
- Circuit breaker open on the primary provider for more than 2 minutes
- Backup provider serving more than 20% of traffic for 15 minutes

## First five minutes
1. Check the provider status page and the breaker dashboard. Is it them or us?
2. If the breaker is open and the backup is healthy, customers are fine: do not
   change anything in a hurry. Post in #spoke-incidents and keep watching.
3. If both providers fail, confirm the degraded reply is being served and
   handoff tickets are being created. Tell the support team to expect volume.
4. If errors are 400 or 401, it is us: a bad deploy, an expired key or a
   changed request format. Roll back the last deploy: move the label back (Ch. 41).

## Do not
- Do not raise retry counts during an outage: it multiplies load on a provider
  that is already failing.
- Do not switch the backup to primary by hand while the breaker is working.

## After
Write the postmortem within two working days (Chapter 51 has the template),
and add the failure to the fault-injection suite so the next one is tested.
"""
