---
name: ingest
description: Read a document — a design doc, RFC, postmortem, ticket thread, PR, Notion or Confluence page, pasted text — and file what it teaches, citing it by URL. Use when the user hands over a document to learn from. Code goes through /wiki:work instead.
disable-model-invocation: true
---

# ingest

The document: $ARGUMENTS

## Steps

1. **Already read?** `grep -rl "<url>" wiki/` and `grep "Read:.*<url>" wiki/_log.md`. A hit → say
   when and what it yielded; ask before re-reading.

2. **Get the content.** A URL reachable over a connector → use it. Pasted text → ask where it lives;
   if nowhere, its claims go in as `status: draft`. An LLM conversation is not a source: ingest
   what it cited, or file its claims as draft or stubs.

3. **Read it all**, in chunks if long. Name anything that didn't survive conversion (tables,
   diagrams) instead of dropping it silently.

4. **File it** per `AGENTS.md` Filing, with the URL in `sources`. Two passes matter most here:
   - **Contradiction:** a document disagreeing with the code is the usual finding. The code wins;
     the page says what the document claims instead.
   - **Cross-component:** design docs often state contracts between components nowhere else. Link
     both sides.

5. **Nothing new** → no pages; log `Read: <url> — covered by <slug>.md`.

6. **Lint** to 0 errors, commit, report, redrawn pages first.
