# wiki-template → fieldnotes

**Read this first: the working tree is mid-transition and does not describe one coherent system.**

This repo holds two things that don't match:

1. **The baseline template** (everything outside `design/`) — an LLM-first wiki scoped to a single
   work codebase, structured as [evergreen notes](https://notes.andymatuschak.org/z5E5QawiXCMbtNtupvxeoEX).
   This is commit `ac267ba`, preserved as-is. `AGENTS.md`, `wiki/`, `skills/` and `scripts/` all
   belong to it and describe *the old design*.
2. **Design specs for two forks** (`design/`) — neither of which this tree implements.

If you are an agent exploring this repo: **`AGENTS.md` here describes the baseline template, not
the specs.** Don't read the two as one system.

## Where things went

| | |
| --- | --- |
| [`design/commonplace-spec.md`](./design/commonplace-spec.md) | The personal-wiki fork. **Built** — it lives at `~/Documents/commonplace`, which has its own `AGENTS.md`. This copy is here so the fieldnotes delta is readable beside its baseline; the canonical one is in that repo. |
| [`design/fieldnotes-spec.md`](./design/fieldnotes-spec.md) | The code-first fork, named **fieldnotes**. **Not built.** Written as a delta against the commonplace spec. |

When fieldnotes is built from these, this directory becomes `fieldnotes` and this README is
replaced by a real one.

## The baseline template

The original design, still in the working tree. The wiki is a knowledge base about one codebase;
scope is the job rather than a subject-matter boundary. `wiki/` starts empty so the note structure
fits the project rather than inheriting someone else's domain.

- [`wiki/_index.md`](./wiki/_index.md) — entry point.
- [`AGENTS.md`](./AGENTS.md) — conventions for reading and writing notes.
- `skills/` — `/survey`, `/chart`, `/pr-review`, `/verify-against-wiki`, `/prune-wiki`.
- `scripts/lint.py` — structural lint. `scripts/drift.py` — which notes' cited code changed.

What the forks changed and why is in `design/`. The short version: one canonical filing procedure
instead of three copies, a merged log, a controlled tag vocabulary, required provenance, and type
folders — plus, for fieldnotes, no raw layer and verification promoted back to the centre.
