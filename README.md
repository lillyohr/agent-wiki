# agent-wiki

A wiki for agents working on a software project, from planning through code: what the work taught,
recorded so the next session starts ahead. Agents write it and agents read it; it's private to you.
One wiki per body of work: a service at work, your own project, a repo you contribute to.

It holds what the code can't tell you: why something is the way it is, where docs contradict the
code, the gotcha that cost a day, the contracts between components that no single file states.

## Start a new wiki

This repo is the template. Never write notes in it.

```sh
~/Documents/agent-wiki/scripts/new-wiki.sh payments    # -> ~/Documents/agent-wiki-payments
```

That clones it, names the template remote `template` (template fixes arrive with
`git pull template main`), and checks that lint passes. Then open Claude in the new folder and run
`/wiki:onboard`.

The skills ship as the `wiki` plugin, installed once for every wiki. If it isn't installed:

```sh
claude plugin marketplace add "$HOME/Documents/agent-wiki"
claude plugin install wiki@agent-wiki-local
```

Don't symlink `skills/*` into `~/.claude/skills/`: unprefixed names collide with commonplace's.

## Skills

| | |
| --- | --- |
| `/wiki:onboard` | Set up a fresh clone, or get oriented after time away. |
| `/wiki:work <task>` | The main loop: plan or build, verify what you lean on, file what it taught. |
| `/wiki:ingest <doc>` | Read a document — Notion, Confluence, Jira, a PR, pasted text — and file what it teaches. |
| `/wiki:ask <question>` | Answer from the wiki with citations; file durable answers back. |
| `/wiki:check [scope]` | Check a change against the `standards` hub, recorded gotchas, and the open task's `## Done when`. Read-only. |
| `/wiki:audit [scope]` | Drift, contradictions, stale claims, bloated pages. Reports, then fixes what you approve. |
| `/wiki:writeup <request>` | Write a human-readable document into `user-docs/`. The only writer of that folder. |

`/wiki:ask` and `/wiki:check` also run when you say "check the wiki" or "check this against the
wiki" from a code repo; they find the wiki whose component pages claim that repo.

## Layout

```
wiki/        agent-written pages, one idea each, organized by concept
tasks/       plans, specs and work in progress, one dated file each; goes stale fast
user-docs/   written for you to read, regenerable
AGENTS.md    the conventions; agents change it only with your OK
```

Pages are by concept, never by ticket: a ticket's plan and status live in `tasks/`, and what the
work taught becomes concept pages in `wiki/`. Nothing is copied in: code is cited by commit and
documents by URL.

> [`AGENTS.md`](./AGENTS.md) is authoritative. Where this README disagrees with it, `AGENTS.md`
> wins.
