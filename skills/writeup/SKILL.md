---
name: writeup
description: Writes a document for a person to read start to finish — an area explained, a decision's background, an onboarding guide — assembled from the wiki into user-docs/. Use when the user says "write this up", "save that explanation", "make a doc on X", or wants something to come back to or hand to someone. The only skill that writes user-docs/.
argument-hint: "<topic or request>"
allowed-tools: Bash(python3 ${CLAUDE_PLUGIN_ROOT}/scripts/locate-wiki.py*), Read(~/Documents/agent-wiki-*/AGENTS.md), Read(~/Documents/agent-wiki-*/ABOUT.md), Read(~/Documents/agent-wiki-*/FILING.md), Read(~/Documents/agent-wiki-*/wiki/**), Read(~/Documents/agent-wiki-*/plans/**), Read(~/Documents/agent-wiki-*/_templates/**), Bash(python3 */Documents/agent-wiki-*/scripts/drift.py*), Bash(git -C */Documents/agent-wiki-* add *), Bash(git -C */Documents/agent-wiki-* commit *), Edit(~/Documents/agent-wiki-*/user-docs/**), Write(~/Documents/agent-wiki-*/user-docs/**), Edit(~/Documents/agent-wiki-*/wiki/_log.md), Grep, Glob, AskUserQuestion
---
# writeup

The request: $ARGUMENTS

Wiki pages are short and written for agents. This skill turns some of them into one document that a
person reads from start to finish. The wiki stays the source of truth. When a document goes out of
date, regenerate it from the wiki. Don't edit it.

## Find the wiki

Run `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/locate-wiki.py` and follow what it prints. The first line
is the wiki's path. This skill calls it `<wiki>`.

## Steps

1. **Pick the reader.** The reader is the user, as `ABOUT.md` describes them, unless the request
   names someone else. If it does, ask what that reader already knows.

2. **Gather the pages.** Check `_index.md`, the hubs, tags and grep. Read each page in full, and
   follow its `## Related` links one step. Read the code that the pages cite. You're done when you
   can list every page the document depends on.

3. **Check each claim before you use it.** Put drafts, stubs and out-of-date claims under "Not
   settled", or mark them where they appear. For a claim about code, run `python3 <wiki>/scripts/drift.py <slug>…` first. Don't
   turn a draft into confident prose.

4. **Write** `<wiki>/user-docs/<slug>.md`, starting from the wiki's `_templates/writeup.md`. Begin
   with the one-paragraph summary. Describe things in the order they happen. Name the real files and
   functions, so that the reader can follow along in the code. Leave out empty sections. Make sure
   the document and the code answer every question under "Check your understanding".

5. **Log** `## [date] writeup | <title>` with a `Wanted:` line, and commit in the wiki. Report the
   document's path, the pages it used, and anything under "Not settled".

## Rules

- Never add to the wiki while you write a document. If you find something new, say so and offer
  `/wiki:work` or `/wiki:ingest`.
- If the user wants a change, change the wiki or the request. Then regenerate the document.
- Nothing in `wiki/` cites `user-docs/`.
