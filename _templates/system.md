---
title: <the name — a repo, service, module, or external provider or dependency>
description: <what it is and why it's tracked here>
type: system
tags: [<registered tags only>]
updatedOn: YYYY-MM-DD
volatility: fast
verifiedOn: YYYY-MM-DD
repo: <path or org/repo>       # your own code; an external provider uses sources instead
# sourceCommit: <short sha>     # if this page cites bare file:line
# sources: [<provider docs URL>]   # an external provider: its API docs or contract
---

# <Name>

**What it is:** one or two sentences. Enough that someone landing cold knows whether this is the
thing they meant.

## Guarantees

<What other systems can rely on from this one. Each is half of a contract — the other half
lives in whatever page states the matching assumption.>

- <guarantee> — <where it's enforced: file:line>

## Assumptions

<What this system relies on from others. Link the page describing the other side; if none
exists, create it as a stub.>

- assumes [other-system](./other-system.md) <does X> — breaks if that changes.

## Related

- [page](../notes/page.md) — a claim about how this works
