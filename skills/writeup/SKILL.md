---
name: writeup
description: Writes a document for a person to read start to finish — an area explained, a decision's background, an onboarding guide — assembled from the wiki into user-docs/. Use when the user says "write this up", "save that explanation", "make a doc on X", or wants something to come back to or hand to someone. The only skill that writes user-docs/.
argument-hint: "<topic or request>"
allowed-tools: Bash(python3 ${CLAUDE_PLUGIN_ROOT}/scripts/locate-wiki.py*), Read(~/Documents/*/AGENTS.md), Read(~/Documents/*/ABOUT.md), Read(~/Documents/*/FILING.md), Read(~/Documents/*/wiki/**), Read(~/Documents/*/plans/**), Read(~/Documents/*/_templates/**), Bash(python3 */Documents/*/scripts/drift.py*), Bash(git -C */Documents/* add *), Bash(git -C */Documents/* commit *), Edit(~/Documents/*/user-docs/**), Write(~/Documents/*/user-docs/**), Edit(~/Documents/*/wiki/_log.md), Grep, Glob, AskUserQuestion
---

# writeup

The request: $ARGUMENTS

The wiki is terse and atomic for agents. This assembles part of it into a document a person can
follow. Documents are derived: the wiki is canonical, and a stale document is regenerated from the
wiki, never patched.

## Locate the wiki

Run `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/locate-wiki.py` and follow what it prints. Its first line
is the wiki's path, `<wiki>` below.

## Steps

1. **Audience.** The user, as `ABOUT.md` describes them, unless the request names another reader;
   then ask what that reader already knows.

2. **Gather.** `_index.md`, hubs, tags, grep. Read the pages in full and follow `## Related` one
   hop out. Read the code entry points the pages cite. Done when you can list every page the
   document rests on.

3. **Check what you'll assert.** Draft, stub, and past-budget claims go under "Not settled", or are
   flagged inline where they appear. Code claims → drift (above) first. Don't turn a
   draft into confident prose.

4. **Write** `<wiki>/user-docs/<slug>.md` from the wiki's `_templates/writeup.md`. Lead with the one-paragraph
   picture; walk through in the order things happen; name real files and functions so the reader
   can follow in the code. Drop empty sections. Questions under "Check your understanding" must be
   answerable from the document plus the code.

5. **Log** `## [date] writeup | <title>` with a `Wanted:` line, and commit in the wiki. Report the path, the pages it drew
   on, and anything under "Not settled".

## Rules

- Never add to the wiki while writing. Something new surfaced → say so and offer `/wiki:work` or
  `/wiki:ingest`.
- A requested change → change the wiki or the request, then regenerate.
- Nothing in `wiki/` cites `user-docs/`.
