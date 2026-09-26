---
title: <the name — a service, module, external dependency, or team>
description: <what it is and why it's tracked here>
type: component
tags: [<registered tags only>]
updatedOn: YYYY-MM-DD
volatility: fast
verifiedOn: YYYY-MM-DD
repo: <path or org/repo>
# sourceCommit: <short sha>     # if this page cites bare file:line
---

# <Name>

**What it is:** one or two sentences. Enough that someone landing cold knows whether this is the
thing they meant.

## Guarantees

<What other components can rely on from this one. Each is half of a contract — the other half
lives in whatever page states the matching assumption.>

- <guarantee> — <where it's enforced: file:line>

## Assumptions

<What this component relies on from others. Link the page describing the other side; if none
exists, that's a wanted note worth writing.>

- assumes [other-component](./other-component.md) <does X> — breaks if that changes.

## Related

- [page](../notes/page.md) — a claim about how this works
