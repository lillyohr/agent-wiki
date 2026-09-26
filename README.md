# wiki

LLM-first knowledge base template, structured as
[evergreen notes](https://notes.andymatuschak.org/z5E5QawiXCMbtNtupvxeoEX): atomic, densely
linked, flat. Scope is the job, not a subject-matter boundary — domain mechanisms, environment,
tooling, and testing knowledge, whenever it's load-bearing for the work. The wiki is the map; your
codebase is the territory.

This is a **template**: `wiki/` starts empty (just the index, work log, and doc changelog
skeletons) so you build the note structure that fits your own project instead of inheriting
someone else's domain. See "Setup" in `AGENTS.md` before you start.

- [`wiki/_index.md`](./wiki/_index.md) — start here.
- [`wiki/_work-log.md`](./wiki/_work-log.md) — newest-first record of work done.
- [`AGENTS.md`](./AGENTS.md) — conventions for reading and writing notes.
- `skills/` — `/survey <task>` (do a task using the map, then chart it), `/chart` (capture
  knowledge), `/pr-review <pr-url>` (guided PR walkthrough: logic, stack, decision points),
  `/verify-against-wiki` (check local changes against the map and any style sources it names),
  `/prune-wiki` (trim notes back to atomic, generalizable claims).
  Install: `ln -s "$PWD"/skills/* ~/.claude/skills/`.
- `scripts/lint.py` — structural lint. `scripts/drift.py [slug...]` — which notes' cited code
  changed.
- `_templates/note.md` — frontmatter and skeleton for a new note.
