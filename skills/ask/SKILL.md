---
name: ask
description: Answer a question or explain a topic from the user's wiki, with citations; file durable answers back, and save an explanation to user-docs/ when asked. Use when the user says "check the wiki", "what does the wiki say about X", "is X in the wiki", "explain X from the wiki", or "help me understand X" in a project the wiki covers. Not for reviewing a code change against the wiki (that's /wiki:check).
allowed-tools: Read, Write, Edit, Bash, Grep, Glob, WebFetch, AskUserQuestion
---

# ask

The question: $ARGUMENTS

## Locate the wiki

The current directory has `AGENTS.md` and `wiki/_index.md` → that's the wiki. Otherwise, in a code
repo: match `git rev-parse --show-toplevel` (path, `~` expanded) or `git remote get-url origin`
(`org/repo`) against `repo:` in `~/Documents/*/wiki/components/*.md`. One match → use it. Several,
or none → ask which wiki. From outside the wiki, read its `AGENTS.md` and `ABOUT.md` before
answering, and use absolute paths.

## Steps

1. **Find the pages.** `_index.md`, hubs, `grep -rl "tags:.*<tag>" wiki/`, `grep -ril "<term>" wiki/`.
   Read them in full.

2. **Check what you'll assert.** `status: draft` → say it's unsettled. Stub → the wiki knows the
   question, not the answer. Past its staleness budget → say how old. Cites code →
   `scripts/drift.py <slug>` first.

3. **Answer first, then cite** each claim by path (`wiki/notes/<slug>.md`).
   - "Explain" or "help me understand" → prose for the reader `ABOUT.md` describes: full
     sentences, the reasoning spelled out, terms defined at their level. No hedging.
   - Partly answered → answer that part, then name the gap.
   - Not answered → say so first, then offer a web search, a document to `/wiki:ingest`, or a stub
     for the open question. Mark anything that came from you rather than a page.

4. **File it back** if it's a synthesis, comparison, or new connection you'd otherwise re-derive,
   per `AGENTS.md` Filing, with `derivedFrom:` the pages it came from. A one-page lookup or
   restatement → don't. Unsure → ask. Anything external gets ingested first, not smuggled in.

5. **Save it** only when the user asks to keep an explanation: `user-docs/<slug>.md` with
   frontmatter `generated: YYYY-MM-DD`, `from: [../wiki/notes/<slug>.md, …]`, `request: <one line>`.
   A saved explanation is derived: when the user wants it changed, change the wiki or the request
   and regenerate it. Nothing in `wiki/` cites it.

6. **Log** only when you filed or saved something, or found a real gap (`## [date] ask | <question>`,
   `Wanted:`, `New:` or `Saved:`). Lint to 0 errors if you wrote anything.
