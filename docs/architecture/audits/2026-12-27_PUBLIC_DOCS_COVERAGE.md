# Public documentation coverage

**Status:** Release-review inventory

**Version:** 1.0

**Date:** 2026-12-27

**Related:** Beans `csl26-e0av` and `csl26-0c5j`

Baseline is the v0.85.0 contract. Use the public page in each row when a release
changes the corresponding behavior. Update the example or limitation in the
guide and run it with the release candidate.

| Feature area | Public page | Baseline evidence and example |
| --- | --- | --- |
| Title and subtitle | [Bibliography data](https://docs.citum.org/guides/bibliography-data.html#structured-titles), [Style Options](https://docs.citum.org/guides/style-authoring/options.html#structured-titles) | `TITLE_TEXT_CASE.md`, title value tests, and `bib.json`. Render the same title with both locale and style delimiters. The guide records the `full` and multilingual structured-list limits. |
| Reference interchange and related works | [Bibliography data](https://docs.citum.org/guides/bibliography-data.html#import-and-export) | `citum convert refs --help`, import code, and generated mappings. Verify the representative title and relation fields after conversion. |
| Dates, multilingual titles, and terms | [Bibliography data](https://docs.citum.org/guides/bibliography-data.html#annotated-dates), [Locales](https://docs.citum.org/guides/style-authoring/locales.html#multilingual-references) | Engine date annotation and term-locale tests. Verify the annotation, translated display, romanized order, and localized month names. |
| Contributor roles and citation families | [Advanced Style Examples](https://docs.citum.org/guides/style-authoring/advanced-examples.html) | Engine cross-role, note-position and marker tests. Render an audiovisual credit, a repeated note, a numeric and alphabetic marker, a compound citation, and an APA personal communication. |
| Document workflows and editor integration | [CLI recipe](https://docs.citum.org/guides/integrations/scholar-cli.html), [JSON-RPC guide](https://docs.citum.org/guides/citation-and-server.html#editor-sessions) | CLI Markdown parser and server RPC handlers. Render a Markdown file and send the session JSONL example to one server process. Markdown front matter has no `nocite` path. |
| Library and binding installation | [Integrate](https://docs.citum.org/developer.html) | Check published artifacts and use the fixture for the affected binding. The Rust fixture repair is tracked by `csl26-qjwq`. |
| Publication and navigation | [Reference](https://docs.citum.org/reference.html), [Schemas](https://docs.citum.org/schemas/) | Build the Pages artifact in workflow order, check paths and fragments, and follow the live entry points after deployment. Deployment verification is tracked by `csl26-0c5j`. |
