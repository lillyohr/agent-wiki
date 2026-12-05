---
title: The thumbnail cache is not cleared when an image is replaced
description: Why a replaced image keeps showing its old thumbnail, and where the cache key comes from
type: note
tags: [images, caching]
updatedOn: 2026-12-02
volatility: fast
verifiedOn: 2026-12-02
sources: [https://docs.example.com/upload-design]
repo: example-org/example-app
sourceCommit: 3f9c2e1
---

<!-- Fictional example. The project, paths, commit and claims are made up to show the format. -->

# The thumbnail cache is not cleared when an image is replaced

**Direct answer:** `src/thumbs/cache.ts:42` keys thumbnails by image ID only, and replacing an image
keeps its ID, so the old thumbnail is served until the cache entry expires (24 hours).

- `src/thumbs/cache.ts:42` — the key is `thumb:<imageId>:<size>`; no version or content hash.
- `src/images/replace.ts:18` — `replaceImage` overwrites the file in place and keeps the ID; it
  never calls `invalidateThumbs`.
- Ruled out: the CDN is not the cause; `infra/cdn.yaml:9` sets `max-age=60` for thumbnails, far
  shorter than the staleness seen.
- The [upload design doc][1] says replacing an image "refreshes all derived assets"; the code
  doesn't.

## Sources

[1]: https://docs.example.com/upload-design

## Related

- [image-store](../systems/image-store.md) — owns the files; doesn't notify the thumbnail cache
