---
title: Tags — the controlled vocabulary
description: >-
  Every tag used anywhere in the wiki must be registered here. Lint errors on unregistered tags.
  Adding one is deliberate, so propose it rather than coining it silently.
type: meta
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

_None yet. Proposed to the user as the first pages are filed, from the areas `ABOUT.md` names._

## Types

- note
- procedure
- hub
- component

## Meta

- meta — the three underscore files
- standards — the standards hub and the rules it links
- index
- log
- tags
