---
# csl26-q86e
title: Personal names and explicit bibliography sort keys
status: in-progress
type: feature
priority: normal
tags:
    - schema
    - engine
created_at: 2026-12-28T12:16:51Z
updated_at: 2026-12-28T12:56:59Z
---

Spec: docs/specs/PERSONAL_NAME_SORT_KEYS.md

## Design
- [x] Document mononyms, one-part names, filing keys and prior art.
- [x] Review and merge the draft before Rust implementation.

## Name representation
- [x] Support omitted name parts and preserve contributor variants and legacy input.
- [x] Verify round-trips, rendering and ordering for mononyms and structured names.
- [x] Activate the spec, regenerate schemas and references, and run just pre-commit.

## Filing keys
- [ ] Add structured sort-as and resolve explicit keys before romanization.
- [ ] Verify ordering, substitution, merged roles, identity, display and year suffixes.
- [ ] Update multilingual sorting and release notes, regenerate schemas and run just pre-commit.
- [ ] Verify CI for both implementation PRs, including after retargeting to main.
