---
name: ingest
description: Reads a document — a design doc, RFC, postmortem, ticket thread, PR, Notion or Confluence page, pasted text — and files what it teaches, citing it by URL; also extracts standards from a style guide or a "done right" example.
argument-hint: "<url, file, or pasted text>"
disable-model-invocation: true
allowed-tools: Bash(python3 ${CLAUDE_PLUGIN_ROOT}/scripts/locate-wiki.py*), Read(~/Documents/agent-wiki-*/AGENTS.md), Read(~/Documents/agent-wiki-*/ABOUT.md), Read(~/Documents/agent-wiki-*/FILING.md), Read(~/Documents/agent-wiki-*/wiki/**), Read(~/Documents/agent-wiki-*/plans/**), Read(~/Documents/agent-wiki-*/_templates/**), Bash(python3 */Documents/agent-wiki-*/scripts/drift.py*), Bash(python3 */Documents/agent-wiki-*/scripts/lint.py*), Bash(git -C */Documents/agent-wiki-* add *), Bash(git -C */Documents/agent-wiki-* commit *), Edit(~/Documents/agent-wiki-*/wiki/**), Write(~/Documents/agent-wiki-*/wiki/**), Grep, Glob, AskUserQuestion
---
# ingest

The document: $ARGUMENTS

## Find the wiki

Run `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/locate-wiki.py` and follow what it prints. The first line
is the wiki's path. This skill calls it `<wiki>`.

## Steps

1. **Check whether the wiki already read it.** Run `grep -rl "<url>" wiki/` and
   `grep "Read:.*<url>" wiki/_log.md`. If either finds it, tell the user when it was read and what
   it taught. Ask before you read it again.

2. **Get the content.** If a connector can reach the URL, use the connector. For pasted text, ask
   where the text lives. If it lives nowhere, file its claims as `status: draft`. A conversation
   with an AI isn't a source. Ingest what it cited instead, or file its claims as drafts or stubs.

3. **Read all of it.** Read a long document in parts. Tell the user which parts you couldn't read,
   such as tables or diagrams. Don't skip them silently.

4. **File what it teaches.** Follow `FILING.md`, and put the document's URL in `sources`. Two steps
   matter most:
   - **Contradictions:** a document often disagrees with the code. The code is right. The page says
     what the document claims instead.
   - **What components expect from each other:** design docs are often the only place where this is
     written down. Link the pages of both components.

5. **If it's a style guide or a "done right" example** (a guide, CONTRIBUTING, or a file or PR the
   user points to):
   - For a guide in a code repo, link it from the `standards` hub by URL, with what it covers. Don't
     copy it.
   - For an example, propose each rule as `rule — where it applies — evidence (file:line)`. Keep
     only rules that `FILING.md` allows. File only the rules the user approves. Start each from
     `_templates/rule.md`, cite `user:YYYY-MM-DD`, and link it from the `standards` hub.

6. **If it taught nothing new**, file no pages. Log `Read: <url> — covered by <slug>.md`.

7. **Lint** until 0 errors, commit, and report, with rewritten pages first.
