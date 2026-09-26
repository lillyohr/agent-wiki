---
title: Tags — the controlled vocabulary
description: >-
  Every tag used anywhere in the wiki must be registered here. Lint errors on unregistered tags.
  Adding one is deliberate, so propose it rather than coining it silently.
type: reference
tags: [meta, tags]
updatedOn: 2026-09-26
---

# Tags

Lowercase kebab-case. Lint parses lines matching `^- <tag>` under any `##` section and errors on any
tag in use that isn't listed.

A monorepo drifts `auth` / `authn` / `auth-service` across three sessions as readily as unrelated
subjects do, and tag search quietly stops working. Note rejected aliases inline with `not:` so the
next agent picks the registered one.

## Domains

_None yet. Added during `/onboard` from the areas this wiki actually covers._

## Types

- concept
- mechanism
- insight
- procedure
- reference
- question
- hub
- source
- component

## Meta

- meta — the three underscore files
- index
- log
- tags
