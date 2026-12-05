---
name: check
description: Checks a code change against the wiki — runs the standards hub's scripted checks first, then reviews the remaining rules, recorded gotchas on the touched code, and the open plan's acceptance criteria. Use when the user says "check this against the wiki", "does this conform", "check my changes with the wiki", or wants a standards pass before opening a PR. Read-only. Not for looking something up (that's /wiki:ask) and not a correctness review (that's /code-review).
argument-hint: "[path | commit range | PR number]"
disallowed-tools: Write, Edit, NotebookEdit
allowed-tools: Bash(python3 ${CLAUDE_PLUGIN_ROOT}/scripts/locate-wiki.py*), Read(//**/agent-wiki-*/AGENTS.md), Read(//**/agent-wiki-*/FILING.md), Read(//**/agent-wiki-*/wiki/**), Read(//**/agent-wiki-*/plans/**), Read(//**/agent-wiki-*/_templates/**), Bash(python3 */agent-wiki-*/scripts/drift.py*), Grep, Glob, Agent, AskUserQuestion, Bash(git status*), Bash(git diff *), Bash(git log *), Bash(git show *), Bash(git merge-base *), Bash(git rev-parse *), Bash(git symbolic-ref *), Bash(git -C * symbolic-ref *), Bash(git remote get-url *), Bash(git -C * show *), Bash(git -C * diff *), Bash(git -C * log *), Bash(gh pr diff *), Bash(gh pr view *)
---
# check

The change to check: $ARGUMENTS. This can be a path, a commit range, or a PR number. If it's empty,
check the branch's changes and any uncommitted work.

Check the change against three things: the rules on the `standards` hub, the recorded gotchas for
the code it touches, and the open plan's `## Done when`. Run the rules' scripted checks first; use
judgment only where no script exists. Cite the rule, page or criterion behind every finding. Don't
write anything.

## Find the wiki

Run `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/locate-wiki.py` and follow what it prints. The first line
is the wiki's path. This skill calls it `<wiki>`.

If you run this skill from inside the wiki, ask which code repo to check. Read the "Where it goes"
section of `<wiki>/FILING.md`. It covers standards, plans and stubs.

## Steps

1. **Find the change.** The base branch is `git symbolic-ref --short refs/remotes/origin/HEAD`. If
   that isn't set, use `origin/main` or `origin/master`. Run
   `git diff --stat $(git merge-base HEAD <base>)`, then the full diff, then `git status`. Read each
   changed hand-written file in full. Note which files are generated, such as goldens, lockfiles
   and codegen. Name the modules, components and symbols that the change touches.

2. **Run the scripted checks.** In the code repo, run `python3 <wiki>/scripts/run-checks.py`. It
   runs every rule's `**Check:**` command and lists the rules that need judgment. Report each
   failure as a rule violation, marked `[script]`.

3. **Gather what needs judgment.**
   - **Rules:** read `wiki/hubs/standards.md`. Skip the rules that step 2 already ran. Keep the rules whose "Applies to" matches the
     change. List the skipped rules in one line. Read each rule you kept. Read each external guide
     at its current version with `git -C <repo> show <base>:<path>`. If the hub has no rules yet,
     tell the user, point them to "Where it goes" in `FILING.md`, and continue with gotchas and
     the plan.
   - **Gotchas:** grep the wiki for each module, component and symbol that the change touches.
     Read the notes about them. Skip stubs.
   - **Plan:** find open plans with `grep -rl "^status: open" plans/`. Use the plan whose ticket or
     name is in the branch name. If several plans match, or none do, ask the user. If there are no
     open plans, skip this.

4. **Check the pages you rely on** with `python3 <wiki>/scripts/drift.py <slug>…`. If a claim's code changed (`touched` or
   `symbol-gone`), confirm the claim in the current code before you use it. If you can't confirm
   it, report it under "Wiki out of date".

5. **Compare.**
   - Compare each remaining rule with each hand-written change it covers, and mark these findings
     `[reading]`. If there are many rule
     sources, give each to a read-only subagent. Each subagent returns
     `file:line — rule (quoted) — what the code does`. Check each result yourself before you report
     it.
   - Compare each gotcha with the change.
   - Mark each `## Done when` item as met, missed, or "can't tell by reading". Don't run the checks.
     List their commands under "Next". If an item conflicts with a rule or with how the code
     actually works, report "plan out of date", not a problem in the code.
   - If the change makes a wiki claim false, report it under "Wiki out of date".

## Output

```
# Check against the wiki: <topic>

Wiki: <path> · Rules applied: <n> (skipped: <names>) · Plan: <plans/file.md, last log date> | none

## Verdict
- Rules: <n> scripted checks passed, <n> failed; reviewed by reading: follows / almost / no
- Done when: <n> met / <n> missed / <n> can't tell | no plan

## Rule violations       <- rules the change breaks, each marked [script] or [reading]
## Gotchas hit           <- recorded gotchas the change runs into
## Done when             <- each item, with file:line; mark the ones that are out of date
## Wiki out of date      <- page — claim — what the code does now; suggest /wiki:work
## Next                  <- lint, formatter, tests to run, the plan's check commands
```

Write one bullet per finding: `file:line — the problem — the rule, page or criterion it breaks`.
Leave out empty sections. Report only findings that cite a rule, page or criterion.
