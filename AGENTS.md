# agent-wiki — agent conventions

A wiki for agents working on a software project, from planning through code: what the work taught,
recorded so the next session starts ahead. Here **the wiki** is this whole repo and **pages** are
the files in `wiki/`.

**Read `ABOUT.md` first:** who the user is, what this wiki covers, and which repos it spans. If
there's no `ABOUT.md` yet, suggest the user run `/wiki:onboard`; don't create it yourself.

**Before writing or changing anything, read `FILING.md`:** the rules and procedure for writing.

Agents edit this file and `ABOUT.md` only after the user agrees to the specific change.

## Where to find what

```
ABOUT.md       who the user is, what this wiki covers, its repos
FILING.md      how to write and file pages
wiki/          _index.md (components, hubs, stubs), _log.md, _tags.md, components/, notes/, hubs/
plans/         plans, specs and work in progress, one dated file each
user-docs/     documents written for a person by /wiki:writeup; never cited from wiki/
scripts/       lint.py (runs on commit), drift.py (pages whose cited code changed), locate-wiki.py
_templates/    page shapes; examples/ has a finished note and component page
```

**Page types:** `note` (any claim: mechanism, gotcha, decision, ruled-out hypothesis, lookup table)
and `procedure` (how to do something) in `notes/`; `component` (a service, module, dependency or
team; one per repo the wiki spans) in `components/`; `hub` (curated links into a topic) in `hubs/`.
Pages are one idea each, organized by concept, never by ticket. `wiki/hubs/standards.md` lists the
rules a change must follow; `/wiki:check` enforces exactly that list.

**How the user refers to it.** "The wiki" means this wiki. "The testing doc" or "the Haskell notes"
means that topic's hub. "Check the wiki for X" is a lookup (`/wiki:ask`); "check this against the
wiki" reviews a change (`/wiki:check`).

## Looking things up

Filenames state their claim, starting with the subsystem's name when the claim is about one
subsystem, so you can decide what to open from the name alone: `ls wiki/notes/`. Then:

- `_index.md` and the hubs, following links
- `grep -rlE "^tags:.*[[ ,]<tag>[],]" wiki/` by tag, `grep -ril "<term>" wiki/` by keyword
- `grep -rl "](.*/<slug>.md)" wiki/` for backlinks (never stored in frontmatter)
- `grep "^## \[[0-9]" wiki/_log.md | tail -5` for recent work
- `grep -rl "^status: open" plans/` for work in progress

## How far to trust what you read

- **The source wins.** The source is the code once it exists; before that, the user's recorded
  decision or the cited document. Where a page disagrees with its source, the page is wrong.
- **A page with no `repo`** records a decision or a document's claim, not a fact checked in code.
- **`status: draft`** means unverified. **`status: stub`** marks a placeholder: it names an open
  question and has no answer yet. Never cite a stub.
- **Plans go stale fast.** A plan says what someone meant to do on the day it was written, not what
  is true. Re-check any claim in one against its source before acting on it.
- **A lint warning that a page is stale** means: check it before relying on it.

## Verification

Verify a claim when you're about to rely on it, not on a schedule.

- For claims about code, run `python3 scripts/drift.py <slug>…` before acting on them. `fresh` (the file
  is unchanged) or `moved` (the file changed, but not the cited lines) means you can rely on it. `touched` or `symbol-gone` means
  it changed: check the code, then either update the cited commit and lines and set `verifiedOn` to
  today, or rewrite the page.
- Before starting work in an area, run `python3 scripts/drift.py` with no arguments to check every
  page.
- drift can't check claims that cite no lines, or decisions with no code yet. Check those against
  the code, the document, or the user directly.
