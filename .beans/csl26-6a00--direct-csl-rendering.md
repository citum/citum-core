---
# csl26-6a00
title: Direct CSL rendering
status: draft
type: feature
tags:
    - cli
    - csl
created_at: 2026-12-10T13:32:16Z
updated_at: 2026-12-10T13:32:16Z
---

Render original CSL files through the optional Citum component. Preserve the
source styles and their document-wide behavior while keeping V8 outside the
default CLI and WASM builds.

Spec: [Direct CSL Rendering](../docs/specs/DIRECT_CSL_RENDERING.md)
Analysis: [Architecture audit](../docs/architecture/audits/2026-12-10_DIRECT_CSL_RENDERING.md)

- [ ] Review and land the specification.
- [ ] Implement and verify the private document batch renderer.
- [ ] Add CLI document rendering and compare against pinned citeproc-js.
- [ ] Verify optional installation, size, offline behavior, and release terms.
