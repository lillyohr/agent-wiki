---
name: ingest
description: Reads a document — a design doc, RFC, postmortem, ticket thread, PR, Notion or Confluence page, pasted text — and files what it teaches, citing it by URL; also extracts standards from a style guide or a "done right" example.
argument-hint: "<url, file, or pasted text>"
disable-model-invocation: true
allowed-tools: Bash(python3 ${CLAUDE_PLUGIN_ROOT}/scripts/locate-wiki.py*), Read(~/Documents/*/AGENTS.md), Read(~/Documents/*/ABOUT.md), Read(~/Documents/*/FILING.md), Read(~/Documents/*/wiki/**), Read(~/Documents/*/plans/**), Read(~/Documents/*/_templates/**), Bash(python3 */Documents/*/scripts/drift.py*), Bash(python3 */Documents/*/scripts/lint.py*), Bash(git -C */Documents/* add *), Bash(git -C */Documents/* commit *), Edit(~/Documents/*/wiki/**), Write(~/Documents/*/wiki/**)
---
# ingest

The document: $ARGUMENTS

## Find the wiki

Run `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/locate-wiki.py` and follow what it prints. Its first line
is the wiki's path, written `<wiki>` below.

## Steps

1. **Check whether it's been read before.** Run `grep -rl "<url>" wiki/` and
   `grep "Read:.*<url>" wiki/_log.md`. If either finds it, say when and what it taught, and ask
   before reading it again.

2. **Get the content.** If the URL is reachable through a connector, use it. For pasted text, ask
   where it lives; if it lives nowhere, file its claims as `status: draft`. A conversation with an
   AI isn't a source: ingest what it cited instead, or file its claims as drafts or stubs.

3. **Read all of it**, in chunks if it's long. Say which parts couldn't be read, like tables or
   diagrams, instead of skipping them silently.

4. **File what it teaches** by following `FILING.md`, with the document's URL in `sources`. Two
   steps matter most here:
   - **Contradictions:** a document that disagrees with the code is the most common finding. The
     code wins; the page says what the document claims instead.
   - **What components expect from each other:** design docs are often the only place this is
     written down. Link both components' pages.

5. **A style guide or a "done right" example** (a guide, CONTRIBUTING, or a file or PR the user
   points to):
   - A guide that lives in a code repo: link it from the `standards` hub by URL, with what it
     covers. Don't restate it.
   - An example: propose each rule as `rule — where it applies — evidence (file:line)`, keeping only
     rules `FILING.md` allows. File only the ones the user approves, as rule notes from
     `_templates/rule.md` citing `user:YYYY-MM-DD`, each linked from the `standards` hub.

6. **If it taught nothing new**, file no pages. Log `Read: <url> — covered by <slug>.md`.

7. **Lint** until 0 errors, commit, and report, rewritten pages first.
