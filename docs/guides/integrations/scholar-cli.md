# Format a Markdown or Djot document on the command line

You have a manuscript with `[@key]` citations and a bibliography. You want HTML, LaTeX, Typst, or PDF out. This is the same workflow you might know from Pandoc, with a different engine doing the citation work.

## 1. Install

```
cargo install citum
```

Pre-built binaries are also available from GitHub releases.

## 2. Render to HTML

Two ingredients: the manuscript and a bibliography. The bibliography can be CSL-JSON, Citum YAML/JSON, BibLaTeX, or RIS — Citum auto-detects from the extension.

**Using Djot?** Djot is Citum’s native format — no `-I` flag needed, and it supports rich inline markup in reference fields. → [Try the Djot format](djot.html)

Manuscript (Markdown, Pandoc citation syntax)

```
# A short paper

Parenthetical citation: [@kuhn1962].

Integral (Pandoc-style narrative): @smith2010 [p. 10] argues the point.

Author suppressed: [-@watson1953, p. 737].

Multi-cite: [@kuhn1962; @watson1953, ch. 2].
```

Render

```
citum render doc examples/manuscript.md \
  -I markdown \
  -b examples/references.json \
  -s apa-7th \
  -f html \
  -o paper.html
```

Drop `-I markdown` if you use Djot (the default). In Djot the integral form is `[+@key]` instead of bare `@key`.

<a id="bibliography-only"></a>

## Include a work in the bibliography only

Use `nocite` in a [JSON-RPC session](../citation-and-server.html#editor-sessions) or a `format_document` API request. For example, `"nocite": ["kuhn"]` includes the reference with ID `kuhn` without inserting an in-text citation. Citum's Markdown CLI path does not read Pandoc's `nocite` front matter.

For a standalone bibliography of a selected reading list, run the command below. This writes the bibliography separately from the manuscript.

```
citum render refs -b examples/references.json -s apa-7th -m bib -k kuhn1962,watson1953
```

## 3. Other output formats

```
# LaTeX
citum render doc examples/manuscript.md -I markdown -b examples/references.json -s apa-7th -f latex -o paper.tex

# Typst
citum render doc examples/manuscript.md -I markdown -b examples/references.json -s apa-7th -f typst -o paper.typ

# PDF (compile Typst output; requires the typst CLI on PATH)
typst compile paper.typ paper.pdf
```

## 4. Coming from BibTeX or CSL-JSON

Convert an existing bibliography to native YAML when you want to inspect the imported fields or use it with `render refs`. See [import and export](../bibliography-data.html#import-and-export) for field mappings and round-trip limits.

```
# BibLaTeX -> Citum YAML
citum convert refs thesis.bib -o refs.yaml

# CSL-JSON array -> Citum YAML
citum convert refs legacy.json --from csl-json -o refs.yaml
```

## Reproduce this recipe

The exact fixture used to verify these commands lives in [examples/](https://github.com/citum/citum-core/tree/main/examples) in the repo root: `manuscript.md`, `manuscript.djot`, and `references.json`. Run any of the commands above from the repo root.

Need to wire this into a build pipeline? See [Add citations to your static-site or docs build](static-site.html). Need live formatting from an editor or plugin? See [Use Citum as a long-lived process](editor-plugin.html).
