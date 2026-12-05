---
name: ask
description: Answers a question or explains a topic from the user's wiki, with citations, and files durable answers back with the user's OK. Use when the user says "check the wiki", "what does the wiki say about X", "is X in the wiki", "explain X from the wiki", or "help me understand X" in a project the wiki covers. Not for reviewing a code change against the wiki (that's /wiki:check).
argument-hint: "<question>"
allowed-tools: Bash(python3 ${CLAUDE_PLUGIN_ROOT}/scripts/locate-wiki.py*), Read(~/Documents/agent-wiki-*/AGENTS.md), Read(~/Documents/agent-wiki-*/ABOUT.md), Read(~/Documents/agent-wiki-*/FILING.md), Read(~/Documents/agent-wiki-*/wiki/**), Read(~/Documents/agent-wiki-*/plans/**), Read(~/Documents/agent-wiki-*/_templates/**), Bash(python3 */Documents/agent-wiki-*/scripts/drift.py*), Bash(python3 */Documents/agent-wiki-*/scripts/lint.py*), Bash(git -C */Documents/agent-wiki-* add *), Bash(git -C */Documents/agent-wiki-* commit *), Edit(~/Documents/agent-wiki-*/wiki/**), Write(~/Documents/agent-wiki-*/wiki/**), Grep, Glob, WebFetch, AskUserQuestion
---
# ask

The question: $ARGUMENTS

## Find the wiki

Run `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/locate-wiki.py` and follow what it prints. The first line
is the wiki's path. This skill calls it `<wiki>`.

## Steps

1. **Find the pages.** Check `_index.md` and the hubs. Search by tag with
   `grep -rlE "^tags:.*[[ ,]<tag>[],]" wiki/` and by keyword with `grep -ril "<term>" wiki/`. Read
   each page in full.

2. **Check each claim before you use it.**
   - `status: draft`: tell the user the page isn't settled.
   - A stub: tell the user the wiki has the question but no answer.
   - A page older than its `volatility` allows: tell the user how old it is.
   - A page that cites code: run `python3 <wiki>/scripts/drift.py <slug>…` first.

3. **Answer first. Then cite each claim** by its path (`wiki/notes/<slug>.md`).
   - If the user asks you to explain something, write prose for the reader that `ABOUT.md`
     describes. Use full sentences, give the reasoning, and define terms at that reader's level.
   - If the wiki answers only part of the question, answer that part. Then say what's missing.
   - If the wiki doesn't answer it, say so first. Then offer a web search, a document for
     `/wiki:ingest`, or a stub for the open question. Say which parts came from you, not from a
     page.

4. **Offer to file the answer** if it's a summary, comparison or connection that someone would
   otherwise work out again. Don't offer when one page already answers the question. Never write
   without the user's OK. When the user agrees, follow the wiki's `FILING.md`, set `derivedFrom:`
   to the pages you used, then lint and commit in the wiki. Send anything from outside the wiki
   through `/wiki:ingest` first.

5. **If the user wants to keep an explanation as a document**, use `/wiki:writeup`. Never write to
   `user-docs/` from this skill.

6. **Log** only when you filed something: `## [date] ask | <question>`, with `Wanted:` and `New:`
   lines. Include the log entry in the commit from step 4.
