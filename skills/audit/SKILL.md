---
name: audit
description: Health-checks the wiki — drift, contradictions, out-of-date claims, bloated pages, missing pages, forgotten plans — reports, then fixes the findings the user approves.
argument-hint: "[tag | hub]"
disable-model-invocation: true
allowed-tools: Bash(python3 ${CLAUDE_PLUGIN_ROOT}/scripts/locate-wiki.py*), Read(//**/agent-wiki-*/AGENTS.md), Read(//**/agent-wiki-*/FILING.md), Read(//**/agent-wiki-*/wiki/**), Read(//**/agent-wiki-*/plans/**), Read(//**/agent-wiki-*/_templates/**), Bash(python3 */agent-wiki-*/scripts/drift.py*), Bash(python3 */agent-wiki-*/scripts/lint.py*), Bash(git -C */agent-wiki-* add *), Bash(git -C */agent-wiki-* commit *), Edit(//**/agent-wiki-*/wiki/**), Grep, Glob, Agent, AskUserQuestion
---
# audit

Scope: $ARGUMENTS (a tag, a hub, or nothing for the whole wiki).

Lint checks structure. This skill checks meaning. Report first. Then fix only what the user chooses.
Ignore any note from `locate-wiki.py` suggesting an audit; this is the audit.

## Find the wiki

Run `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/locate-wiki.py` and follow what it prints. The first line
is the wiki's path. This skill calls it `<wiki>`.

## Find

1. **Run drift, then lint.** Run `python3 <wiki>/scripts/drift.py` and group the results by repo.
   If drift can't read a repo (exit 2), report that first. Then run
   `python3 <wiki>/scripts/lint.py` and copy its errors and warnings exactly.

2. **Set the scope.** For a tag or hub, check its pages and the pages they link to. For the whole
   wiki, check `_index.md`, every hub, and the pages in the last 20 `_log.md` entries. Say what you
   didn't check.

3. **Contradictions:** two pages whose claims can't both be true. Report `a.md` says X, `b.md` says
   Y, and what would settle it. Include smaller conflicts, such as pages that stress opposite
   points.

4. **Out-of-date claims:**
   - a claim whose cited document changed;
   - a `fast` claim about something that changes even faster;
   - a decision page whose code now exists but that has no `repo`;
   - an open plan whose work is done, or whose findings never reached `wiki/`.

5. **Bloat:**
   - the story of how something was found (keep a wrong hypothesis; cut the story);
   - two ideas on one page;
   - pasted code instead of a citation;
   - a ticket number inside the text;
   - hedging;
   - a page longer than about 200 lines.

   Keep specific details, such as an edge case, an exact name or a `file:line`, when they support a
   claim.

6. **Restates the code:** pages that mostly describe how the code works. They give no reason, gotcha,
   decision, or expectation between components that an agent couldn't get from the code in two
   minutes. Propose to cut each one to the part the code can't show, or to delete it. Keep a short
   page that leads into a difficult area and links its gotchas.

7. **Uncited claims:** claims about code with no `file:line` or code URL after them. drift can't
   check these, and you can't confirm them quickly. Propose the citation, after you find the code.

8. **Could be scripted:** standards rules whose `**Check:**` says "needs judgment", or that have no
   Check line, but that a lint rule, grep, test or script could check. Propose the command.

9. **Missing pages:** stubs that are worth filling now, and terms that several pages use but that
   have no page. Lint can't find these, and they're usually the most useful findings.

For a large scope, give each hub to a read-only subagent for steps 3–9. Check each finding yourself
before you report it.

## Report

```
# Audit: <scope>
## Drift and lint        <- exact output
## Contradictions        <- a.md says X / b.md says Y — what would settle it
## Out of date           <- page — claim — why it's suspect — what to check
## Bloat                 <- page — trim | split — what kind
## Restates the code     <- page — what it restates — cut to <what's left> | delete
## Uncited claims        <- page — claim — the file:line it should cite
## Could be scripted     <- rule — proposed command
## Missing pages         <- term — used in a.md, b.md; no page
## What I'd do first     <- one to three items
```

Leave out empty sections. Then ask which findings to fix. If the user picks none, still log
`## [date] audit | <scope>` with a `Wanted:` line, and commit. The log entry is what resets the
reminder to audit.

## Fix

- Contradictions and out-of-date claims: check the source again, then follow `FILING.md`.
- Trim: keep the claims. Replace pasted code with citations.
- Restates the code: cut the page to what the code can't show, or delete it and update the pages
  that linked to it.
- Uncited claims: add the citation and `sourceCommit`, and set `verifiedOn` to today.
- Could be scripted: write the check with `/wiki:work`, then put its command on the rule's
  `**Check:**` line.
- Split: move the second idea to a new page. Link the two pages both ways, and link the new page
  from a hub.
- Trimming alone never changes `verifiedOn`.
- Lint until 0 errors. Log one `audit` entry (`Rewritten:` / `New:` / `Deleted:`), commit, and
  report.
