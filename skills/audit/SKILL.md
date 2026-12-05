---
name: audit
description: Health-check the wiki — drift, contradictions, stale claims, bloated pages, missing pages — then fix the findings the user approves.
disable-model-invocation: true
allowed-tools: Read, Write, Edit, Bash, Grep, Glob, Agent, AskUserQuestion
---

# audit

Scope: $ARGUMENTS (a tag, a hub, or empty for the whole wiki)

Read the wiki for meaning, report what's wrong with it, then fix what the user approves.
`scripts/lint.py` checks what a machine can check — frontmatter, links, tags, budgets. This checks
what it can't: whether pages still agree with each other and with the world, and whether they've
kept their shape.

**Report first, then fix only what the user picks.** Wikis are abandoned because maintenance cost
grows faster than value; this is where that cost gets paid down, but the user decides which
findings are worth it.

`AGENTS.md` is the source of truth for page shape. **Read it in full before fixing anything.**

## Find

1. **Run `scripts/drift.py`, then `scripts/lint.py`.** Drift is the headline: which pages the code
   has outrun since they were verified. Report it first, grouped by repo. An unreadable repo
   (exit 2) is the top finding — verification isn't running at all for it. Then lint's errors and
   warnings, verbatim.

2. **Scope the read.** A tag or hub → every page carrying it or linked from it, plus direct
   neighbours. Empty → `_index.md`, every hub, and every page touched in the last 20 `_log.md`
   entries. Say what you covered and what you didn't.

3. **Contradictions.** Pages making claims that can't both be true:
   `a.md says X / b.md says Y / what would settle it`. Include soft ones — incompatible emphasis,
   or a component page whose facts disagree with a note that cites it.

4. **Stale claims.** Beyond lint's date arithmetic: a claim citing a document that has since
   changed, a `fast` claim about something that plainly moves faster than its budget, an open task
   file whose work clearly finished but was never marked `shipped` — or whose findings never made
   it into `wiki/`.

5. **Bloat.** Pages that have drifted out of shape. Keep a specific detail — an edge case, an exact
   name, a `file:line`, an error string — when it supports a claim that will plausibly come up
   again. Flag on sight:
   - **Narrative and diagnosis** ("first checked X, ruled out Y"). That belongs in `_log.md`.
     *Exception:* a ruled-out hypothesis is a durable claim — keep the falsification, cut the story.
   - **Two ideas in one page.** Split, don't demote one to a paragraph.
   - **Pasted code or output** standing in for a citation.
   - **A ticket woven into the prose.** Rewrite as a present-tense fact.
   - Hedging, throat-clearing, and pages past ~200 lines.

6. **Missing pages.** Stubs from lint worth filling now, and **unnamed concepts** — a term
   used across several pages with no page of its own. The latter are invisible to lint and usually
   the most useful thing found.

7. **Cross-domain sweep.** For concept notes whose links stay inside their own domain tags, look
   for structurally analogous concepts elsewhere. Propose each with **what transfers**, stated so it
   could be wrong. "Both involve feedback loops" is noise.

8. **Report** in the format below, omitting empty sections, then ask which findings to fix.

```
# Audit: <scope>

## Drift and lint
<verbatim output>

## Contradictions
- `a.md` says X / `b.md` says Y — <what would settle it>

## Stale
- `page.md` — <claim> — <why it's suspect> — <what to check>

## Bloat
- `page.md` — trim | split — <what kind>

## Missing pages
- <concept> — used in `a.md`, `b.md`, `c.md`; no page of its own

## Cross-domain candidates
- `a.md` ↔ `b.md` — <what transfers, falsifiably>

## What I'd do first
<one to three items, in order>
```

## Fix

9. **Fix the approved findings.**
   - Contradictions and stale claims → re-check the code or the document, then redraw per
     `AGENTS.md` Filing. Bump `verifiedOn` only where you re-checked.
   - Trim → cut the bloat, keep the claims, replace pasted code with citations.
   - Split → pull the second claim into a new page from `_templates/`, link both ways, link from a
     hub.
   - Re-read `## Related` on everything touched. Bump `updatedOn`. **Pruning alone never bumps
     `verifiedOn`.**

10. **Lint** to 0 errors, **log** one `audit` entry (`Redrawn:` / `New:` / `Deleted:`), **commit**,
    and **report** every file changed, redrawn pages first.

## Rules

- Every finding names the pages involved and what would resolve it.
- Don't re-report what lint already said; point at its block.
- Fan out with subagents (`model: "haiku"`, read-only) when the scope is large: one per hub, each
  returning contradictions, bloat and unnamed concepts for its slice. Verify every finding yourself
  before reporting it.
