---
name: ask
description: Answer a question from the user's wiki with citations, and file the answer back when it's durable. Use when the user says "check the wiki", "what does the wiki say about X", "is X in the wiki", or "look it up in the wiki". Not for reviewing a code change against the wiki (that's /check).
allowed-tools: Read, Write, Edit, Bash, Grep, Glob, WebFetch, AskUserQuestion
---

# ask

The question: $ARGUMENTS

Answer from the wiki, cite what you used, and — when the answer is worth keeping — file it back so
the next question starts further along. An answer that only ever exists in chat history is work
thrown away.

Read `AGENTS.md` before filing anything; its "Filing" section is canonical and is not restated here.

## Locate the wiki

The current directory has `AGENTS.md` and `wiki/_index.md` → that's the wiki. Otherwise you're in a
code repo: take its top level (`git rev-parse --show-toplevel`) and origin
(`git remote get-url origin`) and find the component page that claims it:
`grep -l "^repo:" ~/Documents/*/wiki/components/*.md`, matching `repo:` against the path (with `~`
expanded) or `org/repo`. One match → use it. Several → ask which. None → ask which wiki; don't
guess. Use absolute paths into that wiki from here on, and run its scripts from its root.

## Steps

1. **Orient.** Read `wiki/_index.md` and `_tags.md`. Then find the pages that bear on the
   question: by tag (`grep -rl "tags:.*<tag>" wiki/`), by keyword
   (`grep -ril "<term>" wiki/`), and by following hub links. Read them in full.
   Done when you can name the pages you're relying on and the specific claims you'll use.

2. **Check what you're standing on.** For each claim you're about to assert:
   - `status: draft` → say so in the answer; it is not settled.
   - `status: stub` → the wiki knows the question, not the answer. Say so; never cite it as support.
   - `verifiedOn` past its `volatility` budget (lint warns) → say the claim is unverified and how
     old it is. Do not quietly present a stale claim as current.
   - A code note with `repo` → `scripts/drift.py <slug>` before relying on it.

3. **Answer.** Lead with the answer, then the support. Cite every claim by page path
   (`wiki/notes/<slug>.md`), not by restating its content as if it were yours.
   - The wiki answers it → say so, cite, done.
   - The wiki partly answers it → answer that part, then name the gap precisely.
   - The wiki doesn't answer it → say that first. Then offer: a web search, a document to
     `/ingest`, or a stub recording the open question (a task file if answering it needs a plan). Do not fill the gap with unsourced generation and let it read like
     wiki content.

4. **Decide whether it's durable.** File it back if the answer is something you'd otherwise
   re-derive: a synthesis across pages, a comparison, a connection nobody had drawn, a conclusion
   the user reacted to. Do not file: a lookup with one page behind it, a restatement, or anything
   the user has already moved past.
   Uncertain → ask. This is a *what to record* question, which is the one kind you may ask about.

5. **File it.** Run the filing procedure from `AGENTS.md`. A synthesized answer carries
   `derivedFrom: [<the pages it came from>]` rather than `sources:` — its provenance is the wiki
   itself. If the answer pulled in anything external, that gets clipped first (`/ingest`) and cited
   properly; don't smuggle a web result in as a wiki claim.

6. **Log it** when you filed something, or when the question exposed a real gap:
   ```
   ## [YYYY-MM-DD] ask | <the question, short>
   Wanted: <why it was being asked>
   New: <pages>
   ```
   A question the wiki already answered cleanly needs no entry.

7. **Lint** if you wrote anything: `scripts/lint.py` to 0 errors. Then report per `AGENTS.md`.

## Rules

- **Answer first, provenance second.** Don't make the user read the search before the answer.
- **Never present generation as wiki content.** If a claim came from you rather than from a page,
  mark it. Invariant 8 exists for this reason.
- **Citations are paths, not vibes.** `wiki/notes/<slug>.md`, so the user can open it.
- A filed answer is a page like any other: atomic, titled with its claim, linked both ways, and
  linked from a hub.
