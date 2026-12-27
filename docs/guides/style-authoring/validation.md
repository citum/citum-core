# Validation and Compatibility

<a id="validate-before-publishing"></a>

## Validate before publishing

Run the end-to-end style validator before publishing or comparing fidelity.

```bash
citum style validate path/to/my-journal.yaml
```

The validator parses the style, runs schema validation, resolves `extends`, verifies any `extends-pin` values, and checks `info.citum-version` against the running engine.

Machine-readable output is available for tools:

```bash
citum style validate path/to/my-journal.yaml --format json
```

<a id="engine-compatibility"></a>

## Engine compatibility

Use `info.citum-version` when a style depends on an engine feature that older versions should not try to render.

```yaml
info:
  title: Hypothetical Style With New Features
  citum-version: ">=0.49.0"
```

An older engine returns a direct version mismatch instead of an opaque deserialization or rendering failure.

<a id="schema-compatibility"></a>

## Schema compatibility

Style schema versioning and engine versioning are related but separate:

- schema version describes the YAML wire format
- engine version describes the Rust processor release
- generated schemas in `docs/schemas/` remain the committed validation artifacts

For policy details, see [`SCHEMA_VERSIONING.md`](../../reference/SCHEMA_VERSIONING.md).

<a id="fidelity-reports"></a>

## Fidelity reports

Use the generated reports when checking whether a style is production-ready:

- [`compat.html`](../../compat.html) for style-level fidelity and SQI status
- [`reports.html`](../../reports.html) for generated report entrypoints
- `node scripts/report-core.js > /tmp/core-report.json` for live JSON status
