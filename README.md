# fieldnotes

A field notebook for codebases — the notes you keep while working inside a system you didn't
design. Sibling to [`commonplace`](../commonplace), which does the same for ideas rather than code.
One wiki per body of work: an employer's service, your own project, an open-source repo you
contribute to.

**Not built yet.** The working tree is still the baseline it will be built *from*.

> **If you are an agent exploring this repo: `AGENTS.md` describes the old design, not fieldnotes.**
> Everything outside `design/` is the original single-codebase wiki template (commit `ac267ba`) —
> `AGENTS.md`, `wiki/`, `skills/`, `scripts/`. The fieldnotes design exists only as a spec. Do not
> read the two as one system; they disagree in most of their particulars.

## State

| | |
| --- | --- |
| [`design/fieldnotes-spec.md`](./design/fieldnotes-spec.md) | What to build. Written as a delta against the commonplace spec — read that one first. Build order is its §12. |
| [`design/commonplace-spec.md`](./design/commonplace-spec.md) | The baseline the delta is written against. Reference copy; the canonical one lives in `~/Documents/commonplace`. |
| everything else | The original template. The starting point, not the target. |

## What fieldnotes changes

Against commonplace, the short version — the spec has the reasoning:

- **No raw layer.** The codebase is the source of truth for code; docs stay in the systems that own
  them (Notion, Confluence, Jira) and are reached over MCP. No `raw-notes/`, no `/clip`.
- **`sources/` doubles as the consumption ledger** — a source page is written for every document
  read, including the ones that taught you nothing, so you don't read them twice.
- **Verification is promoted.** `drift.py` returns to the centre; a stale note here means a broken
  deploy, not a mildly outdated belief.
- **Cross-component contracts** replace commonplace's cross-domain links: one component's
  assumption versus another's guarantee, which is where bugs live.
- **A `procedure` type** for runbooks, whose `verifiedOn` means *last run*, not *last read*.
- **Scaffold-only sharing.** One wiki per person, no team wiki — the pattern has no merge protocol
  and two people ingesting at once produce conflicting rewrites.

## Building it

Follow §12 of the fieldnotes spec. In outline: port the unchanged core from `commonplace`
(invariants, filing procedure, `lint.py`, templates, meta files), delete `raw-notes/`, apply the
deltas, restore `/survey`, then run `/add-source` against each MCP connection that actually exists
rather than guessing at them.

Once built, this README is replaced and `AGENTS.md` becomes the schema.
