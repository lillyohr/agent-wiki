---
title: Wiki index — entry point and how to find notes
description: >-
  Start here. Lists the hub notes and how to search this flat wiki by filename, tag, and backlink.
type: hub
team: <your team or project name>
verifiedOn: YYYY-MM-DD
updatedOn: YYYY-MM-DD
tags: [hub, index]
---

# Wiki index

Flat folder of atomic notes for this project: everything the job needs, not just one subsystem —
domain mechanisms, environment setup, testing, and language/framework conventions all belong here
too. Hubs are curated entry points into a topic, not a hierarchy and not the boundary of what's in
scope; the list below grows as new topics come up. Most notes are reachable from several hubs.
Conventions are in `AGENTS.md` at the repo root.

## Hubs

_No hubs yet. Add one here (`type: hub`) the first time a topic gets its second note — see
"Writing a note" in `AGENTS.md`._

## Open investigations (`type: question`)

None open right now.

## History

- [_work-log](./_work-log.md) — newest-first table of what was worked on and when.
- [_doc-changelog](./_doc-changelog.md) — newest-first table of which notes changed and why.

## Finding things

```sh
ls wiki/                                   # filenames state the claim
grep -l "tags:.*<tag>" wiki/*.md           # by tag
grep -l "type: insight" wiki/*.md          # by type
grep -l "](./some-note.md)" wiki/*.md      # backlinks
```

`wiki/inbox/` holds unverified drafts. Don't treat those as fact.
