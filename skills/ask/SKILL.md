---
name: ask
description: Answers a question or explains a topic from the user's wiki, with citations, and files durable answers back with the user's OK. Use when the user says "check the wiki", "what does the wiki say about X", "is X in the wiki", "explain X from the wiki", or "help me understand X" in a project the wiki covers. Not for reviewing a code change against the wiki (that's /wiki:check).
argument-hint: "<question>"
allowed-tools: Bash(python3 ${CLAUDE_PLUGIN_ROOT}/scripts/locate-wiki.py*), Read(~/Documents/*/AGENTS.md), Read(~/Documents/*/ABOUT.md), Read(~/Documents/*/FILING.md), Read(~/Documents/*/wiki/**), Read(~/Documents/*/plans/**), Read(~/Documents/*/_templates/**), Bash(python3 */Documents/*/scripts/drift.py*), Bash(python3 */Documents/*/scripts/lint.py*), Bash(git -C */Documents/* add *), Bash(git -C */Documents/* commit *), Edit(~/Documents/*/wiki/**), Write(~/Documents/*/wiki/**), Grep, Glob, WebFetch, AskUserQuestion
---
# ask

The question: $ARGUMENTS

## Find the wiki

Run `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/locate-wiki.py` and follow what it prints. Its first line
is the wiki's path, written `<wiki>` below.

## Steps

1. **Find the pages.** Check `_index.md` and the hubs, then search by tag
   (`grep -rlE "^tags:.*[[ ,]<tag>[],]" wiki/`) and keyword (`grep -ril "<term>" wiki/`). Read the
   pages in full.

2. **Check what you're about to say.**
   - A `status: draft` page is unsettled; say so.
   - A stub has no answer yet; say the wiki knows the question but not the answer.
   - A page past its staleness budget: say how old it is.
   - A page that cites code: run `python3 <wiki>/scripts/drift.py <slug>…` first.

3. **Answer first, then cite** each claim by its path (`wiki/notes/<slug>.md`).
   - If the user asked you to explain something, write prose for the reader `ABOUT.md` describes:
     full sentences, the reasoning spelled out, terms defined at their level.
   - If the wiki answers only part of the question, answer that part, then say what's missing.
   - If the wiki doesn't answer it, say so first. Then offer a web search, a document to run
     through `/wiki:ingest`, or a stub for the open question. Say which parts came from you rather
     than from a page.

4. **Offer to file the answer back** if it's a summary, comparison or connection someone would
   otherwise have to work out again. Don't offer for a lookup that one page already answers. Never
   write without the user's OK. Once they agree, follow the wiki's `FILING.md`, set `derivedFrom:`
   to the pages the answer came from, then lint and commit in the wiki. Anything from outside the
   wiki goes through `/wiki:ingest` first.

5. **If the user wants to keep an explanation as a document**, that's `/wiki:writeup`. Never write
   to `user-docs/` from this skill.

6. **Log** only when you filed something: `## [date] ask | <question>`, with `Wanted:` and `New:`
   lines, as part of the commit in step 4.
