---
name: ask
description: Answer a question or explain a topic from the user's wiki, with citations, and file durable answers back. Use when the user says "check the wiki", "what does the wiki say about X", "is X in the wiki", "explain X from the wiki", or "help me understand X" in a project the wiki covers. Not for reviewing a code change against the wiki (that's /wiki:check).
argument-hint: "<question>"
allowed-tools: Read, Grep, Glob, WebFetch, AskUserQuestion, Bash(python3 ${CLAUDE_PLUGIN_ROOT}/scripts/locate-wiki.py*), Bash(python3 */scripts/drift.py*)
---

# ask

The question: $ARGUMENTS

## Locate the wiki

Run `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/locate-wiki.py` and follow what it prints: the wiki's
path (`<wiki>` below), a note if the wiki is behind the plugin, or what to ask the user. Read
`<wiki>/AGENTS.md` and `<wiki>/ABOUT.md` (missing → suggest `/wiki:onboard`, and carry on). Every wiki path in this skill (`wiki/`, `plans/`,
`FILING.md`, `_templates/`) is relative to `<wiki>`; run its scripts as
`python3 <wiki>/scripts/<name>.py` and commit with `git -C <wiki>`.

## Steps

1. **Find the pages.** `_index.md`, hubs, `grep -rl "tags:.*<tag>" wiki/`, `grep -ril "<term>" wiki/`.
   Read them in full.

2. **Check what you'll assert.** `status: draft` → say it's unsettled. Stub → the wiki knows the
   question, not the answer. Past its staleness budget → say how old. Cites code →
   drift (above) first.

3. **Answer first, then cite** each claim by path (`wiki/notes/<slug>.md`).
   - "Explain" or "help me understand" → prose for the reader `ABOUT.md` describes: full
     sentences, the reasoning spelled out, terms defined at their level. No hedging.
   - Partly answered → answer that part, then name the gap.
   - Not answered → say so first, then offer a web search, a document to `/wiki:ingest`, or a stub
     for the open question. Mark anything that came from you rather than a page.

4. **Offer to file it back** if it's a synthesis, comparison, or new connection you'd otherwise
   re-derive. Never write without the user's OK. On OK: file per the wiki's `FILING.md`, with
   `derivedFrom:` the pages it came from, then lint and commit in the wiki. A one-page lookup or
   restatement → don't offer. Anything external gets ingested first, not smuggled in.

5. **The user wants to keep an explanation** → that's `/wiki:writeup`; never write `user-docs/`
   from here.

6. **Log** only when you filed something (`## [date] ask | <question>`, `Wanted:`, `New:`), as
   part of the commit in step 4.
