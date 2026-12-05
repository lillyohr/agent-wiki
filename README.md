# agent-wiki

A wiki for agents working on a software project, from planning through code: what the work taught,
recorded so the next session starts ahead. Agents write it and agents read it; it's private to the
user. One wiki per body of work: a service at work, a personal project, a repo the user contributes to.

It holds what the code can't say: why something is the way it is, where docs contradict the
code, the gotcha that cost a day, the contracts between components that no single file states.

## Start a new wiki

```sh
# once
brew install pre-commit
claude plugin marketplace add <path to this repo>
claude plugin install wiki@agent-wiki-local

# per wiki
scripts/new-wiki.sh myproject    # -> ../agent-wiki-myproject, registered so skills can find it
```

Then run `/wiki:onboard` in the new folder. Get template updates with `git pull template main`.

## Skills

| | |
| --- | --- |
| `/wiki:onboard` | Explain the wiki to the user and write `ABOUT.md`. Run once per wiki, or when things change. |
| `/wiki:work <task>` | The main loop: plan or build, verify the pages it relies on, file what it taught. |
| `/wiki:ingest <doc>` | Read a document — Notion, Confluence, Jira, a PR, pasted text — and file what it teaches; extract standards from a guide or a "done right" example. |
| `/wiki:ask <question>` | Answer or explain from the wiki with citations; file durable answers back. |
| `/wiki:writeup <request>` | Write a document for a person to read start to finish, into `user-docs/`. |
| `/wiki:check [scope]` | Check a change against the `standards` hub, recorded gotchas, and the open plan's `## Done when`. Read-only. |
| `/wiki:audit [scope]` | Find stale, contradictory, bloated or missing pages. Reports, then fixes what the user approves. |

- `/wiki:ask`, `/wiki:check` and `/wiki:writeup` also start on their own when the user says "check
  the wiki", "check this against the wiki", or "write this up".
- Every skill works from a code repo: it finds the registered wiki (`~/.config/agent-wiki/wikis`)
  whose component pages list that repo, and says when the wiki needs a template update.
- Skills skip permission prompts for wikis under `~/Documents`; wikis elsewhere work the same but
  ask for permission.

Lint runs on every commit through pre-commit.

## Layout

```
AGENTS.md    what agents read first: where things are and how far to trust them
FILING.md    the rules and procedure for writing
ABOUT.md     who the user is, what this wiki covers, its repos (written by /wiki:onboard)
wiki/        agent-written pages, one idea each, organized by concept
plans/       plans, specs and work in progress, one dated file each; goes stale fast
user-docs/   documents for a person to read, by /wiki:writeup; regenerable
skills/      the wiki plugin's skills
scripts/     lint.py, drift.py, locate-wiki.py, new-wiki.sh
_templates/  page shapes, with finished examples in examples/
```

Pages are by concept, never by ticket: a ticket's plan and status live in `plans/`, and what the
work taught becomes concept pages in `wiki/`. Nothing is copied in: code is cited by commit and
documents by URL.

> [`AGENTS.md`](./AGENTS.md) is authoritative. Where this README disagrees with it, `AGENTS.md`
> wins.
