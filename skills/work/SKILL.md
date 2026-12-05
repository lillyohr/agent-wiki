---
name: work
description: Does a task — planning or code — in a project the wiki covers — reads the relevant pages, verifies the ones the task relies on, plans in plans/, does the work, and files what it taught.
argument-hint: "<task>"
disable-model-invocation: true
allowed-tools: Bash(python3 ${CLAUDE_PLUGIN_ROOT}/scripts/locate-wiki.py*), Read(~/Documents/*/AGENTS.md), Read(~/Documents/*/ABOUT.md), Read(~/Documents/*/FILING.md), Read(~/Documents/*/wiki/**), Read(~/Documents/*/plans/**), Read(~/Documents/*/_templates/**), Bash(python3 */Documents/*/scripts/drift.py*), Bash(python3 */Documents/*/scripts/lint.py*), Bash(git -C */Documents/* add *), Bash(git -C */Documents/* commit *), Edit(~/Documents/*/wiki/**), Write(~/Documents/*/wiki/**), Edit(~/Documents/*/plans/**), Write(~/Documents/*/plans/**)
---
# work

The task: $ARGUMENTS

## Find the wiki

Run `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/locate-wiki.py` and follow what it prints. Its first line
is the wiki's path, written `<wiki>` below.

The task happens in a code repo: the current directory, when you start from one. If you start
inside the wiki and the task involves code, ask which repo, then read that repo's own `CLAUDE.md` or
`AGENTS.md` before working in it.

## Match the effort to the task

A small task, like one change or one question, takes the short path: read only the pages it
touches, check only the claims you'll act on, plan in the chat, and file pages at the end only if
something worth keeping came up. Bigger work takes every step below.

## Steps

1. **Read up.** Read `_index.md` and the relevant hubs, and grep by module, symbol and tag. You're
   done when you can name the 1–5 pages you'll rely on and the claims you'll act on.

2. **Check those claims** as described under "Verification" in `AGENTS.md`. If several pages have
   changed code, give each to a read-only subagent that returns `still-true`, `claim-changed` (with
   `file:line`) or `unsure`. If drift exits with 2 (it can't read a repo), fix that first.

3. **Plan.** For more than a few steps, write the plan in `plans/YYYY-MM-DD-<ticket-or-slug>.md`
   from `_templates/plan.md`, or use the open plan for this work if there is one. Put acceptance
   criteria under `## Done when`, written as checks (a command, a test, something observable),
   plus any constraints the implementer couldn't guess. For a small task, plan in the chat.

4. **Fix wrong pages before starting**, but only those: if step 2 found a page that's wrong,
   rewrite it now by following `FILING.md`, so the correction isn't lost if the task is
   interrupted. Everything else is filed once, in step 6.

5. **Do the task.** If there's a plan, add a line to its `## Work log` at each milestone and each
   dead end.

6. **File what the work taught:** gotchas you hit, claims the code contradicted, how something
   works, what one component expects from another. If the user corrected something that should
   apply to every future change ("we always X", "never Y here"), write a rule note from
   `_templates/rule.md` citing `user:YYYY-MM-DD`, and link it from the `standards` hub. List each
   page you filed under the plan's `## Produced`. If nothing is worth keeping, file nothing and say
   so.

7. **Close the plan** when the work ships or is abandoned:
   - Findings that are still true become present-tense facts on their concept pages, without
     "proposed fix" wording. Delete findings the change made obsolete.
   - Acceptance criteria worth keeping become tests in the code. Rules that must keep holding go on
     the `standards` hub.
   - Set `status: shipped` (or `abandoned`), finish `## Produced`, and make sure nothing worth
     keeping exists only in the plan.

8. **Lint** until 0 errors, commit with `git -C <wiki>`, and **report**: the result of the task,
   then every wiki file you changed, one bullet each, rewritten pages first.
