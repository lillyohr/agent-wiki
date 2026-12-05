# agent-wiki — agent conventions

A wiki for agents working on a software project, from planning through code: what the work taught,
recorded so the next session starts ahead. One wiki per body of work — a service, a project, or an
area spanning several repos — scoped by what the user keeps coming back to.

**Read `ABOUT.md` first:** who the user is, what this wiki covers, and which repos it spans. No
`ABOUT.md` yet → ask the user those three things (repos may be "none yet, planning"), write it from
`_templates/about.md` with their OK, add a component page per repo, then carry on with the task.

This file is authoritative. `README.md` is orientation for humans; where they disagree, this file
wins. Agents edit this file and `ABOUT.md` only after the user agrees to the specific change.

## Invariants

1. **The source wins.** The code, once it exists; before that, the user's recorded decision or the
   cited document. Where a page disagrees with its source, rewrite the page. Never change the
   source to match the page.
2. **Only what's load-bearing.** File what an agent would otherwise have to re-derive. Interesting
   is not the bar.
3. **Every page has provenance:** a non-empty `repo`, `sources`, or `derivedFrom` (stubs excepted).
4. **Nothing is copied in.** Code is cited by commit, documents by URL. When a source changes or
   disappears, the claims resting on it are rewritten or deleted; git holds what they said.
5. **An LLM conversation is never a source.** Its claims get real provenance, `status: draft`, or a
   stub. The user's own decision is a source: quote their words in the page and cite
   `user:YYYY-MM-DD`.
6. **Pages are rewritten, not appended to.** `wiki/_log.md` is the only append-only file.
7. **The wiki is its own repo**, outside every codebase it describes. Commit locally.

## Written for agents, private to the user

Write everything in this repo — pages, plans, `ABOUT.md`, `README.md` — for a new agent with no
context reading it cold. Refer to the user as "the user", never "you". Pages are shaped so that
agent can find one, judge it from its filename, and stop after the direct answer.

`user-docs/` is the exception: documents written for a person by `/wiki:writeup`, its only writer.
Each records the pages it came from and is regenerated, never patched.

The wiki is private, not a team artifact. Record what a shared wiki would sanitize out: what's still
not understood, what gets forgotten every time, candid assessments of code, dead ends and what they ruled out.

## What not to write

If a reader could get it faster from the code, don't write it. Write what the code can't say: why
it is the way it is, what was tried before, where docs contradict code, gotchas that cost a day,
what broke last time and the real fix, and contracts between components that no single file states.

## Where things go

`wiki/` is evergreen and factored by concept, never by ticket or event
([evergreen notes](https://notes.andymatuschak.org/z5E5QawiXCMbtNtupvxeoEX)). What one ticket
teaches about a concept goes on that concept's page, where the next ticket's lessons will join it.

| What | Where |
| --- | --- |
| A claim about code, a document, or a user decision | a page in `wiki/notes/` or `wiki/components/` |
| A ruled-out hypothesis | a note: a falsification is durable |
| A page that should exist but whose content isn't known | a stub (§ Stubs) |
| A plan, a feature spec, in-flight status, dead ends in progress | a file in `plans/` (§ Plans) |
| A rule every future change must follow | a page linked from the `standards` hub (§ Standards) |
| Why the user asked; files read that taught nothing | `wiki/_log.md` (`Wanted:`, `Read:`) |
| How you got there, step by step | nowhere |

```
ABOUT.md       who the user is, what this wiki covers, its repos
wiki/          _index.md (start here), _log.md, _tags.md, components/, notes/, hubs/
plans/         plans, specs and work state; not evergreen
user-docs/     documents for a person, by /wiki:writeup; never cited from wiki/
scripts/       lint.py (runs as the pre-commit hook), drift.py (pages whose cited code changed)
_templates/    one per page type, plus rule.md, plan.md, about.md, writeup.md
```

Folders under `wiki/` split pages by type (§ Pages), never by topic. Topics live in tags and hubs.

**How the user refers to it.** "The wiki" means `wiki/`. "The testing doc" or "the Haskell notes"
means that topic's hub; new knowledge on the topic becomes a page linked from the hub. "Check the
wiki for X" is a lookup (`/wiki:ask`); "check this against the wiki" is a review of a change
(`/wiki:check`).

**Finding things:** `_index.md`, then hubs, then `grep -rl "tags:.*<tag>" wiki/`,
`grep -ril "<term>" wiki/`. Backlinks: `grep -rl "](.*/<slug>.md)" wiki/`.

## Pages

**Types:**

| type | Folder | Use for |
| --- | --- | --- |
| `note` | `notes/` | any claim: a mechanism, gotcha, decision, ruled-out hypothesis, lookup table |
| `procedure` | `notes/` | how to do something: deploy, reproduce, roll back. Needs a `**Verify:**` line |
| `component` | `components/` | a service, module, external dependency, or team; one per repo the wiki spans |
| `hub` | `hubs/` | curated links into a topic, one line each on why it matters |

**Frontmatter:**

```yaml
title:        # the claim as a sentence; components are named instead
description:  # the question this page answers
type:
tags:         # registered in _tags.md
updatedOn:    # every edit
status:       # draft | stub — omit when settled
volatility:   # timeless | slow | fast — all types except hub and stubs
verifiedOn:   # last date the claim was checked against its source; omit if timeless
repo:         # path or org/repo — required when the page cites code
sourceCommit: # short sha — required when bare file:line refs appear
sources:      # [document URL, user:YYYY-MM-DD]
derivedFrom:  # [../notes/<slug>.md] — for pages synthesized from other pages
```

Dates are facts, never guesses. `verifiedOn` moves only when you re-checked: against the code, the
document, or the user. On a `procedure`, it's the last date the procedure was run.

**Writing:**
- **Atomic.** One idea per page; if it needs two titles, split it. If two pages only make sense read
  together, merge them. Past ~200 lines, check for two ideas (hubs and lookup tables excepted).
- **Title states the claim** ("Settle is not idempotent under retry"), not the topic
  ("Settlement").
- **Filename** is the title in kebab-case, prefixed with the subsystem when that scopes it:
  `refund-settle-is-not-idempotent-under-retry.md`.
- **Direct answer first:** 1–3 sentences a reader can stop after.
- **Self-contained:** readable cold from grep. Link concepts inline rather than re-explaining them.
- **Last section is `## Related`:** `[slug](../notes/slug.md) — why to follow it`.

**Linking:**
- Between pages: relative links, `[text](../notes/slug.md)`. No `[[wikilinks]]`.
- Every link resolves. A page worth linking is worth creating, as a stub if need be.
- Pages in `wiki/` never link into `plans/` or `user-docs/`.
- Code: commit-pinned URLs, `https://github.com/<org>/<repo>/blob/<commit>/<path>#L<line>`. Bare
  `path/File.ext:line` only with `repo` and `sourceCommit` set, and always the full repo path.

**Hubs** appear when a topic has two or more pages, or the user names a topic doc. The `standards`
hub is the exception: it ships with the template. Every page is linked from a hub, or from
`_index.md` until its topic has a hub.

**Decisions before code.** A page sourced `user:YYYY-MM-DD` with no `repo` records a decision. When
code implementing it lands, check the page against that code and add `repo` and `sourceCommit`;
where the code deliberately differs, rewrite the page.

## Stubs

A stub (`status: stub`) is a page that should exist but whose content isn't known. Its title is the
concept or the open question; its body says what should be added and what would settle it. It
needs no provenance, `volatility` or `verifiedOn`, and is never evidence for a claim. Filling a stub
is ordinary filing: retitle it to the claim, replace the body, drop `status`. A question that needs
a plan to answer gets a plan file, which links to the stub.

## Plans

`plans/YYYY-MM-DD-<ticket-or-slug>.md`, dated by when the work started, from `_templates/plan.md`.
`status` is `open`, `shipped` or `abandoned`. A plan holds the steps, an optional feature spec
(`## Done when`: acceptance criteria as checks), a work log, and links to the pages the work produced.

Plans go stale fast. A plan says what someone meant to do on the day it was written, not what is
true: re-check any claim in one against its source before acting on it. Shipped plans are kept as
records; their durable findings must already live in `wiki/`.

## Standards

`wiki/hubs/standards.md` lists the rules a change must follow: style, testing conventions,
checklists, gotchas that amount to rules. One line per entry, saying what it checks and where it
applies. Linked pages state a rule ("X must Y") and its reason. `/wiki:check` enforces exactly this
list; correctness review belongs to `/code-review`.

Where rules come from:
Each rule is a note from `_templates/rule.md`: the rule, what it applies to, why, and a conforming
example.

- **The user's corrections during work** ("we always X", "never Y here") → a rule note citing
  `user:YYYY-MM-DD`, linked from `standards`.
- **Guides already in a code repo** (CONTRIBUTING, a style doc) → linked by URL, not restated.
- **An example the user calls "done right"** (a file, a PR) → proposed rules, each approved by the
  user before filing.
- **Never** rules inferred from the code alone, and never what a formatter or linter already
  enforces.

## Verification

Verify a claim when you're about to rely on it, not on a schedule.

- Code claims: `scripts/drift.py <slug>…` before acting. `fresh`/`moved` → rely on it.
  `touched`/`symbol-gone` → check the code, then re-pin and bump `verifiedOn`, or rewrite the page.
  Before starting work in an area, run `scripts/drift.py` with no arguments for the full sweep.
- Claims citing no lines, and decisions with no code yet, are invisible to drift: check them
  against the code, document, or user directly.
- `status: draft` pages and lint's staleness warnings mean "check before relying".

## Filing

The canonical procedure. `/wiki:work`, `/wiki:ingest`, `/wiki:ask` and `/wiki:audit` run it.

1. **Name the claims.** One line each, atomic, present tense.
2. **Find the neighbours.** `_index.md`, hubs, grep. Read every page on the same concept,
   component, or code path; mark each claim as extending, contradicting, or untouched.
3. **Contradiction pass.** Name every page each claim makes false, and any doc touching the claim
   that disagrees with the code. Nothing contradicted → say so in one line.
4. **Rewrite, then add.** Contradicted page → rewrite its title, direct answer and body (this is a
   "redraw"; log it as `Redrawn:`). Same claim → fold it in. New idea → new page from `_templates/`.
5. **Cross-component pass.** A claim about what one component relies on from another links the page
   for the other side, creating it as a stub if needed: *if that changes, this breaks*.
6. **Update the neighbourhood.** Reciprocal `## Related` links; re-read neighbours' titles and
   descriptions; link new pages from a hub or `_index.md`; bump `updatedOn`.
7. **Log it.** One `_log.md` entry. Open plan → a `## Work log` line and the pages under
   `## Produced`.
8. **Lint** to 0 errors, then commit. The pre-commit hook blocks a commit that fails lint.
9. **Report** every file changed, one bullet each, redrawn pages first.

**Log entry format** — newest at the bottom; keep the `## [` prefix for grep:

```markdown
## [2026-09-26] work | PROJ-1621 double-credit on retry
Wanted: ship the fix; third report of the same symptom
Ticket: PROJ-1621
New: settle-is-not-idempotent-under-retry.md
Redrawn: refund-flow.md — the guard is per-request, not per-account
```

**Tags:** propose a new tag to the user rather than registering one silently.

## Style

Bullets over prose. Every sentence states a claim. No hedging. State what is true now, not how you
found it. If a claim is unverified, say *unverified* and what would settle it.

> Bad: "It's also worth noting that the `updateUser` function could potentially run into issues if
> the `id` parameter happens to be undefined."
>
> Good: `auth.ts:42` — `updateUser` doesn't guard against `id` being undefined; crashes on the
> anonymous-user path.
