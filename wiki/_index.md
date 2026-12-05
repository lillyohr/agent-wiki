---
title: Index — entry point and how to find things
description: >-
  Start here. The components, hubs and stubs, and how to search by tag, type, and backlink.
type: hub
tags: [meta, index]
updatedOn: 2026-09-26
---

# Index

What this wiki covers, who it is for, and its repos: `ABOUT.md` at the repo root. Read it first.

## Components

_None yet. One page per service, module, external dependency, or team, in `components/`._

## Hubs

- [standards](./hubs/standards.md) — the rules a change must follow; what `/wiki:check` enforces.

Other hubs appear when a topic has two or more pages, or the user names a topic doc.

## Stubs (`status: stub`)

_None yet. Pages that should exist but aren't written: `grep -rl "^status: stub" wiki/`._

## History

- [_log](./_log.md) — append-only record of every operation, newest at the bottom.
- [_tags](./_tags.md) — the controlled tag vocabulary. Every tag in use must be registered there.

## Finding things

```sh
grep -rl "tags:.*<tag>" wiki/          # by tag
grep -ril "<term>" wiki/               # by keyword
grep -rl "^type: procedure" wiki/      # by type
grep -rl "](.*/<slug>.md)" wiki/       # backlinks
grep "^## \[" wiki/_log.md | tail -5   # recent operations
ls wiki/components/                    # what's known about what
python3 scripts/drift.py               # which pages the code has outrun
```

Pages with `status: draft` are unverified, and `status: stub` pages make no claims. Don't treat
either as settled. In-flight work lives in `../plans/` (`grep -l "^status: open" plans/*.md`), not here.
