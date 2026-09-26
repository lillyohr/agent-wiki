---
name: audit
description: Health-check the wiki for contradictions, stale claims, missing pages, and unmade cross-component connections. Read-only.
disable-model-invocation: true
allowed-tools: Read, Bash, Grep, Glob, Agent
---

# audit

Scope: $ARGUMENTS (a tag, a hub, or empty for the whole wiki)

Read the wiki for meaning and report what's wrong with it. `scripts/lint.py` checks what a machine
can check — frontmatter, links, tags, budgets. This checks what it can't: whether the pages still
agree with each other and with the world.

**Read-only. Findings go to the chat; files stay untouched.** Fixing is `/ingest`'s or `/prune`'s
job, and the user decides which findings are worth acting on.

## Steps

1. **Run `scripts/drift.py` and `scripts/lint.py` first.** Drift is the headline here: which
   pages the code has outrun since they were verified. Report it before anything else, grouped
   by repo, and treat an unreadable repo (exit 2) as the top finding — verification isn't
   running at all for it.

   Then `scripts/lint.py`. Report its errors and warnings as a block,
   unedited, at the top. Everything below is what lint can't see. Note especially which pages it
   flagged as past their `volatility` budget and which concepts it flagged as having no
   cross-component link — those feed steps 3 and 5.

2. **Scope the read.** A tag or hub in `$ARGUMENTS` → read every page carrying that tag or linked
   from that hub, plus their direct neighbours. Empty → read `_index.md`, every hub, and every page
   touched in the last 20 `_log.md` entries. Say what you covered and what you didn't; a partial
   review honestly scoped beats a whole-wiki review done shallowly.

3. **Contradictions.** Pages making claims that can't both be true. This is the highest-value
   finding here — report each as: `page-a.md says X / page-b.md says Y / what would settle it`.
   Include soft contradictions: two pages describing the same thing with incompatible emphasis, or
   an entity page whose facts disagree with a note that cites it.

4. **Stale claims.** Beyond lint's date arithmetic: a claim whose source has been superseded by a
   later one in `sources/`, a `fast` claim about something that plainly moves faster than its
   budget, a `question` note whose investigation clearly closed but was never resolved. For code
   notes, run `scripts/drift.py` and fold in what it reports.

5. **Missing pages.** Two kinds:
   - **Wanted notes** — lint lists them. Which ones are now worth writing?
   - **Unnamed concepts** — a term used across several pages that has no page of its own. These are
     invisible to lint and are usually the most useful thing this skill finds.

6. **Cross-domain sweep.** The one a broad wiki most needs. For concept notes whose links stay
   inside their own domain tags, look for structurally analogous concepts elsewhere in `notes/`.
   Propose each pairing with **what transfers** — stated so it could be wrong. Reject your own
   suggestion if you can't say what one domain predicts about the other; "both involve feedback
   loops" is noise, not a connection.

7. **Gaps worth filling.** Questions the wiki raises but doesn't answer, and sources worth clipping
   to answer them. Be concrete: name the search or the document, not "more research on X".

8. **Report** in the format below. Omit any section with no findings — a short honest report is the
   point.

## Output format

```
# Review: <scope>

## Structural lint
<verbatim output>

## Contradictions
- `a.md` says X / `b.md` says Y — <what would settle it>

## Stale
- `page.md` — <claim> — <why it's suspect> — <what to check>

## Missing pages
- <concept> — used in `a.md`, `b.md`, `c.md`; no page of its own

## Cross-domain candidates
- `a.md` ↔ `b.md` — <what transfers, falsifiably>

## Gaps
- <question> — <the source or search that would close it>

## What I'd do first
<one to three items, in order>
```

## Rules

- Every finding names the pages involved and what would resolve it. A finding with no resolution
  path is an observation, not a finding.
- Don't re-report what lint already said; point at its block.
- Don't propose a cross-component link you can't falsify.
- Fan out with subagents (`model: "haiku"`, read-only) when the scope is large: one per hub, each
  returning contradictions and unnamed concepts for its slice. Verify every finding yourself before
  reporting it.
