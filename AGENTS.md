# agent-wiki — agent conventions

A wiki for agents working on a software project, from planning through code: what the work taught,
recorded so the next session starts ahead. One wiki per body of work — a service, a project, or an
area spanning several repos — scoped by what the user keeps coming back to.

**Read `ABOUT.md` first:** who the user is, what this wiki covers, and which repos it
spans. No `ABOUT.md` yet → ask the user those three things (repos may be "none yet, planning"),
write it from `_templates/about.md` with their OK, add a component page per repo, then carry on.

**Before writing any page, read `FILING.md`:** the filing procedure and the page format.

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

The wiki is private, not a team artifact. Record what a shared wiki would sanitize out: what's
still not understood, what gets forgotten every time, candid assessments of code, dead ends and
what they ruled out.

## What not to write

If a reader could get it faster from the code, don't write it. Write what the code can't say: why
it is the way it is, what was tried before, where docs contradict code, gotchas that cost a day,
what broke last time and the real fix, and contracts between components that no single file states.

## Where things go

`wiki/` pages are evergreen: atomic (one idea each), organized by concept rather than by ticket,
event or source, densely linked, and rewritten as understanding grows so they accumulate across
work. What one ticket teaches about a concept goes on that concept's page, where the next ticket's
lessons will join it; a page per ticket would scatter the concept across many pages.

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
FILING.md      how to write and file pages
wiki/          _index.md (start here; how to search), _log.md, _tags.md, components/, notes/, hubs/
plans/         plans, specs and work state; not evergreen
user-docs/     documents for a person, by /wiki:writeup; never cited from wiki/
scripts/       lint.py (runs on commit via pre-commit), drift.py (pages whose cited code changed), locate-wiki.py
_templates/    page shapes: note, procedure, component, hub, rule, plan, about, writeup;
               examples/ has a finished note and component page
```

**Types:** `note` (any claim: mechanism, gotcha, decision, ruled-out hypothesis, lookup table) and
`procedure` (how to do something; needs a `**Verify:**` line) live in `notes/`; `component` (a
service, module, dependency or team; one per repo the wiki spans) in `components/`; `hub` (curated
links into a topic) in `hubs/`. `_log.md` and `_tags.md` are `meta`. Folders split by type, never
by topic; topics live in tags and hubs.

**Hubs** appear when a topic has two or more pages, or the user names a topic doc. The `standards`
hub ships with the template. Every page is linked from a hub, or from `_index.md` until its topic
has one.

**How the user refers to it.** "The wiki" means `wiki/`. "The testing doc" or "the Haskell notes"
means that topic's hub; new knowledge on the topic becomes a page linked from the hub. "Check the
wiki for X" is a lookup (`/wiki:ask`); "check this against the wiki" reviews a change
(`/wiki:check`).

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
(`## Done when`: acceptance criteria as checks), a work log, and links to the pages it produced.

Plans go stale fast. A plan says what someone meant to do on the day it was written, not what is
true: re-check any claim in one against its source before acting on it. Shipped plans are kept as
records; their durable findings must already live in `wiki/`.

## Standards

`wiki/hubs/standards.md` lists the rules a change must follow: style, testing conventions,
checklists, gotchas that amount to rules. `/wiki:check` enforces exactly this list; correctness
review belongs to `/code-review`. Each rule is a note from `_templates/rule.md`, linked from the hub
with one line on what it checks and where it applies. Rules come from:

- **The user's corrections during work** ("we always X", "never Y here"), citing `user:YYYY-MM-DD`.
- **Guides already in a code repo** (CONTRIBUTING, a style doc), linked by URL, not restated.
- **An example the user calls "done right"** (a file, a PR): proposed rules, each approved by the
  user before filing.
- **Never** rules inferred from the code alone, and never what a formatter or linter enforces.

## Verification

Verify a claim when you're about to rely on it, not on a schedule.

- Code claims: `python3 scripts/drift.py <slug>…` before acting. `fresh`/`moved` → rely on it.
  `touched`/`symbol-gone` → check the code, then re-pin and bump `verifiedOn`, or rewrite the page.
  Before starting work in an area, run it with no arguments for the full sweep.
- Claims citing no lines, and decisions with no code yet, are invisible to drift: check them
  against the code, document, or user directly.
- `status: draft` pages and lint's staleness warnings mean "check before relying".

## Style

Bullets over prose. Every sentence states a claim. No hedging. State what is true now, not how you
found it. If a claim is unverified, say *unverified* and what would settle it.

> Bad: "It's also worth noting that the `updateUser` function could potentially run into issues if
> the `id` parameter happens to be undefined."
>
> Good: `auth.ts:42` — `updateUser` doesn't guard against `id` being undefined; crashes on the
> anonymous-user path.
