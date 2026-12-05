---
title: ledger-api
description: The service that owns account balances; what other services can rely on from it
type: component
tags: [payments, ledger]
updatedOn: 2026-12-02
volatility: slow
verifiedOn: 2026-12-02
repo: acme/ledger-api
sourceCommit: a81d04b
---

# ledger-api

**What it is:** the HTTP service that owns account balances. Every debit and credit in the payments
system goes through it.

## Guarantees

- A debit either applies fully or not at all — `ledger/Debit.hs:40` wraps it in one transaction.
- Balances never go negative — `ledger/Debit.hs:52` rejects the debit instead.

## Assumptions

- assumes callers deduplicate their own retries; `debit` has no idempotency key — breaks for
  [settle](../notes/settle-is-not-idempotent-under-retry.md), which retries blindly.

## Related

- [settle-is-not-idempotent-under-retry](../notes/settle-is-not-idempotent-under-retry.md) — the
  caller that breaks the assumption above
