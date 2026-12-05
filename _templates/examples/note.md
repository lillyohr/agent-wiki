---
title: Settle is not idempotent under retry
description: Why a retried settlement can debit an account twice, and what guards against it
type: note
tags: [payments, settlement]
updatedOn: 2026-12-02
volatility: fast
verifiedOn: 2026-12-02
repo: acme/payments
sourceCommit: 3f9c2e1
---

# Settle is not idempotent under retry

**Direct answer:** `payments/Settle.hs:88` debits before it records the settlement, so a retry after
a timeout between those two steps debits again. Nothing upstream deduplicates retries.

- `payments/Settle.hs:88` — `settle` calls `debit` first, then `recordSettlement` at line 104; a
  crash or timeout between them leaves a debit with no record.
- `payments/Retry.hs:31` — the retry wrapper re-runs the whole `settle` call; it has no idempotency
  key.
- Ruled out: the queue does not redeliver after an ack (`queue/Consumer.hs:57` acks only on
  success), so the double debit comes from the retry wrapper, not the queue.
- The design doc says settlement is "exactly once"; the code gives at-least-once.

## Related

- [ledger-api](../components/ledger-api.md) — owns `debit`; doesn't deduplicate either
