---
name: check
description: Checks a code change against the wiki — the standards hub (style, testing conventions, checklists), recorded gotchas on the touched code, and the open plan's acceptance criteria. Use when the user says "check this against the wiki", "does this conform", "check my changes with the wiki", or wants a standards pass before opening a PR. Read-only. Not for looking something up (that's /wiki:ask) and not a correctness review (that's /code-review).
argument-hint: "[path | commit range | PR number]"
disallowed-tools: Write, Edit, NotebookEdit
allowed-tools: Bash(python3 ${CLAUDE_PLUGIN_ROOT}/scripts/locate-wiki.py*), Read(~/Documents/*/AGENTS.md), Read(~/Documents/*/ABOUT.md), Read(~/Documents/*/FILING.md), Read(~/Documents/*/wiki/**), Read(~/Documents/*/plans/**), Read(~/Documents/*/_templates/**), Bash(python3 */Documents/*/scripts/drift.py*), Grep, Glob, Agent, AskUserQuestion, Bash(git status*), Bash(git diff *), Bash(git log *), Bash(git show *), Bash(git merge-base *), Bash(git rev-parse *), Bash(git symbolic-ref *), Bash(git -C * symbolic-ref *), Bash(git remote get-url *), Bash(git -C * show *), Bash(git -C * diff *), Bash(git -C * log *), Bash(gh pr diff *), Bash(gh pr view *)
---
# check

The change to check: $ARGUMENTS — a path, a commit range, or a PR number. With nothing given, check
the branch's changes plus uncommitted work.

The rules always come from the wiki's `standards` hub, plus the gotchas recorded about the code the
change touches, and the open plan's `## Done when`. Every finding cites the rule, page or criterion
it breaks. This skill never writes anything.

## Find the wiki

Run `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/locate-wiki.py` and follow what it prints. Its first line
is the wiki's path, written `<wiki>` below.

If you're running from inside the wiki, ask which code repo to check. Read the "Where it goes"
section of `<wiki>/FILING.md`, which covers standards, plans and stubs.

## Steps

1. **Find the change.** The base branch is `git symbolic-ref --short refs/remotes/origin/HEAD`, or
   `origin/main` or `origin/master` if that isn't set. Run
   `git diff --stat $(git merge-base HEAD <base>)`, the full diff, and `git status`. Read every
   changed hand-written file in full; note which files are generated (goldens, lockfiles, codegen).
   Name the modules, components and symbols the change touches.

2. **Gather what applies.**
   - **Standards:** read `wiki/hubs/standards.md`. Keep the rules whose "Applies to" matches the
     change, and list the skipped ones in one line. Read each kept rule. Read external guides at
     their current version: `git -C <repo> show <base>:<path>`. If there are no rules yet, say so,
     point the user to "Where it goes" in `FILING.md` for how rules get added, and carry on with
     gotchas and the plan.
   - **Gotchas:** grep the wiki for each module, component and symbol the change touches, and read
     the notes about them. Skip stubs.
   - **Plan:** find open plans with `grep -rl "^status: open" plans/`. Use the one whose ticket or
     name appears in the branch name. If several match, or none do, ask. If there are no open
     plans, skip this.

3. **Check the pages you rely on** with `python3 <wiki>/scripts/drift.py <slug>…`. If a claim's code has changed (`touched` or
   `symbol-gone`), use it only after confirming it in the current code; otherwise report it under
   "Wiki out of date".

4. **Compare.**
   - Each kept rule against each hand-written change it covers. With many rule sources, give each
     to a read-only subagent that returns `file:line — rule (quoted) — what the code does`, and
     check each result yourself before reporting it.
   - Each gotcha against the change.
   - Each `## Done when` item: met, missed, or can't tell from reading. Don't run the checks; list
     their commands under "Next". If an item conflicts with a rule or with how the code actually
     works, report "plan out of date", not a problem with the code.
   - A wiki claim the change makes false: report it under "Wiki out of date".

## Output

```
# Check against the wiki: <topic>

Wiki: <path> · Rules applied: <n> (skipped: <names>) · Plan: <plans/file.md, last log date> | none

## Verdict
- Rules: follows them / almost / no — <main issue>
- Done when: <n> met / <n> missed / <n> can't tell | no plan

## Rule violations       <- rules the change breaks
## Gotchas hit           <- recorded gotchas the change runs into
## Done when             <- each item, with file:line; mark any that are out of date
## Wiki out of date      <- page — claim — what the code does now; suggest /wiki:work
## Next                  <- lint, formatter, tests to run, the plan's check commands
```

Write one bullet per finding: `file:line — the problem — the rule, page or criterion it breaks`.
Leave out empty sections. Only report findings that cite a rule, page or criterion.
