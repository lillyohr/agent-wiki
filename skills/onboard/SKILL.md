---
name: onboard
description: Explains the wiki to the user and writes ABOUT.md — who they are, what the wiki covers, its repos. Run when ABOUT.md is missing, or when the user's role or the wiki's scope changes.
argument-hint: "[what changed, if re-running]"
disable-model-invocation: true
allowed-tools: Bash(python3 ${CLAUDE_PLUGIN_ROOT}/scripts/locate-wiki.py*), Read(~/Documents/*/AGENTS.md), Read(~/Documents/*/ABOUT.md), Read(~/Documents/*/FILING.md), Read(~/Documents/*/wiki/**), Read(~/Documents/*/plans/**), Read(~/Documents/*/_templates/**), Bash(python3 */Documents/*/scripts/lint.py*), Bash(git -C */Documents/* add *), Bash(git -C */Documents/* commit *), Write(~/Documents/*/ABOUT.md), Edit(~/Documents/*/ABOUT.md), Write(~/Documents/*/wiki/components/**), Edit(~/Documents/*/wiki/_index.md), Edit(~/Documents/*/wiki/_log.md)
---
# onboard

$ARGUMENTS

This skill is for the user, not for agents: explain how the wiki works, then record who they are.
Nothing else.

## Find the wiki

Run `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/locate-wiki.py` and follow what it prints. Its first line
is the wiki's path, written `<wiki>` below.

If you're in a code repo and no wiki matches, ask the user which wiki this repo belongs to.

## Steps

1. **Explain the wiki** in a few short, plain paragraphs:
   - Agents write it and read it, so the next session starts ahead. Pages hold what the code can't
     tell you: why things are the way they are, gotchas, decisions, what components expect from
     each other. One idea per page, organized by concept, never by ticket.
   - Plans and work in progress go in `plans/` and go stale; what the work taught goes in `wiki/`.
   - The skills: `/wiki:work <task>` (the main loop), `/wiki:ingest <doc>`, `/wiki:ask`,
     `/wiki:check`, `/wiki:writeup`, `/wiki:audit`. "Check the wiki for X" looks something up;
     "check this against the wiki" reviews a change against the `standards` hub.
   - Agents change `AGENTS.md` and `ABOUT.md` only with the user's OK.
   - If `wiki/hubs/standards.md` has no rules yet, say so, and explain how rules get added, using
     "Where it goes" in `FILING.md`. Don't ask for rules now.

2. **Write `ABOUT.md`** in exactly the shape of `_templates/about.md`: a title and three bullets,
   **User**, **Covers** and **Repos**, each a line or two of short phrases. No prose and no other
   sections; lint fails it past 12 lines. Ask only for what you don't already know: the user's
   role, what they know well, and what they're still learning; what the wiki covers, in one
   sentence; and its repos (path or `org/repo`, and what each one is), or "none yet, planning".
   Show the draft and write it once the user agrees. Details about a repo go on its component page
   in `wiki/components/`, linked from `_index.md`, not in `ABOUT.md`. When re-running, update only
   what changed.

3. **Register the wiki** if `locate-wiki.py` said it isn't registered: run the `--register` command
   it printed, so skills can find this wiki from a code repo.

4. **Log** `## [date] onboard | <what was set up or changed>`, lint until 0 errors, and commit with
   `git -C <wiki>`.
