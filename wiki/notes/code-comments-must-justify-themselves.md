---
title: Every code comment must justify itself; most become something else
description: What to do with each comment in a diff, so explanations reach the reviewer and constraints become checks instead of going out of date in the code
type: note
tags: [standards]
updatedOn: 2026-12-04
volatility: slow
verifiedOn: 2026-12-04
sources: [user:2026-12-04]
---

# Every code comment must justify itself; most become something else

**Rule:** a comment added or changed in a diff stays in the code only if it fits none of the kinds
below and has a concrete reason to stay.

**Applies to:** comments added or changed in a diff, in every language.

**What to do with each kind:**

| The comment | Do this |
| --- | --- |
| Explains why: a reason, a past attempt, what breaks if this changes | Move it to the open plan's `## PR review notes` with the code's `file:line`, and delete it from the code. It goes into the PR description or a review comment when the PR opens. |
| States a constraint: "don't remove", "must run before X", "keep this order" | Turn it into a check (a test or lint rule in the repo, or a standards rule with a Check line), then delete the comment. |
| Papers over unclear code or a workaround | Fix the code at its root. Don't add a guard for the symptom. |
| Restates what the code says | Delete it. |
| None of these, with a concrete reason to stay (a license header, a tool directive) | Keep it. |

**Why:** comments go out of date without anyone noticing. Explanations belong with the PR, and
constraints belong in checks, where they stay true.

**Check:** none: needs judgment. A script can flag new comment lines in a diff, but deciding which
kind each one is takes reading.

**Done right:** a diff that adds no comments; its explanations are in the plan's
`## PR review notes`, and its constraints are tests.

## Related

- [standards](../hubs/standards.md) — every rule
