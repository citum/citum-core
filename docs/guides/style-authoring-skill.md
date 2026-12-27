# AI-Assisted Style Authoring

<a id="install"></a>

## Install the skill

The `citum/skills` package teaches Claude Code, Codex, and other `skills`-compatible agents how to author Citum YAML styles correctly. Install it with one command:

```bash
npx skills add citum/skills
```

Source and issue tracker: [github.com/citum/skills](https://github.com/citum/skills).

<a id="what-it-does"></a>

## What it does

Style authoring is a domain AI agents get wrong in a predictable way. Ask an agent to "create a Citum citation style" without guidance and it reaches for what it knows: CSL's macro system — `<macro>` elements, name lists, template references. None of that exists in Citum.

The skill addresses this by frontloading a **Structural Model** section that explains how Citum actually works:

- **Style-level inheritance** (`extends: apa-7th`): inherit an entire compiled-in base style and override only what differs.
- **Type-variant diffs**: within `bibliography.type-variants`, each entry is either a full component list or a structural diff — `modify`, `remove`, and `add` operations keyed by component selectors.

A selector like `match: {variable: doi}` targets a specific component in the parent template. Getting it wrong produces a silent error, which is why the skill also mandates a **Research Parent** phase: read the parent type's actual component list before writing any selector.

<a id="validation"></a>

## Validation workflow

Full CLI validation is available when `citum` is on your PATH. The skill treats `citum check --strict` as the first gate — fast schema validation that catches unknown fields before you spend time on rendering. Then `citum render refs` confirms the output looks correct.

The skill works without a local citum-core checkout: it fetches the published JSON Schema and reads example styles from GitHub. If you do have a local checkout, the skill reads the style engine's source directly for more precise field guidance — mainly useful for contributors working on the engine itself.

<a id="porting"></a>

## Porting from CSL

To convert an existing `.csl` file, just ask the agent — the skill handles the process. When `citum-migrate` is available, it uses the migrator to translate the CSL XML automatically, then validates and cleans up the result. Without the migrator it falls back to manual translation using the schema and existing styles as reference.

One of the more useful outcomes of migration is a *minimal* result. If your CSL style already maps to a format Citum knows — APA, Chicago, IEEE, and others — the skill can often produce a short list of overrides rather than a full style definition:

```bash
citum-migrate style.csl > style.yaml
citum check -s style.yaml --strict
```

<a id="getting-started"></a>

## Getting started

Install `citum` and `citum-migrate`:

```bash
curl -fsSL https://github.com/citum/citum-core/releases/latest/download/install.sh | CITUM_COMPONENTS=citum,citum-migrate sh
```

Then add the skill and try one of these prompts:

- *Create a Citum style for Chemical Communications — numeric, author initials, italic journal titles.*
- *Extend apa-7th: remove page numbers from chapter entries.*
- *Migrate ieee.csl to Citum and keep it minimal if it extends a known parent.*
- *Validate my style.yaml and explain any errors.*

ℹ️ **Writing styles by hand?** Start with the [Style Authoring guide](style-authoring/start.html) for a full walkthrough of the YAML format, templates, options, and validation.
