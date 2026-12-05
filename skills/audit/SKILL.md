---
name: audit
description: Health-checks the wiki — drift, contradictions, stale claims, bloated pages, missing pages, forgotten plans — reports, then fixes the findings the user approves.
argument-hint: "[tag | hub]"
disable-model-invocation: true
allowed-tools: Bash(python3 ${CLAUDE_PLUGIN_ROOT}/scripts/locate-wiki.py*), Read(~/Documents/*/AGENTS.md), Read(~/Documents/*/ABOUT.md), Read(~/Documents/*/FILING.md), Read(~/Documents/*/wiki/**), Read(~/Documents/*/plans/**), Read(~/Documents/*/_templates/**), Bash(python3 */Documents/*/scripts/drift.py*), Bash(python3 */Documents/*/scripts/lint.py*), Bash(git -C */Documents/* add *), Bash(git -C */Documents/* commit *), Edit(~/Documents/*/wiki/**), Write(~/Documents/*/wiki/**), Grep, Glob, Agent, AskUserQuestion
---

# audit

Scope: $ARGUMENTS (a tag, a hub, or empty for the whole wiki).

Lint checks structure. This reads for meaning. Report first; fix only what the user picks.

## Locate the wiki

Run `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/locate-wiki.py` and follow what it prints. Its first line
is the wiki's path, `<wiki>` below.

## Find

1. **Drift, then lint.** `python3 <wiki>/scripts/drift.py`, grouped by repo; an unreadable repo (exit 2) is the top
   finding. Then `python3 <wiki>/scripts/lint.py` errors and warnings verbatim.

2. **Scope.** A tag or hub → its pages plus direct neighbours. Empty → `_index.md`, every hub, and
   pages touched in the last 20 `_log.md` entries. Say what you didn't cover.

3. **Contradictions:** `a.md` says X / `b.md` says Y / what would settle it. Include soft ones.

4. **Stale:** a claim whose cited document changed; a `fast` claim moving faster than its budget; a
   decision page whose code has since landed but has no `repo`; an open plan whose work finished, or
   whose findings never reached `wiki/`.

5. **Bloat:** narrative or diagnosis (keep a ruled-out hypothesis, cut the story); two ideas in one
   page; pasted code instead of a citation; a ticket woven into prose; hedging; past ~200 lines.
   Keep specific details (an edge case, an exact name, a `file:line`) that support a claim.

6. **Derivable from code:** pages that mostly restate how the code works, with no why, gotcha,
   contract or decision an agent couldn't get from reading the code in a minute or two. Propose
   trimming each to its non-derivable core, or deleting it. A short page that is the entry point to
   a tricky area, linking its gotchas and contracts, stays.

7. **Missing:** stubs worth filling now, and unnamed concepts — a term used across several pages
   with no page of its own. These are invisible to lint and usually the best finding.

8. **Cross-domain:** notes whose links stay inside one domain that have a structural analogue in
   another. State what transfers, falsifiably; "both involve feedback loops" is noise.

Large scope → one read-only subagent per hub for steps 3–7; verify every finding
before reporting it.

## Report

```
# Audit: <scope>
## Drift and lint        <- verbatim
## Contradictions        <- a.md says X / b.md says Y — what would settle it
## Stale                 <- page — claim — why suspect — what to check
## Bloat                 <- page — trim | split — what kind
## Derivable from code   <- page — what's derivable — trim to <core> | delete
## Missing pages         <- concept — used in a.md, b.md; no page
## Cross-domain          <- a.md ↔ b.md — what transfers
## What I'd do first     <- one to three items
```

Omit empty sections, then ask which findings to fix.

## Fix

- Contradictions and stale claims → re-check the source, then file per `FILING.md`.
- Trim → keep the claims, replace pasted code with citations. Derivable → cut to what the code
  can't say, or delete the page and repoint its inbound links. Split → second claim to a new page,
  linked both ways and from a hub.
- Pruning alone never bumps `verifiedOn`.
- Lint to 0 errors, log one `audit` entry (`Redrawn:` / `New:` / `Deleted:`), commit, report.
