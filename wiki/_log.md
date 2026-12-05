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

Add entries at the bottom, newest last, one per operation. Keep the `## [` prefix exactly, so
`grep "^## \[[0-9]" _log.md | tail -5` lists the latest entries.

Format:

```markdown
## [YYYY-MM-DD] <op> | <subject>
Wanted: <one line — why the user was asking>
Ticket: <id, when there is one>
Read: <url> — taught nothing new; covered by <slug>.md
New: <slug>.md, <slug>.md
Extended: <slug>.md
Rewritten: <slug>.md — what changed and why
Deleted: <slug>.md — why
```

Operations: `onboard`, `work`, `ingest`, `ask`, `audit`, `writeup`. Leave out any line that doesn't
apply. `Wanted:` records why the user asked, which no page can tell you.

---
