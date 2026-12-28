# Direct CSL Rendering Specification

**Status:** Draft
**Version:** 1.0
**Date:** 2026-12-10
**Related:** [Architecture analysis](../architecture/audits/2026-12-10_DIRECT_CSL_RENDERING.md),
[`csl26-6a00`](../../.beans/csl26-6a00--direct-csl-rendering.md)

## Purpose

Render an original CSL stylesheet with Citum's document CLI. Users can
keep the styles they already trust, including local edits and dependent
journal styles. The default CLI and WASM builds retain their current
runtime footprint.

## Scope

The first release covers a local CSL 1.0.2 stylesheet, one CSL-JSON
bibliography, and a full Djot document rendered to plain text or HTML.
It covers inline citations, generated and authored Djot notes, and a
trailing bibliography. The optional `citum-migrate` installation
component provides the CSL evaluator.

Later work can extend this to live editor sessions, the server and WASM,
Markdown, additional input and output formats, CSL-M, and Citum-specific
style options. Those capabilities need their own compatibility evidence.

## Design

### CLI and style resolution

```bash
citum render doc manuscript.djot -b references.json -s journal.csl -f html
```

- Route an explicit local `.csl` path on `render doc` to the compatibility
  path before loading a native style. Native style names and YAML paths
  follow the existing resolver. Each document uses one evaluator.
- Use `-L` for an explicit locale, followed by the dependent style's
  default locale when present, then the independent style's locale and
  the processor's normal fallback. Bundle the pinned official CSL XML
  locale set with the companion. The evaluator still applies in-style
  locale overrides. An unavailable explicitly selected locale gets an
  actionable error.
- Resolve a dependent style's `independent-parent` in the dependent file's
  directory or in the parent of a conventional `dependent/` directory.
  Match the candidate's declared style ID to the parent link. Support
  `--csl-parent <path>` for an explicit local parent when those locations
  lack a match. Keep the dependent ID for diagnostics. Reject a missing,
  ambiguous, or non-independent parent. Parent and locale lookup are offline.
- Accept one CSL-JSON array and pass its records as JSON through to the
  CSL evaluator. Preserve item IDs and fields, including those with no
  native Citum equivalent. Diagnose missing references and duplicate IDs.
- Reject unsupported formats, native style overrides, and custom
  bibliography blocks with a diagnostic before writing a result. Surface
  missing or incompatible companion versions with the current install
  instruction for the `citum-migrate` component.

### Document rendering

- Use the existing Djot parser for citation locations and manual note
  references. Reuse the document pipeline's note assignment and output
  helpers where their behavior fits. Extract only the format-neutral
  operations needed by both evaluators.
- Send citation clusters in document order with stable IDs and note
  indices. Map locators, prefixes, suffixes, author-only, and suppressed
  author to citeproc-js fields. Classify the style as note or in-text
  from the resolved original XML before assigning note indices. Keep
  note order when definitions are physically out of order. Report a cite
  mode the adapter cannot map.
- The companion uses one citeproc-js instance for the run. Record
  citation updates by ID, including changes to earlier citations. Read
  the bibliography only after the final cluster and return its ordered
  entries and layout metadata. Handle styles with no bibliography.
- Insert only the final citation and bibliography results. Use the
  existing HTML placeholder path for inline and block fragments so Djot
  conversion preserves their formatting. Keep document markup and
  citations distinct. Surface any evaluator or IPC failure before
  writing output.

### Optional executable

- Reuse the installed `citum-migrate` binary with a private
  `render-csl --protocol 1` subcommand. Find it beside the CLI, then on
  `PATH`. Spawn it directly with arguments. Keep style content,
  references, and clusters in the request on standard input.
- Use one versioned JSON request and result per document. The request
  carries the resolved independent XML, effective locale, original
  CSL-JSON records, the output format, and ordered citation clusters.
  The result carries final strings keyed by cluster ID and ordered
  bibliography entries with IDs and layout metadata. Use standard error
  and a nonzero exit status for diagnostics. Reject malformed,
  mismatched, or incomplete responses.
- Keep the subprocess adapter in the CLI. The CLI, engine, and WASM
  crates can share existing document data types without linking
  `citum-migrate`, V8, or a new JavaScript bundle. The companion reuses
  the pinned processor already included in the optional executable.

## Implementation sequence

1. **Render a batch.** Add the private companion command and implement the
   contract using citeproc-js `processCitationCluster` and
   `makeBibliography`. Compare results with a standalone run of the same
   pinned processor. Include a later citation that updates an earlier one
   and authored note indices that differ from source definition order.
2. **Render a document.** Add the CLI dispatch, CSL source resolution,
   CSL-JSON handling, note scheduling, and plain/HTML document assembly.
   Test the actual CLI entrypoint with a local custom edit and a dependent
   style. Cover invalid XML, IDs, missing styles and locales, unsupported
   input options, and child process failures.
3. **Package and measure.** Document the install flow. Use the existing
   optional-component release matrix and validate matching binaries on
   Linux, macOS, and Windows wherever that matrix ships the companion.
   Test offline use and the missing-component diagnostic. Record
   release-build size, release archive size, and cold render time before
   offering the mode as an experimental capability.

## Acceptance criteria

- [ ] The same original independent, dependent, and locally edited
  style files work in the CLI without a migration step.
- [ ] For fixtures covering author-date, numeric, and notes, final
  citation text, locator placement, visible formatting, bibliography
  order, and bibliography layout match the pinned standalone
  citeproc-js result for the same resolved inputs. Include
  disambiguation, numeric range collapse, empty groups, and repeated
  notes. Keep known upstream divergences separate from integration failures.
- [ ] Native render cases and existing migrator invocations still pass.
  The default CLI and WASM dependency trees exclude V8 and the CSL
  package. Compare paired locked release
  builds on the same target and toolchain. Record raw and compressed
  sizes for the main CLI, optimized WASM, and companion, along with
  cold startup and one full-document render. The main CLI grows by at
  most 256 KiB raw on the Linux release target. WASM receives zero new
  code or data from the compatibility feature.
- [ ] Installation and rendering work with network access disabled
  after installation. Version mismatch, missing component, unsupported
  inputs, and failed rendering return an actionable error without
  producing partial output.
- [ ] The release review confirms the shipped citeproc-js and locale
  versions, their applicable terms, and the notices and source needed
  for the optional component.

## Changelog

- v1.0 (2026-12-10) Proposed direct rendering through the optional component.
