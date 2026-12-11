---
# csl26-8jfa
title: Add personal short-name support to Citum
status: in-progress
type: feature
priority: normal
created_at: 2026-12-10T14:30:05Z
updated_at: 2026-12-11T13:23:53Z
---

Spec: docs/specs/PERSONAL_SHORT_NAME.md

Use the citation name requested in the [CSL discussion](https://discourse.citationstyles.org/t/best-practices-for-medieval-and-icelandic-names-custom-short-names-in-csl/1915) while retaining structured bibliography names and filing keys.

- [x] Specify the native data and rendering contract.
- [x] Implement personal short-name rendering and disambiguation.
- [x] Verify behavior, regenerate schemas, and run the Rust gate.

The bibliography guide uses the existing Ásta test fixture as a complete bibliography. All schema-documentation tests pass with the corrected example.
