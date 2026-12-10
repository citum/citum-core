# Direct CSL Rendering Analysis

**Date:** 2026-12-10
**Status:** Proposal evidence
**Related:** [Draft specification](../../specs/DIRECT_CSL_RENDERING.md)

## Recommendation

Let the Citum CLI render an existing `.csl` file through the pinned
citeproc-js already shipped with the optional `citum-migrate` component.
Add a private batch-render subcommand to that executable. Keep the main
CLI and WASM builds free of a JavaScript runtime dependency.

This preserves the corpus as executable source. A custom edit or upstream
revision takes effect the next time the file is used. A dependent style
retains its own identity and locale while sharing its parent's rules.
Maintainers who want editable Citum YAML can still port individual styles.

## Evidence

### Translation discards rules before rendering

The migration audit recorded 67 of 100 sampled independent styles reaching
at least 90% combined strict fidelity after the June 2026 converter waves.
That was a fixture-based threshold measured with the migration instrument
of the time. It cannot certify behavior for a whole style.

A read-only scan of the 2,844 top-level `.csl` files in the checkout found
212 styles with a `disambiguate` condition on an `if` or `else-if` branch.
The current branch parser reads the branch and several other conditions
without retaining this attribute. That observation establishes an omitted
instruction in those files. The scan did not measure how often it affects
rendering. Preserving this one attribute would improve the converter, while
faithful native YAML still requires implementing every relevant behavior.

[Migration audit](2026-07-17_MIGRATION_APPROACH_STRATEGIC_REVIEW.md) ·
[Branch parser](../../../crates/csl-legacy/src/parser.rs#L796) ·
[CSL condition semantics](https://docs.citationstyles.org/en/stable/specification.html#choose)

### Complete document state matters

A read-only Node.js v22.23.1 probe used the repository's installed
`citeproc@2.4.63`, its English CSL locale, and two books by A. Smith from
2020 with distinct titles. It passed the original XML to `CSL.Engine`,
used `processCitationCluster` with preceding citation IDs and note
indices, applied all returned updates, and called `makeBibliography`
at the end.

| Source style | Observed result |
| --- | --- |
| APA | Adding the second book changed the first citation from `(Smith, 2020)` to `(Smith, 2020a)`. The second citation rendered as `(Smith, 2020b)` and both IDs appeared in the bibliography. |
| Chicago Notes 17th, subsequent ibid | The first note rendered the full reference with locator 12. The next note, for the same work with locator 15, rendered `Ibid., 15.` and the bibliography contained one entry. |

The probe used the Node runtime. It exercises citeproc-js's batch
semantics and leaves the optional executable, locale packaging, document
integration, and corpus-wide parity to the implementation tests.
[Pinned dependency](../../../scripts/package.json) ·
[Document pipeline](../../../crates/citum-engine/src/processor/document/README.md)

### Packaging and binary size

The local build artifacts and checked-in bundle had these sizes. The
artifacts may represent different builds, so they are inventory figures.
The implementation must measure an incremental cost using paired builds.

| Local file | Bytes |
| --- | ---: |
| `target/release/citum` | 27,602,848 |
| `target/wasm32-unknown-unknown/release/citum_bindings.wasm` before distribution optimization | 6,226,899 |
| `crates/citum-migrate/js/embedded-template-runtime.js` including inference code | 1,071,720 |

`citum-migrate` links V8 through `deno_core`. The default CLI and WASM
manifests have no such dependency. The installer already distinguishes
`citum-migrate` from the default `citum` component, and the release workflow
documents the GNU/Linux artifact used for x86-64 Linux migration. Runtime
support can reuse that installed executable and avoid a second V8 copy.
The macOS and Windows release tarballs already contain all three binaries.
The installer downloads the tarball before selecting which files to
install, so an increase in companion size can also affect the default
download on those platforms. Measure the whole archive as well as the
installed files before deciding whether to split the release artifacts.
[Migrator manifest](../../../crates/citum-migrate/Cargo.toml) ·
[CLI manifest](../../../crates/citum-cli/Cargo.toml) ·
[WASM manifest](../../../crates/citum-bindings/Cargo.toml) ·
[Installer](../../../scripts/install.sh) ·
[Release workflow](../../../.github/workflows/release.yml) ·
[Release archive builder](../../../scripts/release-binary.sh)

## Options considered

| Option | Tradeoff |
| --- | --- |
| Improve automatic conversion to Citum YAML | Retains value for creating editable native styles. Each inferred or flattened rule must still be verified against behavior it can affect. |
| Embed citeproc-js and V8 in the default CLI | Reuses the comparator, but puts the runtime into every native install and introduces a target constraint. |
| Invoke a Node.js script | Good for measuring feasibility with existing tooling. Users would need a compatible Node install and a separately pinned package. |
| Reuse the optional V8-backed executable | Runs the same processor as the comparator. Reuses the existing install component and its platform coverage. The CLI owns the subprocess and its protocol. **Recommended.** |
| Use Hayagriva and Citationberg, or write a CSL evaluator | A Rust backend is worth measuring if package size or platform availability limits adoption. Citationberg supplies a typed model. Hayagriva supplies an evaluator with tracked conformance gaps. A new evaluator would also need to reproduce document-wide behavior. |

Evaluate any replacement backend against the same original files and
ordered documents. Report each divergence with the processor version
and reference data. Preserve the chosen citeproc-js behavior for accepted
cases, including visible emphasis and order.
[Citationberg](https://docs.rs/citationberg/latest/citationberg/) ·
[Hayagriva](https://docs.rs/hayagriva/latest/hayagriva/) ·
[Hayagriva conformance tracker](https://github.com/typst/hayagriva/issues/327)

## Release considerations

The vendored JavaScript header describes CPAL 1.0 or AGPL v3 terms, while
the npm package's machine-readable license string says
`CPAL-1.0 OR AGPL-1.0`. Confirm which terms apply to the exact source
shipped, how the optional component is distributed, and what notices and
source must accompany it. Check attribution and versions for any bundled
CSL locale data separately. This is a release review for the new use of
the component, even though the migrator already includes the script.
[Upstream package metadata](https://github.com/Juris-M/citeproc-js/blob/master/package.json) ·
[Upstream licensing text](https://github.com/Juris-M/citeproc-js/blob/master/CPAL)
