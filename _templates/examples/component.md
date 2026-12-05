---
title: image-store
description: The service that stores uploaded images; what other parts of the app can rely on from it
type: component
tags: [images]
updatedOn: 2026-12-02
volatility: slow
verifiedOn: 2026-12-02
repo: example-org/image-store
sourceCommit: a81d04b
---

<!-- Fictional example. The project, paths, commit and claims are made up to show the format. -->

# image-store

**What it is:** the service that stores uploaded images and serves the originals. Thumbnails are
generated and cached elsewhere.

## Guarantees

- An upload is either stored completely or not at all — `src/upload.ts:40` writes to a temp path and
  renames.
- Image IDs never change, including on replace — `src/replace.ts:12` reuses the existing ID.

## Assumptions

- assumes anything derived from an image watches for replacements; it sends no event on replace —
  breaks for the [thumbnail cache](../notes/the-thumbnail-cache-is-not-cleared-when-an-image-is-replaced.md).

## Related

- [the-thumbnail-cache-is-not-cleared-when-an-image-is-replaced](../notes/the-thumbnail-cache-is-not-cleared-when-an-image-is-replaced.md)
  — the consumer that breaks the assumption above
