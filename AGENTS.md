# agent-wiki — agent conventions

A wiki for agents working in a codebase: what you learn working inside a system, recorded so the next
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

## Evergreen by concept, never by ticket

`wiki/` follows [evergreen notes](https://notes.andymatuschak.org/z5E5QawiXCMbtNtupvxeoEX):
atomic, densely linked, rewritten as understanding changes — and
[factored by concept](https://notes.andymatuschak.org/z2hQEhqWkdRLL9JUwfawZZx), "rather than by
author, book, event, project, topic". A page per ticket is a page per event: what one ticket taught
about a concept ends up stranded in that ticket's page, and the next ticket's lessons about the same
concept land somewhere else. Nothing accumulates.

So work and knowledge live apart:

| What | Where | Evergreen? |
| --- | --- | --- |
| A plan, ticket status, next steps, dead ends in progress | `tasks/` | No — goes stale fast |
| What the work taught | concept pages in `wiki/` | Yes |
| That the work happened | `_log.md` entry, with its `Ticket:` line | Append-only record |

There is no per-ticket page type in `wiki/`. A task file links out to the pages its work produced;
no page in `wiki/` links into `tasks/`.

## Tasks

`tasks/` holds plans and in-flight work state, one file per piece of work, ticketed or not. **Plans
and task files go stale fast.** A plan records what someone meant to do on the day it was written,
never what is true. Treat every task file as unverified: re-check any claim in it against the code
before acting on it, and never cite it from `wiki/` (lint enforces this).

- **Filename:** `YYYY-MM-DD-<ticket-or-slug>.md`, dated by when the work started —
  `2026-12-02-PROJ-1621-double-credit.md`, `2026-12-02-backend-plan.md`. `ls tasks/` sorts it.
  Don't rely on file modification times; git doesn't keep them.
- **Shape:** from `_templates/task.md` — a `status` (`open | shipped | abandoned`), the plan, a
  dated `## Work log` of milestones and dead ends, and `## Produced` linking the wiki pages the work
  created or redrew.
- **Kept, not deleted.** A shipped task stays as a record. Its durable findings must already live in
  `wiki/` as concept pages; the task file is never where knowledge ends up.
- `grep -l "^status: open" tasks/*.md` is what's in flight.

## Written for agents, private to the user

This wiki is written for agents working on the user's behalf: organized, titled and styled so an
agent landing cold can find a page, judge it from its name, and stop after the direct answer. The
user can read it, but it isn't shaped for them. `user-docs/` is the layer written for the user, and
`/writeup` is how anything reaches other people.

It is also private. Nothing here is a team artifact, and that should be used. Record what a shared
wiki can't hold: what's still not understood, the thing that gets forgotten every time, a blunt
assessment of code the user has to work with, a dead end they'd be embarrassed to explain. This is
some of the highest-value content for the next session, and it is exactly what gets sanitized out
the moment anyone else might read it.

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
6. **Documents are their own ground truth.** A claim from a document cites the document's URL in
   `sources`. Nothing is copied here, and there are no source pages (§ Sources). When a document
   goes out of date, the claims resting on it are redrawn or deleted, and git holds what they used
   to say.
7. **An LLM conversation is never a source.** It can generate claims and questions; it cannot ground
   them. A claim out of one gets real provenance, or is filed `status: draft`, or becomes a stub
   (§ Stubs) naming what would settle it. The user's own stated decision is different: quote their words in the note and cite
   `sources: [user:YYYY-MM-DD]`.
8. **`user-docs/` is derived and regenerable.** Only `/writeup` writes there. Nothing in
   `wiki/` may cite it. Enforced by lint.
9. **Pages are rewritten as understanding changes, not appended to.** `_log.md` is the only
   append-only file here.
10. **This wiki is its own repo, outside the codebase it describes.** Your notes don't belong in
    someone else's project history.

## Layout

```
wiki/
├── _index.md              # entry point: hubs, stubs, how to search
├── _log.md                # append-only, one entry per operation
├── _tags.md               # the controlled tag vocabulary
├── components/            # type: component — services, modules, dependencies, teams
├── notes/                 # concept | mechanism | insight | reference | procedure
└── hubs/                  # type: hub — topic entry points
tasks/                     # plans and in-flight work, YYYY-MM-DD-<slug>.md. Not evergreen; goes stale fast.
user-docs/                 # agent-authored, human-read, regenerable. Only /writeup writes here.
scripts/lint.py            # structural lint, offline; 0 errors before committing
scripts/drift.py           # which pages cite code that has changed
skills/                    # one directory per skill; `ls skills/` is the list
_templates/                # note, procedure, component, hub, task
```

**There is no raw layer.** Code is already immutable, addressable and diffable by commit;
documents live in the systems that own them and are cited by URL. Nothing is copied locally.

**Type folders are not topic folders.** Nothing is filed by subject. A page's subjects live in its
tags and in the hubs that link it, so one page can belong to many topics.

**Filenames are claims or names in kebab-case** — `settle-is-not-idempotent-under-retry.md`,
`payments-api.md`. You should be able to decide whether to open a file from its name alone.
Prefix with the subsystem when it scopes the claim — `refund-settle-is-not-idempotent.md`,
`auth-session-cache-is-per-pod.md` — so `ls notes/` groups related pages.

**How the user refers to it.** "In the wiki" means `wiki/`. A doc named by topic — "the testing
doc", "the Haskell notes" — means that topic's hub. New knowledge on the topic becomes an atomic
note linked from that hub, not an addition to the hub's body. No hub for the topic yet → create
one and link it from `_index.md`.

"Check the wiki for X" or "what does the wiki say about X" is a lookup: `/ask`. "Check this against
the wiki" or "does this conform" is a review of a change: `/check`.

**Finding things:** `wiki/_index.md` first, then `_tags.md`, then
`grep -rl "tags:.*<tag>" wiki/`. Backlinks: `grep -rl "](.*/<slug>.md)" wiki/`.
Backlinks are never stored in frontmatter — a hand-maintained list goes stale.

## Types

| type | Folder | What it is |
| --- | --- | --- |
| `component` | `components/` | a service, module, external dependency, or team |
| `concept` | `notes/` | an idea true regardless of where it shows up |
| `mechanism` | `notes/` | how a specific system works |
| `insight` | `notes/` | a non-obvious claim, gotcha, or falsification |
| `procedure` | `notes/` | how to do X: deploy, test against staging, reproduce, roll back |
| `reference` | `notes/` | a lookup table or file map |
| `hub` | `hubs/` | curated entry point into a topic, one line per link on why it matters |

A ruled-out hypothesis is an `insight`, not discarded narrative. "The retry path was not the
cause" is durable — it saves re-testing.

**No `decision` type.** An architecture decision is a `concept` or `mechanism` page stating what is
true now; git holds what it used to say. One history mechanism, not two.

**No `question` type.** A page per ticket or investigation breaks concept orientation
(§ Evergreen by concept). Work state goes in `tasks/`; an open question about a concept is a stub.

## Frontmatter

```yaml
---
title:        # notes: the claim as a sentence. components: the name.
description:  # what question this answers, so an agent can decide whether to open it
type:         # component | concept | mechanism | insight | procedure | reference | hub
tags:         # every tag must be registered in _tags.md
updatedOn:    # bumped on every edit, for any reason
status:       # settled | draft | stub   (default settled; omit when settled)

# claim-bearing (concept, mechanism, insight, procedure, reference, component):
volatility:   # timeless | slow | fast
verifiedOn:   # last date the claim was re-checked against code or its document; omit only if timeless
              # on a procedure this means the last date it was RUN

# provenance — at least one must be non-empty:
repo:         # path or org/repo — required on any page citing code
sourceCommit: # short sha — required whenever bare `file:line` refs appear; needs repo
sources:      # [https://… document URL, user:YYYY-MM-DD]
derivedFrom:  # [../notes/<slug>.md]
---
```

**Bump `updatedOn` on every edit. Bump `verifiedOn` only when you actually re-checked.** Dates are
facts, never guesses.

`repo` is per-page, not global — that is what lets one wiki span several repos.

`volatility` will mostly be `fast` here, and that's correct. It earns its place for the minority of
claims that outlive the code: domain invariants, protocol guarantees, "retries must be idempotent."
Lint warns past 365 days for `slow`, 90 days for `fast`.

## Sources

The upstream is the ground truth, and nothing is copied here.

- **Code:** `repo` + `sourceCommit`. `drift.py` reads it.
- **Documents:** the URL in the note's `sources`. Re-checking a claim means re-reading that document;
  bump `verifiedOn` when you do.
- **The user's own decisions:** `user:YYYY-MM-DD` in `sources`, with their words quoted in the note.
- **A document out of date relative to the code** is worth a line in the note that cites it:
  "the design doc says X; the code does Y." Where docs contradict code is one of the things this
  wiki is for.
- **A document gone or rewritten** → redraw or delete the claims that rested on it. Git holds what
  they said.
- **Reads that taught nothing** get one `Read:` line in that operation's `_log.md` entry, so
  `grep "Read:.*<url>" wiki/_log.md` stops you reading them again.

## Where things go

A conversation is already a processed artifact — co-authored, responsive to your question, arriving
half-digested. Most of it belongs nowhere.

| Part | Destination |
| --- | --- |
| A claim about the code | `notes/` with `repo` + `sourceCommit` |
| A claim from a document | `notes/` with the document's URL in `sources:` |
| Why the user was asking | `_log.md`, the `Wanted:` line |
| A hypothesis ruled out | `notes/` — a falsification is durable |
| A plan, or the state of work in progress | `tasks/` |
| How you got there, in order | `_log.md`, or nowhere |

**A PR or a debugging session is never a source.** The code is already the source of truth;
recording the conversation preserves a derivative of something that exists in better form.

### Filing

Canonical. `/work`, `/ingest`, `/ask` and `/audit` run it; none of them restate it.

1. **Name the claims.** One line each, atomic, present tense.
2. **Find the neighbours.** `_index.md`, `_tags.md`, then `grep -ril "<keyword>" wiki/`. Read
   every page covering the same concept, component, or code path. Done when each claim is marked as
   *extending*, *contradicting*, or *leaving untouched* specific pages.
3. **Contradiction pass — do not skip.** Name every existing page each claim makes false, and every
   place the repo's own docs disagree with the repo's code. Nothing contradicted → say so in one
   line.
4. **Redraw, then add.** Contradicted page → rewrite its title, direct answer and body to what is
   true now. Extended page → fold the claim in. New idea → a new page from `_templates/`. Code
   citations get `repo` + a commit-pinned URL or `sourceCommit`.
5. **Cross-component pass.** When a claim states what one component assumes, expects, or relies on
   from another, link the page describing the other side. No such page → create it as a stub. State what transfers, falsifiably: *if that changes, this breaks.*
6. **Update the neighbourhood.** Reciprocal `## Related` links. Re-read each neighbour's `title` and
   `description`. Link every new page from a hub. Bump `updatedOn`; bump `verifiedOn` only where
   you re-checked.
7. **Log it.** One `_log.md` entry. Work with an open task file → also a line in its `## Work log`,
   and the new or redrawn pages under its `## Produced`.
8. **Lint.** `scripts/lint.py`, 0 errors.
9. **Report.** Every file changed, one bullet, redrawn pages first.

### Tags

`_tags.md` is a controlled vocabulary; lint errors on anything unregistered. A monorepo drifts
`auth` / `authn` / `auth-service` as readily as unrelated domains do. Adding a tag is deliberate —
propose it rather than coining it silently.

### The log

Append-only, newest at the bottom, one entry per operation:

```markdown
## [2026-09-26] work | PROJ-1621 double-credit on retry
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
- **Before starting work in a domain, run the full sweep** (`scripts/drift.py`, no arguments). It
  lists every drifted page and edits nothing.
- **The contradiction pass** (filing step 3) catches the rest, including docs that disagree with
  code.
- **`verifiedOn` ages**, reported by lint as warnings. A warning means "check before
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
- **Size.** Past ~200 lines, check whether it holds two ideas. Hubs and references can be longer.

## Linking

- **Between pages:** relative markdown, `[text](../notes/slug.md)`. Never `[[wikilinks]]`. Links
  stay inside `wiki/`.
- **Every link resolves.** A page worth linking to is worth creating: if the content isn't known
  yet, create it as a stub (§ Stubs). Lint errors on a link to a missing page.
- **Never link into `tasks/` or `user-docs/`.** Links go the other way: a task file links to the
  pages its work produced.
- **To code:** a commit-pinned URL,
  `https://github.com/<org>/<repo>/blob/<commit>/<path>#L<line>`. Bare `path/File.ext:line` is
  allowed only when `repo` and `sourceCommit` are set. Write the full repo path — `drift.py` cannot
  track a bare basename.

## Stubs

A stub is a page that should exist but whose content isn't known yet: `status: stub`, created from
the normal template. Its title is the concept or the open question ("Why settle retries twice"),
and its body says what should be added and what would settle it. A stub makes no claims, so it
needs no provenance or `verifiedOn`.

- **Stubs are not evidence.** Never cite one as support for a claim.
- **Create one instead of a dangling link**, and link it from where the question came up and from
  a hub, like any page. It's trackable: `grep -rl "^status: stub" wiki/`, and lint lists them.
- **Filling one** is ordinary filing: retitle it to the claim, replace the body, drop `status`.
- A question that needs a plan and steps to answer is work, not a page: it gets a task file, which
  links to the stub; never the reverse.

## Standards and `/check`

The `standards` hub (`wiki/hubs/standards.md`) is the rule set a change must conform to: style
guides, testing conventions, change checklists, and gotchas that amount to rules. `/check` reads it
and checks a diff against every entry that applies. It is the only list `/check` enforces, so a rule
that isn't linked from it isn't checked.

- **One line per entry**, saying what it checks and which files or areas it applies to, so `/check`
  can skip entries a diff doesn't touch.
- **Rule-shaped pages.** A page linked from `standards` states a rule ("X must Y") with the reason.
  It can also sit under a topic hub — `haskell` explains, `standards` enforces.
- **External sources** — a style skill or guide that lives in the code repo itself — are linked by
  URL with the path, and `/check` reads their current version from the repo, not a pinned one.
- No `standards` hub yet → `/check` says so and offers to create it; it doesn't invent rules.

Correctness review is not the wiki's job: use Claude Code's own `/code-review`.

## When a ticket ships

1. Rewrite each finding still true after the fix as a present-tense fact. Keep the durable
   insights; drop the "proposed fix" parts.
2. Delete findings the fix made obsolete. Git holds the history.
3. Set the task file's `status: shipped` and list every page the work produced under `## Produced`.
   The file stays as a record; check nothing durable lives only there.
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
