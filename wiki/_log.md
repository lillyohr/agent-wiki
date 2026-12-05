---
title: Log — append-only record of every operation
description: >-
  What happened and when: every operation, with why it was wanted and which pages it touched.
  Pages say what is true now; this says what happened.
type: meta
tags: [meta, log]
updatedOn: 2026-09-26
---

# Log

Append-only, newest entry at the bottom. One entry per operation. Keep the `## [` prefix exact so
`grep "^## \[[0-9]" _log.md | tail -5` lists the latest entries.

Format:

```markdown
## [YYYY-MM-DD] <op> | <subject>
Wanted: <one line — why the user was asking>
Ticket: <id, when there is one>
Read: <url> — taught nothing new; covered by <slug>.md
New: <slug>.md, <slug>.md
Extended: <slug>.md
Redrawn: <slug>.md — what changed and why
Deleted: <slug>.md — why
```

Ops: `onboard`, `work`, `ingest`, `ask`, `audit`, `writeup`. Omit any line
that doesn't apply. `Wanted:` is the intent record — the one thing a page can never tell you.

---
