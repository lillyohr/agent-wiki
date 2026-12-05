---
name: ingest
description: Adds something to the user's wiki — a document (design doc, RFC, postmortem, ticket, PR, Notion or Confluence page, pasted text) or something from the conversation — and files it with its source. Also turns a style guide or a "done right" example into rules. Use when the user says "add this to the wiki", "update the wiki with this", "put this in the wiki", or hands over a document to learn from. Not for looking something up (that's /wiki:ask).
argument-hint: "<url, file, pasted text, or what to add>"
allowed-tools: Bash(python3 ${CLAUDE_PLUGIN_ROOT}/scripts/locate-wiki.py*), Read(//**/agent-wiki-*/AGENTS.md), Read(//**/agent-wiki-*/FILING.md), Read(//**/agent-wiki-*/wiki/**), Read(//**/agent-wiki-*/plans/**), Read(//**/agent-wiki-*/_templates/**), Bash(python3 */agent-wiki-*/scripts/drift.py*), Bash(python3 */agent-wiki-*/scripts/lint.py*), Bash(git -C */agent-wiki-* add *), Bash(git -C */agent-wiki-* commit *), Edit(//**/agent-wiki-*/wiki/**), Grep, Glob, AskUserQuestion
---
# ingest

What to add: $ARGUMENTS

## Find the wiki

Run `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/locate-wiki.py` and follow what it prints. The first line
is the wiki's path. This skill calls it `<wiki>`.

## Steps

If the user wants to add something from the conversation rather than a document, skip to step 4.
A decision the user stated is a source: quote it and cite `user:YYYY-MM-DD`. A claim about code
needs the code as its source: check it in the code, then cite `repo` and `sourceCommit`. Anything
else you can't source goes in as `status: draft`, or as a stub.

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
   - **What systems expect from each other:** design docs are often the only place where this is
     written down. Link the pages of both systems.

5. **If it's a style guide or a "done right" example** (a guide, CONTRIBUTING, or a file or PR the
   user points to):
   - For a guide in a code repo, link it from its topic hub by URL, with what it covers. Don't copy
     it, and don't link the whole guide from `standards`. Propose the few rules from it that the
     user wants enforced, each citing the guide section.
   - For an example, propose each rule as `rule — where it applies — evidence (file:line)`. Keep
     only rules that `FILING.md` allows. File only the rules the user approves. Start each from
     `_templates/rule.md`, cite `user:YYYY-MM-DD` (and the guide's URL), keep it short, and link
     it from the `standards` hub and its topic hub.

6. **If it taught nothing new**, file no pages. Log `Read: <url> — covered by <slug>.md`.

7. **Lint** until 0 errors, commit, and report, with rewritten pages first.
