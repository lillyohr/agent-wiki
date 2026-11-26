# fieldnotes

A field notebook for a codebase — what you learn working inside a system, recorded so the next
session starts ahead. One wiki per body of work: an employer's service, your own project, an
open-source repo you contribute to.

The code is the source of truth; this is what the code can't tell you. Why something is the way it
is, where the docs contradict it, the gotcha that cost a day, the contracts between components no
single file states. **If a reader could get it faster by reading the code, it doesn't belong here.**

## Start a new wiki

This repo is the template. Never write notes in it. Make a new wiki from it:

```sh
~/Documents/fieldnotes/scripts/new-wiki.sh payments    # -> ~/Documents/payments-fieldnotes
```

That clones it, calls the template remote `template` (later template fixes arrive with
`git pull template main`), and checks that lint passes. Then open Claude in the new folder and run
`/fieldnotes:onboard`.

## Start here

**Run `/fieldnotes:onboard`.** It sets up a fresh clone — asks which repos this wiki covers,
checks that verification can actually read them, seeds the tag vocabulary — or tells you what's
in here and what the code has outrun, if you're coming back to it.

The skills are installed once, as the `fieldnotes` plugin, and work in every fieldnotes wiki.
They run namespaced (`/fieldnotes:survey`, `/fieldnotes:ingest`, …), so they never clash with
commonplace's skills of the same names. If the plugin isn't installed yet:

```sh
claude plugin marketplace add "$HOME/Documents/fieldnotes"
claude plugin install fieldnotes@fieldnotes-local
```

Don't symlink `skills/*` into `~/.claude/skills/`: unprefixed names collide with commonplace's.

## Skills

| | |
| --- | --- |
| `/onboard` | Set up a fresh clone, or get oriented after time away. |
| `/survey <task>` | The main loop: do work in the codebase, verify what you lean on, file what it taught. |
| `/ingest <doc>` | Read a document — Notion, Confluence, Jira, a PR, pasted text — and file what it teaches. |
| `/ask <question>` | Answer from the wiki with citations; file durable answers back. |
| `/audit [scope]` | Drift, contradictions, stale claims, missing pages, unlinked contracts. Read-only. |
| `/prune` | Trim pages to atomic claims; sweep the source pages. |
| `/writeup <request>` | Write a human-readable document into `user-docs/`. The only writer of that folder. |
| `/add-source <kind>` | Register a new MCP connection or source kind. Once per connection. |
| `/pr-review <pr>` | Guided PR walkthrough: logic, stack, decision points. |
| `/verify-against-wiki` | Check local changes against what the wiki records. |

`scripts/lint.py` checks this table against `ls skills/` — it has drifted before.

## Layout

```
agent-wiki/     agent-owned pages: sources, components, notes, hubs
user-docs/      agent-written, human-read, regenerable
AGENTS.md       the schema — the only file I write
```

There is no raw layer. Code lives in its repos, documents live in the systems that own them, and
nothing is copied here — so source pages quote rather than summarize, and every document read gets
a page even when it taught nothing.

This wiki has one reader, which is what lets it hold "I still don't understand why this works."
`/writeup` exists for anything that has to reach other people.

> [`AGENTS.md`](./AGENTS.md) is the schema and the source of truth. This README is orientation only
> — where the two disagree, `AGENTS.md` is right.
