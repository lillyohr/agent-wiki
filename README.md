# agent-wiki

A wiki that AI agents write and read while they work on a software project, from planning to code.
Each session starts with what earlier sessions learned. The wiki is private to the user. Make one
wiki for each body of work: a service at work, a personal project, or a repo the user contributes
to.

The wiki holds what the code can't show: why things are the way they are, where docs contradict
the code, gotchas that waste real time, and what one component expects from another.

## Set up

Do this once on each machine:

```sh
brew install pre-commit
claude plugin marketplace add <path to this repo>
claude plugin install wiki@agent-wiki-local
```

Each wiki is its own repo that starts from this template. Name it for what it covers:

```sh
git clone --origin template <template-url> agent-wiki-<topic>
cd agent-wiki-<topic>
git config pull.rebase false
pre-commit install
```

- `<template-url>` can be a URL or a local path to the template, such as `~/Documents/agent-wiki`.
- `--origin template` names the template's remote `template`. The wiki is your repo, and template
  updates come from `git pull template main`.
- `pull.rebase false` makes those updates merge into the wiki's history instead of rewriting it.
- To back up the wiki or use it on several machines, add your own remote:
  `git remote add origin <your-private-repo>`. Keep that repo private, because the wiki holds
  candid notes. Without a remote, the wiki stays local.

Then open Claude in the wiki and run `/wiki:onboard`. It explains how to use the wiki, adds a page for each repo, and registers the wiki,
so skills can find it from a code repo. For another wiki, repeat these steps with a new topic.

Don't use GitHub's "Use this template" button. It makes a repo with no shared history, so you can't
pull template updates.

## Skills

| Skill | What it does |
| --- | --- |
| `/wiki:onboard` | Explains how to use the wiki, adds a page for each repo, and registers the wiki. Run it once per wiki, or when its repos change. |
| `/wiki:work <task>` | Does a task: reads the relevant pages, checks them against the code, does the work, and files what it learned. |
| `/wiki:ingest <doc or note>` | Adds a document (design doc, ticket, PR, pasted text) or something from the conversation to the wiki, with its source. Also turns a style guide or a "done right" example into rules. |
| `/wiki:ask <question>` | Answers or explains from the wiki, with citations. Files useful answers back with the user's OK. |
| `/wiki:writeup <request>` | Writes a document for a person to read from start to finish, in `user-docs/`. |
| `/wiki:check [change]` | Checks a change against the rules on the `standards` hub, known gotchas, and the open plan. Never writes anything. |
| `/wiki:audit [scope]` | Finds pages that are out of date, contradictory, too long or missing. Reports first, then fixes what the user picks. |

- `/wiki:ask`, `/wiki:ingest`, `/wiki:check` and `/wiki:writeup` also start on their own when the
  user says "check the wiki for X", "add this to the wiki", "check this against the wiki", or "write
  this up".
- Every skill works from a code repo. It finds the registered wiki whose component pages list that
  repo. It also says when the wiki needs a template update, or an audit (after 20 operations and 14
  days since the last one).
- Skills don't ask for permission inside a wiki whose folder is named `agent-wiki-<topic>`, wherever
  it lives. A wiki with another folder name works the same, but asks first.
- Lint runs on every commit, through pre-commit.

## Layout

```
AGENTS.md    what agents read first: where things are, and how far to trust them
FILING.md    the rules and steps for writing
wiki/        pages written by agents, one idea each, organized by concept
plans/       plans, specs and work in progress, one dated file each; they go out of date
checks/      scripts that standards rules can run as their check
user-docs/   documents for a person to read, written by /wiki:writeup
skills/      the skills in the wiki plugin
scripts/     lint.py, drift.py, run-checks.py, locate-wiki.py
_templates/  page shapes, with finished examples in examples/
```

Pages belong to concepts, never to tickets. A ticket's plan and progress go in `plans/`. What the
work taught goes on concept pages in `wiki/`. Nothing is copied in: pages cite code by commit and
documents by URL.

If this README and `AGENTS.md` disagree, `AGENTS.md` is right.
