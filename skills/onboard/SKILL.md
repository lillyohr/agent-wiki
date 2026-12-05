---
name: onboard
description: Explains the wiki to the user and writes ABOUT.md — who they are, what the wiki covers, its repos. Run when ABOUT.md is missing, or when the user's role or the wiki's scope changes.
argument-hint: "[what changed, if re-running]"
disable-model-invocation: true
allowed-tools: Bash(python3 ${CLAUDE_PLUGIN_ROOT}/scripts/locate-wiki.py*), Read(~/Documents/agent-wiki-*/AGENTS.md), Read(~/Documents/agent-wiki-*/ABOUT.md), Read(~/Documents/agent-wiki-*/FILING.md), Read(~/Documents/agent-wiki-*/wiki/**), Read(~/Documents/agent-wiki-*/plans/**), Read(~/Documents/agent-wiki-*/_templates/**), Bash(python3 */Documents/agent-wiki-*/scripts/lint.py*), Bash(git -C */Documents/agent-wiki-* add *), Bash(git -C */Documents/agent-wiki-* commit *), Write(~/Documents/agent-wiki-*/ABOUT.md), Edit(~/Documents/agent-wiki-*/ABOUT.md), Write(~/Documents/agent-wiki-*/wiki/components/**), Edit(~/Documents/agent-wiki-*/wiki/_index.md), Edit(~/Documents/agent-wiki-*/wiki/_log.md), AskUserQuestion
---
# onboard

$ARGUMENTS

This skill is for the user, not for agents. Explain how the wiki works, then record who the user is.
Do nothing else.

## Find the wiki

Run `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/locate-wiki.py` and follow what it prints. The first line
is the wiki's path. This skill calls it `<wiki>`.

If you're in a code repo and no wiki matches, ask the user which wiki the repo belongs to.

## Steps

1. **Explain the wiki** in a few short, plain paragraphs:
   - Agents write it and read it, so each session starts with what earlier sessions learned. Pages
     hold what the code can't show: why things are the way they are, gotchas, decisions, and what
     components expect from each other. Each page holds one idea and belongs to a concept, never
     to a ticket.
   - Plans and work in progress go in `plans/`, and they go out of date. What the work taught goes
     in `wiki/`.
   - The skills are `/wiki:work <task>` (the main loop), `/wiki:ingest <doc>`, `/wiki:ask`,
     `/wiki:check`, `/wiki:writeup` and `/wiki:audit`. "Check the wiki for X" looks something up.
     "Check this against the wiki" reviews a change against the `standards` hub.
   - Agents change `AGENTS.md` and `ABOUT.md` only with the user's OK.
   - If `wiki/hubs/standards.md` has no rules yet, say so. Explain how rules get added, from "Where
     it goes" in `FILING.md`. Don't ask for rules now.

2. **Write `ABOUT.md`** in exactly the shape of `_templates/about.md`: a title and three bullets,
   **User**, **Covers** and **Repos**. Write each bullet as a line or two of short phrases. Add no
   prose and no other sections. Lint fails the file if it passes 12 lines. Ask only for what you
   don't know yet:
   - the user's role, what the user knows well, and what the user is still learning;
   - what the wiki covers, in one sentence;
   - the repos it covers (path or `org/repo`, and what each one is), or "none yet, planning".

   Show the draft. Write it when the user agrees. Put details about a repo on its component page in
   `wiki/components/`, linked from `_index.md`, not in `ABOUT.md`. When you run this skill again,
   update only what changed.

3. **Register the wiki** if `locate-wiki.py` said it isn't registered. Run the `--register` command
   that it printed, so that skills can find this wiki from a code repo.

4. **Log** `## [date] onboard | <what was set up or changed>`. Lint until 0 errors, and commit with
   `git -C <wiki>`.
