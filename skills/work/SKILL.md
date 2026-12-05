---
name: work
description: Does a task — planning or code — in a project the wiki covers — reads the relevant pages, verifies the ones the task relies on, plans in plans/, does the work, and files what it taught.
argument-hint: "<task>"
disable-model-invocation: true
allowed-tools: Bash(python3 ${CLAUDE_PLUGIN_ROOT}/scripts/locate-wiki.py*), Read(~/Documents/agent-wiki-*/AGENTS.md), Read(~/Documents/agent-wiki-*/ABOUT.md), Read(~/Documents/agent-wiki-*/FILING.md), Read(~/Documents/agent-wiki-*/wiki/**), Read(~/Documents/agent-wiki-*/plans/**), Read(~/Documents/agent-wiki-*/_templates/**), Bash(python3 */Documents/agent-wiki-*/scripts/drift.py*), Bash(python3 */Documents/agent-wiki-*/scripts/lint.py*), Bash(git -C */Documents/agent-wiki-* add *), Bash(git -C */Documents/agent-wiki-* commit *), Edit(~/Documents/agent-wiki-*/wiki/**), Write(~/Documents/agent-wiki-*/wiki/**), Edit(~/Documents/agent-wiki-*/plans/**), Write(~/Documents/agent-wiki-*/plans/**), Agent, Grep, Glob, AskUserQuestion
---
# work

The task: $ARGUMENTS

## Find the wiki

Run `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/locate-wiki.py` and follow what it prints. The first line
is the wiki's path. This skill calls it `<wiki>`.

The task happens in a code repo: the current directory, if you start from one. If you start inside
the wiki and the task involves code, ask which repo. Then read that repo's own `CLAUDE.md` or
`AGENTS.md` before you work in it.

## Match the effort to the task

A small task, such as one change or one question, takes the short path. Read only the pages it
touches. Check only the claims you'll act on. Plan in the chat. File pages at the end, and only if
something is worth keeping. Bigger work takes every step below.

## Steps

1. **Read up.** Read `_index.md` and the relevant hubs. Grep by module, symbol and tag. You're done
   when you can name the 1–5 pages you'll rely on and the claims you'll act on.

2. **Check those claims** as "Verification" in `AGENTS.md` describes. If the code changed for
   several pages, give each page to a read-only subagent. Each returns `still-true`,
   `claim-changed` (with `file:line`) or `unsure`. If drift exits with 2 (it can't read a repo),
   fix that first.

3. **Plan.** For more than a few steps, write the plan in `plans/YYYY-MM-DD-<ticket-or-slug>.md`,
   starting from `_templates/plan.md`. If an open plan for this work exists, use it. Put acceptance
   criteria under `## Done when` as checks: a command, a test, or a result someone can see. Add any
   constraints the implementer couldn't guess. For a small task, plan in the chat.

4. **Fix wrong pages first.** If step 2 found a wrong page, rewrite it now, following `FILING.md`.
   Then an interrupted task can't lose the fix. File everything else once, in step 6.

5. **Do the task.** If there's a plan, add a line to its `## Work log` at each milestone and each
   dead end.

6. **File what the work taught:** gotchas you hit, claims the code contradicted, how something
   works, and what one component expects from another. If the user corrected something that should
   apply to every future change ("we always X", "never Y here"), write a rule note. Start it from
   `_templates/rule.md`, cite `user:YYYY-MM-DD`, and link it from the `standards` hub. List each
   page you filed under the plan's `## Produced`. If nothing is worth keeping, file nothing and say
   so.

7. **Close the plan** when the work ships or stops:
   - Write each finding that's still true as a present-tense fact on its concept page. Remove any
     "proposed fix" wording. Delete findings that the change made false.
   - Turn acceptance criteria worth keeping into tests in the code. Put rules that must keep
     holding on the `standards` hub.
   - Set `status: shipped` (or `abandoned`) and finish `## Produced`. Make sure nothing worth
     keeping exists only in the plan.

8. **Lint** until 0 errors, commit with `git -C <wiki>`, and **report**: first the result of the
   task, then each wiki file you changed, one bullet per file, with rewritten pages first.
