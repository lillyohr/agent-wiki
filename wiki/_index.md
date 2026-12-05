---
title: Index — entry point and how to find things
description: >-
  Start here. What this wiki covers, the hubs, the stubs, and how to search by tag, type,
  and backlink.
type: hub
tags: [meta, index]
updatedOn: 2026-09-26
---

# Index

## What this wiki covers

_Set during `/onboard`: the body of work this wiki is scoped to, and which repos it spans. This
line is what later answers "does this page belong here?"_

## Components

_None yet. One page per service, module, external dependency, or team, in `components/`._

## Hubs

_None yet. The first time a topic gets its second page, create a hub in `hubs/` and list it here._

## Stubs (`status: stub`)

_None yet. Pages that should exist but aren't written: `grep -rl "^status: stub" wiki/`._

## History

- [_log](./_log.md) — append-only record of every operation, newest at the bottom.
- [_tags](./_tags.md) — the controlled tag vocabulary. Every tag in use must be registered there.

## Finding things

```sh
grep -rl "tags:.*<tag>" wiki/          # by tag
grep -rl "^type: procedure" wiki/      # by type
grep -rl "](.*/<slug>.md)" wiki/       # backlinks
grep "^## \[" wiki/_log.md | tail -5   # recent operations
ls wiki/components/                    # what's known about what
scripts/drift.py                             # which pages the code has outrun
```

Pages with `status: draft` are unverified, and `status: stub` pages make no claims. Don't treat
either as settled. In-flight work lives in `../tasks/` (`grep -l "^status: open" tasks/*.md`), not here.
