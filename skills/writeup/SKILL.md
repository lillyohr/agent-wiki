---
name: writeup
description: Writes a document for a person to read start to finish — an area explained, a decision's background, an onboarding guide — assembled from the wiki into user-docs/. Use when the user says "write this up", "save that explanation", "make a doc on X", or wants something to come back to or hand to someone. The only skill that writes user-docs/.
argument-hint: "<topic or request>"
allowed-tools: Bash(python3 ${CLAUDE_PLUGIN_ROOT}/scripts/locate-wiki.py*), Read(~/Documents/*/AGENTS.md), Read(~/Documents/*/ABOUT.md), Read(~/Documents/*/FILING.md), Read(~/Documents/*/wiki/**), Read(~/Documents/*/plans/**), Read(~/Documents/*/_templates/**), Bash(python3 */Documents/*/scripts/drift.py*), Bash(git -C */Documents/* add *), Bash(git -C */Documents/* commit *), Edit(~/Documents/*/user-docs/**), Write(~/Documents/*/user-docs/**), Edit(~/Documents/*/wiki/_log.md), Grep, Glob, AskUserQuestion
---
# writeup

The request: $ARGUMENTS

The wiki is short, separate pages written for agents. This skill turns part of it into a document
a person can read from start to finish. The wiki stays the source of truth: when a document goes
out of date, regenerate it from the wiki instead of editing it.

## Find the wiki

Run `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/locate-wiki.py` and follow what it prints. Its first line
is the wiki's path, written `<wiki>` below.

## Steps

1. **Pick the reader.** It's the user, as `ABOUT.md` describes them, unless the request names
   someone else. In that case, ask what that reader already knows.

2. **Gather.** Check `_index.md`, the hubs, tags and grep. Read the pages in full, and follow each
   page's `## Related` links one step. Read the code the pages cite. You're done when you can list
   every page the document rests on.

3. **Check what you're about to say.** Put drafts, stubs and stale claims under "Not settled", or
   flag them where they appear. For claims about code, run `python3 <wiki>/scripts/drift.py <slug>…` first. Don't turn a draft into
   confident prose.

4. **Write** `<wiki>/user-docs/<slug>.md` from the wiki's `_templates/writeup.md`. Start with the
   one-paragraph summary, walk through things in the order they happen, and name the real files and
   functions so the reader can follow along in the code. Leave out empty sections. The questions
   under "Check your understanding" must be answerable from the document and the code.

5. **Log** `## [date] writeup | <title>` with a `Wanted:` line, and commit in the wiki. Report the
   document's path, the pages it drew on, and anything under "Not settled".

## Rules

- Never add to the wiki while writing a document. If something new comes up, say so and offer
  `/wiki:work` or `/wiki:ingest`.
- If the user wants a change, change the wiki or the request, then regenerate the document.
- Nothing in `wiki/` cites `user-docs/`.
