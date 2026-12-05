# agent-wiki

A wiki for agents working in a codebase — what you learn working inside a system, recorded so the next
session starts ahead. One wiki per body of work: an employer's service, your own project, an
open-source repo you contribute to.

The code is the source of truth; this is what the code can't tell you. Why something is the way it
is, where the docs contradict it, the gotcha that cost a day, the contracts between components no
single file states. **If a reader could get it faster by reading the code, it doesn't belong here.**

## Start a new wiki

This repo is the template. Never write notes in it. Make a new wiki from it:

```sh
~/Documents/agent-wiki/scripts/new-wiki.sh payments    # -> ~/Documents/agent-wiki-payments
```

That clones it, calls the template remote `template` (later template fixes arrive with
`git pull template main`), and checks that lint passes. Then open Claude in the new folder and run
`/wiki:onboard`.

## Start here

**Run `/wiki:onboard`.** It sets up a fresh clone — asks which repos this wiki covers,
checks that verification can actually read them, seeds the tag vocabulary — or tells you what's
in here and what the code has outrun, if you're coming back to it.

The skills are installed once, as the `wiki` plugin, and work in every wiki made from this template.
They run namespaced (`/wiki:work`, `/wiki:ingest`, …), so they never clash with
commonplace's skills of the same names. If the plugin isn't installed yet:

```sh
claude plugin marketplace add "$HOME/Documents/agent-wiki"
claude plugin install wiki@agent-wiki-local
```

Don't symlink `skills/*` into `~/.claude/skills/`: unprefixed names collide with commonplace's.

## Skills

| | |
| --- | --- |
| `/onboard` | Set up a fresh clone, or get oriented after time away. |
| `/work <task>` | The main loop: do work in the codebase, verify what you lean on, file what it taught. |
| `/ingest <doc>` | Read a document — Notion, Confluence, Jira, a PR, pasted text — and file what it teaches. |
| `/ask <question>` | Answer from the wiki with citations; file durable answers back. |
| `/check [scope]` | Check a code change against the `standards` hub and recorded gotchas. Read-only. |
| `/audit [scope]` | Drift, contradictions, stale claims, bloated pages. Reports, then fixes what you approve. |
| `/writeup <request>` | Write a human-readable document into `user-docs/`. The only writer of that folder. |

`scripts/lint.py` checks this table against `ls skills/` — it has drifted before.

## Layout

```
wiki/           agent-owned pages: components, notes, hubs. Evergreen, by concept
tasks/          plans and work in progress, one dated file each. Goes stale fast
user-docs/      agent-written, human-read, regenerable
AGENTS.md       the schema — the only file I write
```

There is no raw layer. Code lives in its repos, documents live in the systems that own them, and
nothing is copied here. A note cites the document's URL, and when the document goes out of date the
note is redrawn or deleted; git holds what it used to say.

**Pages are by concept, never by ticket.** A ticket's plan and status live in `tasks/`; what the
work taught becomes concept pages in `wiki/`. Plans go stale fast, so nothing in `wiki/` cites
them. See `AGENTS.md`, "Evergreen by concept, never by ticket".

`/ask` and `/check` also run on their own when you say "check the wiki" or "check this against
the wiki" from a code repo; they find the wiki whose component pages claim that repo.

This wiki is private, which is what lets it hold "I still don't understand why this works."
`/writeup` exists for anything that has to reach other people.

> [`AGENTS.md`](./AGENTS.md) is the schema and the source of truth. This README is orientation only
> — where the two disagree, `AGENTS.md` is right.
