# fieldnotes — agent conventions

A field notebook for a codebase: what you learn working inside a system, recorded so the next
session starts ahead. Written for agents to read.

**One wiki per body of work, not per repo.** A single service or project; or, in a monorepo or a
microservice fleet, one area of work that may span several repos. Scope by durable ownership —
what you keep coming back to — not by current assignment. Within that scope, the *work* defines
what belongs: domain mechanisms, dev environment, testing, language conventions, all of it,
whenever it's load-bearing.

This file is the schema. It is the only file in this repo a human writes; you and the user
co-evolve it. Everything else is agent-authored.

**This file is authoritative.** `README.md` is orientation for a human arriving cold. It is not
normative — where it disagrees with this file, this file is right.

## What not to write

The characteristic death of a code wiki is auto-generated architecture documentation nobody reads:
a stale, lower-fidelity restatement of code that was already readable. Resist it.

**If a reader could get it faster by reading the code, don't write it.**

This wiki earns its place on what the code cannot tell you:

- why something is the way it is, and what was tried before
- where the code contradicts its own documentation
- gotchas that cost someone a day
- what broke last time, and what the fix actually was
- the contracts between components that no single file states

Start empty. Don't pre-build a hub structure before there are notes to put in it.

## Write it for one reader

This wiki has exactly one reader: the person whose it is. Nothing here is a team artifact and
nothing is shared — `/writeup` exists for when something has to reach other people.

That is a feature, and it should be used. Record the things a shared wiki can't hold: what you
still don't understand, the thing you forget every single time, a blunt assessment of code you
have to work with, a dead end you'd be embarrassed to explain. This is some of the highest-value
content in a personal work wiki, and it is exactly what gets sanitized out the moment anyone else
might read it.

## Invariants

These are load-bearing. Everything after them is detail.

1. **The only file the human writes is this one.** Their interface to the repo is conversation and
   `AGENTS.md`. Never ask them to edit a page.
2. **Nothing enters the wiki unless it's load-bearing for the work.** Interesting is not the bar;
   *you would otherwise re-derive it* is the bar.
3. **The code is the source of truth.** Where the wiki and the code disagree, the code wins and the
   page gets rewritten. Never the reverse.
4. **Never hand-edit a page to patch a wrong claim.** Fix it at its source: re-read the code, re-read
   the document, or fix this file — then re-file. Editing the output instead of the input is how a
   wiki and its provenance silently diverge.
5. **Every page has provenance** — a non-empty `repo`, `sources`, or `derivedFrom`. Enforced by
   `scripts/lint.py`.
6. **A document read is a document recorded.** Every document you read gets a `source` page, even
   when it taught you nothing (§ Sources). That is how you avoid reading it again in four months.
7. **An LLM conversation is never a source.** It can generate claims and questions; it cannot ground
   them. A claim out of one gets real provenance, or is filed `status: draft` or as a `question`
   note.
8. **`user-docs/` is derived and regenerable.** Only `/writeup` writes there. Nothing in
   `agent-wiki/` may cite it. Enforced by lint.
9. **Pages are rewritten as understanding changes, not appended to.** `_log.md` is the only
   append-only file here.
10. **This wiki is its own repo, outside the codebase it describes.** Your notes don't belong in
    someone else's project history.

## Layout

```
agent-wiki/
├── _index.md              # entry point: hubs, open questions, how to search
├── _log.md                # append-only, one entry per operation
├── _tags.md               # the controlled tag vocabulary
├── sources/               # type: source — one page per document read
├── components/            # type: component — services, modules, dependencies, teams
├── notes/                 # concept | mechanism | insight | reference | question | procedure
└── hubs/                  # type: hub — topic entry points
user-docs/                 # agent-authored, human-read, regenerable. Only /writeup writes here.
scripts/lint.py            # structural lint, offline; 0 errors before committing
scripts/drift.py           # which pages cite code that has changed
skills/                    # one directory per skill; `ls skills/` is the list
_templates/                # note, source, component, hub
```

**There is no raw layer.** Code is already immutable, addressable and diffable by commit;
documents live in the systems that own them. Nothing is copied locally. See § Sources for what
that costs and how it's paid.

**Type folders are not topic folders.** Nothing is filed by subject. A page's subjects live in its
tags and in the hubs that link it, so one page can belong to many topics.

**Filenames are claims or names in kebab-case** — `settle-is-not-idempotent-under-retry.md`,
`payments-api.md`. You should be able to decide whether to open a file from its name alone.

**Finding things:** `agent-wiki/_index.md` first, then `_tags.md`, then
`grep -rl "tags:.*<tag>" agent-wiki/`. Backlinks: `grep -rl "](.*/<slug>.md)" agent-wiki/`.
Backlinks are never stored in frontmatter — a hand-maintained list goes stale.

## Types

| type | Folder | What it is |
| --- | --- | --- |
| `source` | `sources/` | one page per document read: excerpts, claims, what it yielded |
| `component` | `components/` | a service, module, external dependency, or team |
| `concept` | `notes/` | an idea true regardless of where it shows up |
| `mechanism` | `notes/` | how a specific system works |
| `insight` | `notes/` | a non-obvious claim, gotcha, or falsification |
| `procedure` | `notes/` | how to do X: deploy, test against staging, reproduce, roll back |
| `reference` | `notes/` | a lookup table or file map |
| `question` | `notes/` | one per ticket or investigation; carries its own `## Work log` |
| `hub` | `hubs/` | curated entry point into a topic, one line per link on why it matters |

A ruled-out hypothesis is an `insight`, not discarded narrative. "The retry path was not the
cause" is durable — it saves re-testing.

**No `decision` type.** An architecture decision is a `concept` or `mechanism` page stating what is
true now; git holds what it used to say. One history mechanism, not two.

## Frontmatter

```yaml
---
title:        # notes: the claim as a sentence. components/sources: the name.
description:  # what question this answers, so an agent can decide whether to open it
type:         # source | component | concept | mechanism | insight | procedure | reference | question | hub
tags:         # every tag must be registered in _tags.md
updatedOn:    # bumped on every edit, for any reason
status:       # settled | draft          (default settled; omit when settled)

# claim-bearing (concept, mechanism, insight, procedure, reference, component):
volatility:   # timeless | slow | fast
verifiedOn:   # last date the claim was re-checked against code; omit only if timeless
              # on a procedure this means the last date it was RUN

# provenance — at least one must be non-empty:
repo:         # path or org/repo — required on any page citing code
sourceCommit: # short sha — required whenever bare `file:line` refs appear; needs repo
sources:      # [../sources/<slug>.md]
derivedFrom:  # [../notes/<slug>.md]

# type: source only:
origin:       # URL — Notion, Confluence, Jira, a PR
fetchedOn:    # the date the content was read
via:          # mcp:notion | mcp:confluence | mcp:jira | paste | web
outcome:      # filed | nothing-new | superseded
---
```

**Bump `updatedOn` on every edit. Bump `verifiedOn` only when you actually re-checked.** Dates are
facts, never guesses.

`repo` is per-page, not global — that is what lets one wiki span several repos.

`volatility` will mostly be `fast` here, and that's correct. It earns its place for the minority of
claims that outlive the code: domain invariants, protocol guarantees, "retries must be idempotent."
Lint warns past 365 days for `slow`, 90 days for `fast`.

## Sources

There is no local copy of anything. For code that costs nothing — `repo` + `sourceCommit` is a
stronger upstream than a frozen copy, and `drift.py` reads it. For documents it costs something
real, and this is how it's paid:

- **Quote, don't summarize.** With no local copy, a summary can't be re-derived if the upstream is
  edited or deleted. Source pages carry verbatim excerpts of the passages the claims rest on —
  enough to tell whether the live document still says the same thing. Source pages are exempt from
  the line limit for this reason.
- **`fetchedOn` is what ages.** A document read eight months ago is not evidence about what that
  page says today. Lint warns past 180 days.
- **Every document read gets a page** (invariant 6), with `outcome`:
  - `filed` — it produced claims. Excerpts required.
  - `nothing-new` — already covered. Five lines, must name the pages that cover it. No excerpts.
  - `superseded` — the document is out of date relative to the code. The most useful of the three:
    record which claim is wrong and which page states what's actually true.
- **Code never gets a source page.** `repo` + `sourceCommit` is its provenance. Otherwise you'd
  write one per file you read.

## Where things go

A conversation is already a processed artifact — co-authored, responsive to your question, arriving
half-digested. Most of it belongs nowhere.

| Part | Destination |
| --- | --- |
| A claim about the code | `notes/` with `repo` + `sourceCommit` |
| A claim from a document | `notes/` with `sources:`, and the source page it came from |
| Why the user was asking | `_log.md`, the `Wanted:` line |
| A hypothesis ruled out | `notes/` — a falsification is durable |
| How you got there, in order | `_log.md`, or nowhere |

**A PR or a debugging session is never a source.** The code is already the source of truth;
recording the conversation preserves a derivative of something that exists in better form.

### Filing

Canonical. `/survey`, `/ingest`, `/ask` and `/prune` run it; none of them restate it.

1. **Name the claims.** One line each, atomic, present tense.
2. **Find the neighbours.** `_index.md`, `_tags.md`, then `grep -ril "<keyword>" agent-wiki/`. Read
   every page covering the same concept, component, or code path. Done when each claim is marked as
   *extending*, *contradicting*, or *leaving untouched* specific pages.
3. **Contradiction pass — do not skip.** Name every existing page each claim makes false, and every
   place the repo's own docs disagree with the repo's code. Nothing contradicted → say so in one
   line.
4. **Redraw, then add.** Contradicted page → rewrite its title, direct answer and body to what is
   true now. Extended page → fold the claim in. New idea → a new page from `_templates/`. Code
   citations get `repo` + a commit-pinned URL or `sourceCommit`.
5. **Cross-component pass.** When a claim states what one component assumes, expects, or relies on
   from another, link the page describing the other side. No such page → that's a wanted note worth
   writing. State what transfers, falsifiably: *if that changes, this breaks.*
6. **Update the neighbourhood.** Reciprocal `## Related` links. Re-read each neighbour's `title` and
   `description`. Link every new page from a hub. Bump `updatedOn`; bump `verifiedOn` only where
   you re-checked.
7. **Log it.** One `_log.md` entry. Open `question` note → also a line in its `## Work log`.
8. **Lint.** `scripts/lint.py`, 0 errors.
9. **Report.** Every file changed, one bullet, redrawn pages first.

### Tags

`_tags.md` is a controlled vocabulary; lint errors on anything unregistered. A monorepo drifts
`auth` / `authn` / `auth-service` as readily as unrelated domains do. Adding a tag is deliberate —
propose it rather than coining it silently.

### The log

Append-only, newest at the bottom, one entry per operation:

```markdown
## [2026-09-26] survey | PROJ-1621 double-credit on retry
Wanted: ship the fix; third report of the same symptom
Ticket: PROJ-1621
New: settle-is-not-idempotent-under-retry.md
Redrawn: refund-flow.md — the guard is per-request, not per-account
```

Keep the `## [` prefix exact so `grep "^## \[" _log.md | tail -5` works.

## Verification

Verify a claim when you are about to rely on it, not on a schedule. Here a stale claim means a
broken deploy, so this is not optional.

- **`drift.py` is the primary tool.** Run it on the pages you plan to act on before acting.
  `fresh`/`moved` → rely on it. `touched`/`symbol-gone` → check the code, then either re-pin and
  bump `verifiedOn`, or redraw.
- **The contradiction pass** (filing step 3) catches the rest, including docs that disagree with
  code.
- **`fetchedOn` and `verifiedOn` age**, reported by lint as warnings. A warning means "check before
  relying," not "there is a task queue."
- **A `procedure` is verified by running it.** Verified by reading is unverified.
- Claims citing no lines ("there are no terminal states anywhere") are invisible to drift. Check
  those in code directly before acting on them.

## Writing a page

- **Atomic, but granularity is judgment.** One idea per page — if it needs two titles, split it. If
  two pages are only meaningful read together, merge them.
- **Title states the claim** as a sentence ("Settle is not idempotent under retry"), not a topic
  ("Settlement"). Components and sources are named, not claimed.
- **Direct answer first.** The first 1–3 sentences state the claim so a reader can stop there.
- **Self-contained.** Someone landing cold from grep must understand it without opening anything
  else. Link concepts inline where the dependency is.
- **End with `## Related`** — `[slug](../notes/slug.md) — why to follow it`.
- **Grep before writing.** Extend a page only when it's the same claim.
- **Size.** Past ~200 lines, check whether it holds two ideas. Hubs, references, questions and
  sources can be longer.

## Linking

- **Between pages:** relative markdown, `[text](../notes/slug.md)`. Never `[[wikilinks]]`. Links
  stay inside `agent-wiki/`.
- **A link to a page that doesn't exist yet is a wanted note.** Allowed, listed by lint, and it
  marks ground worth covering.
- **To code:** a commit-pinned URL,
  `https://github.com/<org>/<repo>/blob/<commit>/<path>#L<line>`. Bare `path/File.ext:line` is
  allowed only when `repo` and `sourceCommit` are set. Write the full repo path — `drift.py` cannot
  track a bare basename.

## When a ticket ships

1. Rewrite each finding still true after the fix as a present-tense fact. Keep the durable
   insights; drop the "proposed fix" parts.
2. Delete findings the fix made obsolete. Git holds the history.
3. Delete the `question` note, or cut it to durable content and retype it as `hub` if the topic
   stays active.
4. Add a `_log.md` entry.

## Style

Bullets over prose. Every sentence states a claim. Cut hedging — "it's worth noting", "might
potentially": state it or leave it out. State what is true now, not how you found it; diagnosis
belongs in `_log.md`.

> Bad: "It's also worth noting that the `updateUser` function could potentially run into issues if
> the `id` parameter happens to be undefined, which might not be handled correctly."
>
> Good: `auth.ts:42` — `updateUser` doesn't guard against `id` being undefined; crashes on the
> anonymous-user path.

> Bad: "While investigating PROJ-1234 we found that after checking the retry logic and ruling out
> the queue, the real cause turned out to be that `settle` runs twice."
>
> Good: `settle` isn't idempotent — `payments/Settle.hs:88` runs the debit twice under retry.

If a claim is unverified, say *unverified* and what would settle it.

## Reporting back

After any change, report the files changed plus a 1–2 line summary, redrawn pages first.

> Good:
> - `notes/settle-is-not-idempotent-under-retry.md` — new; `Settle.hs:88` runs the debit twice.
> - `notes/refund-flow.md` — redrawn: the guard is per-request, not per-account.
> - `_log.md` — PROJ-1621 entry.
