# agent-wiki

A wiki for agents working on a software project, from planning through code: what the work taught,
recorded so the next session starts ahead. Agents write it and agents read it; it's private to the
user. One wiki per body of work: a service at work, a personal project, a repo the user contributes to.

It holds what the code can't say: why something is the way it is, where docs contradict the
code, the gotcha that cost a day, the contracts between components that no single file states.

## Start a new wiki

Each wiki is its own clone of this repo.

```sh
~/Documents/agent-wiki/scripts/new-wiki.sh myproject   # -> ~/Documents/agent-wiki-myproject
```

That clones it, names the template remote `template` (template fixes arrive with
`git pull template main`), checks that lint passes and the plugin is installed. Then open Claude in
the new folder and run `/wiki:work` on the first task. The first skill run asks who the user is,
what the wiki covers and which repos it spans, and writes `ABOUT.md`.

The skills ship as the `wiki` plugin, installed once for every wiki. If it isn't installed:

```sh
claude plugin marketplace add "$HOME/Documents/agent-wiki"
claude plugin install wiki@agent-wiki-local
```

Don't symlink `skills/*` into `~/.claude/skills/`: commonplace, the user's other wiki template,
ships skills with the same names, and unprefixed names collide.

## Skills

| | |
| --- | --- |
| `/wiki:work <task>` | The main loop: plan or build, verify the pages it relies on, file what it taught. |
| `/wiki:ingest <doc>` | Read a document — Notion, Confluence, Jira, a PR, pasted text — and file what it teaches; extract standards from a guide or a "done right" example. |
| `/wiki:ask <question>` | Answer or explain from the wiki with citations; file durable answers back. |
| `/wiki:writeup <request>` | Write a document for a person to read start to finish, into `user-docs/`. |
| `/wiki:check [scope]` | Check a change against the `standards` hub, recorded gotchas, and the open plan's `## Done when`. Read-only. |
| `/wiki:audit [scope]` | Drift, contradictions, stale claims, bloated pages. Reports, then fixes what the user approves. |

`/wiki:ask`, `/wiki:check` and `/wiki:writeup` also run when the user says "check the wiki", "check
this against the wiki", or "write this up"; from a code repo, `ask` and `check` find the wiki whose
component pages claim that repo.

Lint runs on every commit through [pre-commit](https://pre-commit.com) (`.pre-commit-config.yaml`;
`new-wiki.sh` runs `pre-commit install`, which needs `brew install pre-commit`), and
`.claude/settings.json` pre-approves lint, drift and routine git commands.

## Layout

```
ABOUT.md     who the user is, what this wiki covers, its repos; read first by every agent
wiki/        agent-written pages, one idea each, organized by concept
plans/       plans, specs and work in progress, one dated file each; goes stale fast
user-docs/   documents for a person to read, by /wiki:writeup; regenerable
AGENTS.md    the conventions; agents change it and ABOUT.md only with the user's OK
CLAUDE.md    one line, @AGENTS.md, so Claude Code loads AGENTS.md even if a CLAUDE.md sits higher up
FILING.md    how pages are written and filed
evals/       trigger tests for the skills: claude plugin eval . (results/ is gitignored)
```

Pages are by concept, never by ticket: a ticket's plan and status live in `plans/`, and what the
work taught becomes concept pages in `wiki/`. Nothing is copied in: code is cited by commit and
documents by URL.

> [`AGENTS.md`](./AGENTS.md) is authoritative. Where this README disagrees with it, `AGENTS.md`
> wins.
