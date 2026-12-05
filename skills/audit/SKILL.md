---
name: audit
description: Health-checks the wiki — drift, contradictions, stale claims, bloated pages, missing pages, forgotten plans — reports, then fixes the findings the user approves.
argument-hint: "[tag | hub]"
disable-model-invocation: true
allowed-tools: Bash(python3 ${CLAUDE_PLUGIN_ROOT}/scripts/locate-wiki.py*), Read(~/Documents/*/AGENTS.md), Read(~/Documents/*/ABOUT.md), Read(~/Documents/*/FILING.md), Read(~/Documents/*/wiki/**), Read(~/Documents/*/plans/**), Read(~/Documents/*/_templates/**), Bash(python3 */Documents/*/scripts/drift.py*), Bash(python3 */Documents/*/scripts/lint.py*), Bash(git -C */Documents/* add *), Bash(git -C */Documents/* commit *), Edit(~/Documents/*/wiki/**), Write(~/Documents/*/wiki/**), Grep, Glob, Agent, AskUserQuestion
---
# audit

Scope: $ARGUMENTS (a tag, a hub, or nothing for the whole wiki).

Lint checks structure; this checks meaning. Report first, then fix only what the user picks.

## Find the wiki

Run `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/locate-wiki.py` and follow what it prints. Its first line
is the wiki's path, written `<wiki>` below.

## Find

1. **Drift, then lint.** Run `python3 <wiki>/scripts/drift.py` and group the results by repo. A repo
   drift can't read (exit 2) is the most important finding. Then run
   `python3 <wiki>/scripts/lint.py` and include its errors and warnings word for word.

2. **Decide the scope.** For a tag or hub: its pages and the pages they link to. For the whole
   wiki: `_index.md`, every hub, and the pages touched in the last 20 `_log.md` entries. Say what
   you didn't cover.

3. **Contradictions:** two pages whose claims can't both be true. Report `a.md` says X, `b.md` says
   Y, and what would settle it. Include softer ones, like incompatible emphasis.

4. **Stale claims:** a claim whose cited document has changed; a `fast` claim about something that
   changes even faster; a decision page whose code has since been written but has no `repo`; an
   open plan whose work is finished, or whose findings never made it into `wiki/`.

5. **Bloat:** a story of how something was found (keep a wrong hypothesis, cut the story); two
   ideas on one page; pasted code instead of a citation; a ticket number woven into the text;
   hedging; a page past about 200 lines. Keep specific details, like an edge case, an exact name or
   a `file:line`, when they support a claim.

6. **Restates the code:** pages that mostly describe how the code works, with no why, gotcha,
   cross-component expectation or decision that an agent couldn't get from the code in a minute or
   two. Propose cutting each to the part the code can't tell you, or deleting it. Keep a short page
   that's the way into a tricky area and links its gotchas.

7. **Missing pages:** stubs worth filling now, and terms used across several pages with no page of
   their own. Lint can't see these, and they're usually the most useful finding.

For a large scope, give each hub to a read-only subagent for steps 3–7, and check every finding
yourself before reporting it.

## Report

```
# Audit: <scope>
## Drift and lint        <- word for word
## Contradictions        <- a.md says X / b.md says Y — what would settle it
## Stale                 <- page — claim — why it's suspect — what to check
## Bloat                 <- page — trim | split — what kind
## Restates the code     <- page — what it restates — cut to <what's left> | delete
## Missing pages         <- term — used in a.md, b.md; no page
## What I'd do first     <- one to three items
```

Leave out empty sections, then ask which findings to fix.

## Fix

- Contradictions and stale claims: check the source again, then follow `FILING.md`.
- Trim: keep the claims, and replace pasted code with citations.
- Restates the code: cut the page to what the code can't tell you, or delete it and update the
  pages that linked to it.
- Split: move the second idea to a new page, link the two both ways, and link the new page from a
  hub.
- Trimming alone never changes `verifiedOn`.
- Lint until 0 errors, log one `audit` entry (`Rewritten:` / `New:` / `Deleted:`), commit, and
  report.
