---
name: work
description: Does a task — planning or code — in a project the wiki covers — reads the relevant pages, verifies the ones the task relies on, plans in plans/, does the work, and files what it taught.
argument-hint: "<task>"
disable-model-invocation: true
allowed-tools: Bash(python3 ${CLAUDE_PLUGIN_ROOT}/scripts/locate-wiki.py*), Read(~/Documents/*/AGENTS.md), Read(~/Documents/*/ABOUT.md), Read(~/Documents/*/FILING.md), Read(~/Documents/*/wiki/**), Read(~/Documents/*/plans/**), Read(~/Documents/*/_templates/**), Bash(python3 */Documents/*/scripts/drift.py*), Bash(python3 */Documents/*/scripts/lint.py*), Bash(git -C */Documents/* add *), Bash(git -C */Documents/* commit *), Edit(~/Documents/*/wiki/**), Write(~/Documents/*/wiki/**), Edit(~/Documents/*/plans/**), Write(~/Documents/*/plans/**)
---

# work

The task: $ARGUMENTS

## Locate the wiki

Run `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/locate-wiki.py` and follow what it prints. Its first line
is the wiki's path, `<wiki>` below.

The task happens in a code repo: the current directory when run from one. Started inside the wiki
and the task touches code → ask which repo, then read that repo's own `CLAUDE.md` / `AGENTS.md`
before working in it.

## Scale to the task

A small task — one change or one question — takes the short path: orient on the pages it touches,
verify only the claims it acts on, plan in the chat, and file at the end only if something durable
came up. Multi-step work takes every step below.

## Steps

1. **Orient.** Read `_index.md`, the relevant hubs, and grep by module, symbol and tag.
   Done when you can name the 1–5 pages you'll rely on and the claims you'll act on.

2. **Verify those claims** per `AGENTS.md` Verification. Several `touched` pages → one read-only
   subagent each (`model: "haiku"`), returning `still-true` / `claim-changed` (with `file:line`) /
   `unsure`. Drift exit 2 (a repo can't be read) → fix that first.

3. **Plan.** More than a few steps → `plans/YYYY-MM-DD-<ticket-or-slug>.md` from
   `_templates/plan.md`, or the open plan for this work if one exists. Acceptance criteria go under
   `## Done when` as checks (a command, a test, an observable outcome) plus constraints the
   implementer couldn't infer. A small task → plan in the chat.

4. **File before acting** only when step 2 found a page that's wrong: rewrite it now, per
   `FILING.md`, so the correction survives an interrupted task. Everything else is filed once, in
   step 6.

5. **Do the task.** With a plan, add a `## Work log` line at each milestone and each dead end.

6. **File after acting** what the work revealed: gotchas hit, claims the code contradicted,
   mechanisms understood, contracts between components. A correction the user gave that should
   apply to every future change ("we always X", "never Y here") → a rule note from
   `_templates/rule.md` citing `user:YYYY-MM-DD`, linked from `standards`. Each page filed goes under the plan's
   `## Produced`. Nothing worth re-deriving → file nothing and say so.

7. **Close the plan** when the work ships or is abandoned:
   - Findings still true → present-tense facts on their concept pages, without "proposed fix"
     wording. Findings the change made obsolete → delete.
   - Acceptance criteria worth keeping → tests in the code. Rules that must keep holding →
     `standards` entries.
   - `status: shipped` (or `abandoned`), `## Produced` complete, nothing durable left only in the
     plan.

8. **Lint** to 0 errors, commit with `git -C <wiki>`, and **report**: the task outcome, then every wiki file changed, one
   bullet each, redrawn pages first.
