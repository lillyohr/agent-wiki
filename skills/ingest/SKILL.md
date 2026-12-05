---
name: ingest
description: Read a document — a design doc, RFC, postmortem, ticket thread, PR, Notion or Confluence page, pasted text — and file what it teaches, citing it by URL. Also extracts standards from a style guide or from an example the user calls "done right". Use when the user hands over a document to learn from or rules to follow. Other code goes through /wiki:work.
argument-hint: "<url, file, or pasted text>"
disable-model-invocation: true
allowed-tools: Bash(python3 ${CLAUDE_PLUGIN_ROOT}/scripts/locate-wiki.py*), Bash(python3 */scripts/drift.py*), Bash(python3 */scripts/lint.py*), Bash(git -C * add *), Bash(git -C * commit *)
---

# ingest

The document: $ARGUMENTS

## Locate the wiki

Run `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/locate-wiki.py` and follow what it prints: the wiki's
path (`<wiki>` below), a note if the wiki is behind the plugin, or what to ask the user. Read
`<wiki>/AGENTS.md` and `<wiki>/ABOUT.md` (missing → suggest `/wiki:onboard`, and carry on). Every wiki path in this skill (`wiki/`, `plans/`,
`FILING.md`, `_templates/`) is relative to `<wiki>`; run its scripts as
`python3 <wiki>/scripts/<name>.py` and commit with `git -C <wiki>`.

## Steps

1. **Already read?** `grep -rl "<url>" wiki/` and `grep "Read:.*<url>" wiki/_log.md`. A hit → say
   when and what it yielded; ask before re-reading.

2. **Get the content.** A URL reachable over a connector → use it. Pasted text → ask where it lives;
   if nowhere, its claims go in as `status: draft`. An LLM conversation is not a source: ingest
   what it cited, or file its claims as draft or stubs.

3. **Read it all**, in chunks if long. Name anything that didn't survive conversion (tables,
   diagrams) instead of dropping it silently.

4. **File it** per `FILING.md`, with the URL in `sources`. Two passes matter most here:
   - **Contradiction:** a document disagreeing with the code is the usual finding. The code wins;
     the page says what the document claims instead.
   - **Cross-component:** design docs often state contracts between components nowhere else. Link
     both sides.

5. **A guide or a "done right" example** (the user's words, or a style guide, CONTRIBUTING, a
   file or PR they point at):
   - A guide that lives in a code repo → link it from `standards` by URL with what it covers; don't
     restate it.
   - An example → propose each rule as `rule — where it applies — evidence (file:line)`. Keep only rules
     `FILING.md` allows. File only the ones the user approves, as rule notes
     from `_templates/rule.md` citing `user:YYYY-MM-DD`, each linked from `standards`.

6. **Nothing new** → no pages; log `Read: <url> — covered by <slug>.md`.

7. **Lint** to 0 errors, commit, report, redrawn pages first.
