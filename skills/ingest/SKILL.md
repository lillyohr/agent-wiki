---
name: ingest
description: Read a document — Notion, Confluence, Jira, a PR, pasted text — and file what it teaches, citing the document by URL.
disable-model-invocation: true
---

# ingest

The document: $ARGUMENTS

For the sources that aren't code: design docs, RFCs, postmortems, ticket threads, wiki pages
elsewhere. Code doesn't come through here — `/survey` handles that, and a commit is already better
provenance than anything this skill could write.

The document is the ground truth and stays where it lives. Nothing is copied here: notes cite its
URL. **Read `AGENTS.md` in full before filing**; its "Filing" section is canonical and is not
restated here.

## Steps

1. **Check whether it's been read.** `grep -rl "<url>" agent-wiki/` finds notes citing it;
   `grep "Read:.*<url>" agent-wiki/_log.md` finds reads that taught nothing. Either hit → say when
   and what it yielded, and ask whether to re-read.

2. **Get the content.**
   - A URL reachable over MCP → use that connection's tools.
   - Pasted text with no URL → there's nothing to cite. Ask where it lives; if it lives nowhere,
     file its claims as `status: draft`.
   - Nothing available → say so rather than half-fetching.

3. **Refuse to launder an LLM conversation.** Invariant 7: a chat with a model can generate claims,
   not ground them. If it cited something, ingest *that*. If it cited nothing, its claims can still
   be filed — as `status: draft`, or a `question` note, with what would settle them. The user's own
   decisions are the exception: quote them and cite `user:YYYY-MM-DD`.

4. **Read it fully.** Long document → read in chunks; don't work from the first one. Note what
   didn't survive conversion (tables, diagrams, embedded boards) rather than silently dropping it.

5. **File it** per `AGENTS.md`, each new or redrawn note carrying the URL in `sources`. Two steps
   carry the weight here:
   - **The contradiction pass.** A document disagreeing with the code is the most common thing this
     skill finds. The code wins: redraw the page, and say in it what the document claims instead.
   - **The cross-component pass.** Design docs are where contracts between components are stated
     explicitly — often the only place. Link both halves.

6. **Nothing new?** No pages. Add `Read: <url> — taught nothing new; covered by <slug>.md` to the
   log entry.

7. **Lint** to 0 errors, **commit**, and **report** per `AGENTS.md`, redrawn pages first.

## Rules

- **File only what the wiki lacks or has wrong.** Say so when a document taught nothing, rather
  than manufacturing content.
- If a tag you want isn't in `_tags.md`, propose it rather than coining it.
