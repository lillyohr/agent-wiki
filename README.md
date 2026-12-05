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

This repo is a template, and every clone of it is a wiki. Choose one way to start:

- **Use this clone as the wiki.** Run `pre-commit install` here. Then open Claude in this folder and
  run `/wiki:onboard`, which also registers the wiki. Get template updates with `git pull`.
- **Make a new wiki from this clone.** Run `scripts/new-wiki.sh myproject`. It creates
  `../agent-wiki-myproject`, installs the pre-commit hook, and registers the wiki. Then open Claude
  in the new folder and run `/wiki:onboard`. Get template updates with `git pull template main` in
  the new wiki.

`new-wiki.sh` copies everything in the clone it runs from. Run it only from a clone that has no
pages of its own; otherwise each new wiki starts with those pages.

## Skills

| Skill | What it does |
| --- | --- |
| `/wiki:onboard` | Explains the wiki to the user and writes `ABOUT.md`. Run it once per wiki, or when something changes. |
| `/wiki:work <task>` | Does a task: reads the relevant pages, checks them against the code, does the work, and files what it learned. |
| `/wiki:ingest <doc>` | Reads a document, such as a design doc, ticket, PR or pasted text, and files what it teaches. Also turns a style guide or a "done right" example into rules. |
| `/wiki:ask <question>` | Answers or explains from the wiki, with citations. Files useful answers back with the user's OK. |
| `/wiki:writeup <request>` | Writes a document for a person to read from start to finish, in `user-docs/`. |
| `/wiki:check [change]` | Checks a change against the rules on the `standards` hub, known gotchas, and the open plan. Never writes anything. |
| `/wiki:audit [scope]` | Finds pages that are out of date, contradictory, too long or missing. Reports first, then fixes what the user picks. |

- `/wiki:ask`, `/wiki:check` and `/wiki:writeup` also start on their own when the user says "check
  the wiki", "check this against the wiki", or "write this up".
- Every skill works from a code repo. It finds the registered wiki whose component pages list that
  repo. It also says when the wiki needs a template update.
- Skills don't ask for permission in wikis under `~/Documents`. Wikis in other places work the
  same, but ask first.
- Lint runs on every commit, through pre-commit.

## Layout

```
AGENTS.md    what agents read first: where things are, and how far to trust them
FILING.md    the rules and steps for writing
ABOUT.md     who the user is, what the wiki covers, its repos (written by /wiki:onboard)
wiki/        pages written by agents, one idea each, organized by concept
plans/       plans, specs and work in progress, one dated file each; they go out of date
user-docs/   documents for a person to read, written by /wiki:writeup
skills/      the skills in the wiki plugin
scripts/     lint.py, drift.py, locate-wiki.py, new-wiki.sh
_templates/  page shapes, with finished examples in examples/
```

Pages belong to concepts, never to tickets. A ticket's plan and progress go in `plans/`. What the
work taught goes on concept pages in `wiki/`. Nothing is copied in: pages cite code by commit and
documents by URL.

If this README and `AGENTS.md` disagree, `AGENTS.md` is right.
