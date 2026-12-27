# Authoring bibliography data

Citum's native bibliography format is YAML or JSON built around a top-level
`references` list. The published
[`bib.json`](https://docs.citum.org/schemas/bib.json) schema supplies editor
completion and validation. This guide explains the choices that the schema
cannot make for you.

For exhaustive lookup, use the
[data-model field reference](../reference/generated/DATA_MODEL_FIELDS.md).
The [native-format examples](../reference/NATIVE_FORMAT.md) provide one
test-backed example for each reference class, and the
[data-model overview](../reference/DATA_MODEL.md) explains the underlying
design.

## Start with a complete bibliography

Add the schema comment at the top of a YAML file when your editor supports
YAML language-server schemas:

```yaml
# yaml-language-server: $schema=https://docs.citum.org/schemas/bib.json
references:
  - id: kuhn1962
    class: monograph
    type: book
    title: The Structure of Scientific Revolutions
    author:
      - family: Kuhn
        given: Thomas S.
    issued: "1962"
    publisher:
      name: University of Chicago Press
      place: Chicago
    isbn: "9780226458113"
```

Every reference needs a `class`. Most structural classes also need a `type`.
For example, books and reports use `class: monograph`, while journal articles
use `class: serial-component`. The field reference lists the allowed types for
each class.

Quote year-only dates and identifiers in YAML. Without quotes, a YAML parser
may treat them as numbers instead of text. Citum dates use EDTF strings, from a
year such as `"1962"` through a full date such as `"2026-10-27"`.

<a id="structured-titles"></a>

## Main titles and subtitles

Use `title.main` for the main title and `title.sub` for one subtitle or
an ordered list of subtitles. Keep the joining punctuation in the style
or locale so the same record can serve publishers that use different
separators. Save this example as `titles.yaml`.

```yaml
# yaml-language-server: $schema=https://docs.citum.org/schemas/bib.json
references:
  - id: rivers
    class: monograph
    type: book
    title:
      main: Mapping Rivers
      sub: A Field Guide
    language: en
    issued: "2024"
  - id: wetlands
    class: monograph
    type: book
    title:
      main: Mapping Wetlands
      sub:
        - Methods for Fieldwork
        - Notes on Sources
    language: en
    issued: "2025"
  - id: flat
    class: monograph
    type: book
    title: "Mapping Rivers: A Field Guide"
    language: en
    issued: "2024"
```

A string title keeps its embedded separator. Citum can still apply text
casing to the string. BibLaTeX import combines separate `title` and
`subtitle` fields. CSL-JSON import can infer a split when a colon is present
and the supplied short title matches or occurs in the pre-colon text. Check
the converted record before relying on subtitle-aware formatting.

The schema also accepts `title.full` on a structured title and a list of
language-tagged structured titles. In v0.85.0 the title renderer assembles
`main` and `sub` even when `full` is supplied, and the multilingual list
renders placeholder text. Use the structured mapping above for subtitles
and a title object with `original` for multilingual display.

[Render these titles with different separators](style-authoring/options.html#structured-titles).

## Names and contributor roles

Use `author`, `editor`, and `translator` for the common roles. Each accepts a
structured personal name or an organization name. Use `contributors` when the
role is more specific, such as `introduction-author`, `director`, or
`performer`.

The following editor-only book also records a DOI. A DOI should contain the
identifier itself, not a `https://doi.org/` prefix.

```yaml
# yaml-language-server: $schema=https://docs.citum.org/schemas/bib.json
references:
  - id: wilke2017
    class: monograph
    type: book
    title:
      main: Readings in the Anthropocene
      sub: The Environmental Humanities, German Studies, and Beyond
    editor:
      - family: Wilke
        given: Sabine
      - family: Johnstone
        given: Japhet
    issued: "2017"
    publisher:
      name: Bloomsbury
      place: New York
    doi: 10.5040/9781501307782
```

Styles decide how a contributor role is labeled and where it appears. The data
records the person's role; it does not hard-code wording such as `ed. by` or
`intro. by`.

### Short names in citations

Use `short-name` on a structured personal name when a citation should use a
name such as Ásta. Keep the full name in `given` and `family`. For a
multilingual name, put `short-name` on the variant that uses it.

```yaml
references:
  - id: asta
    class: monograph
    type: book
    author:
      original:
        given: Ásta Kristjana
        family: Sveinsdóttir
        short-name: Ásta
      lang: is
      sort-as: Asta
    issued: "2012"
```

A citation that uses `form: short` can render `(Ásta 2012)` for a work issued
in 2012. A bibliography that uses full, given-first names prints
`Ásta Kristjana Sveinsdóttir`. To file this entry under A, use
`options.sorting.multilingual: romanized` in the style so Citum reads the
`sort-as` key. [Personal short names](../specs/PERSONAL_SHORT_NAME.md)

## Related works

`container`, `original`, `reviewed`, and `event` are work relations. A relation
can be either:

- the `id` of another reference in the same bibliography; or
- an embedded reference object with its own `class` and fields.

Use an ID when the related work should also exist as a standalone bibliography
entry. Embedding is convenient when the related work only supplies context for
the reference being cited.

This reprint embeds its original publication. The current edition keeps its
own `issued`, `publisher`, and `edition`; the first publication belongs under
`original`.

```yaml
# yaml-language-server: $schema=https://docs.citum.org/schemas/bib.json
references:
  - id: peary1985
    class: monograph
    type: book
    title: The North Pole
    author:
      - family: Peary
        given: Robert E.
    contributors:
      - roles: [introduction-author]
        contributor:
          family: Roosevelt
          given: Theodore
    issued: "1985"
    edition: facsimile repr.
    publisher:
      name: Time Life
      place: New York
    original:
      class: monograph
      type: book
      issued: "1910"
      publisher:
        name: Frederick A. Stokes
        place: New York
```

This article refers to a serial by ID instead of embedding it:

```yaml
# yaml-language-server: $schema=https://docs.citum.org/schemas/bib.json
references:
  - id: nature-journal
    class: serial
    type: academic-journal
    title: Nature
    issn: "0028-0836"
  - id: watson1953
    class: serial-component
    type: article
    title: "Molecular Structure of Nucleic Acids"
    author:
      - family: Watson
        given: James D.
      - family: Crick
        given: Francis H. C.
    issued: "1953-04-25"
    pages: "737-738"
    container: nature-journal
```

The same two forms apply to `reviewed`, for the work discussed by a review,
and `event`, for an associated conference, performance, or other event. The
available relation fields depend on the reference class; consult the field
reference before adding one.

<a id="annotated-dates"></a>

## Calendar date annotations

Use an EDTF `value` for the date and put source-calendar wording in
`note`. Citum uses `value` for sorting and disambiguation. The `note` is
text supplied by the bibliography author. Save this example as `dates.yaml`.

```yaml
references:
  - id: almanac
    class: monograph
    type: book
    title: City Almanac
    issued:
      value: "1947"
      note: "民國三十六年"
```

A style can print the note after the formatted date with
[`dates.note-wrap`](style-authoring/options.html#calendar-date-annotations).

<a id="multilingual-titles"></a>

## Multilingual titles

Record the original text and tag its language. Use BCP 47 tags to identify
transliterations and translations. Each alternative carries its own text.
Save this example as `multilingual.yaml`.

```yaml
references:
  - id: snow
    class: monograph
    type: book
    language: ja
    title:
      original: 雪国
      lang: ja
      transliterations:
        ja-Latn: Yukiguni
      translations:
        en: Snow Country
    author:
      - original:
          family: 川端
          given: 康成
        lang: ja
        sort-as: Kawabata
    issued: "1948-01-15"
  - id: berlin
    class: monograph
    type: book
    language: de
    title: Berliner Mauer
    author: {family: Lehmann, given: Anna}
    issued: "1990-01-15"
```

`sort-as` on a multilingual contributor gives a hidden sort key when the
style uses romanized sorting. Put the contributor's name parts under
`original` to use this shape. Title display, bibliography order, and the language of
labels are controlled independently. See the
[multilingual style example](style-authoring/locales.html#multilingual-references).

<a id="import-and-export"></a>

## Import and export references

Use `citum convert refs input.bib -o references.yaml` to inspect a native
copy of an imported bibliography. The file formats carry different metadata.

| Format | Import | Export from Citum |
| --- | --- | --- |
| Citum YAML, JSON, CBOR | Reads native models, including structured titles, annotated dates, explicit roles, and work relations. | Use these formats to preserve those structures. |
| BibLaTeX (`.bib`) | Combines explicit `title` and `subtitle`. See the [field mapping](../reference/BIBLATEX_MAPPING.md) for the other fields read. | Writes a flattened `title`, author, year, and DOI where available. Entries are emitted as article, incollection, or book. |
| CSL-JSON | Uses the [type mapping](../reference/generated/CSL_JSON_MAPPING.md) and the title-splitting rule above. | Writes a flattened `title` and year-only `issued`. A chapter or journal article can carry a `container-title` string. Check the output before round-tripping richer relations or contributor roles. |
| RIS (`.ris`) | Reads tags such as `TI` for title, `AU` for author, `PY` for year, and `DO` for DOI. | Writes those fields where available. `TI` contains a flattened title and `PY` contains the year. |

For supported input and output formats, run `citum convert refs --help`.
A CSL XML style is a separate input. Use the
[style migration workflow](style-authoring-skill.html) for its formatting
rules.

## Validate, then render

Validate a native bibliography before rendering it:

```console
citum check --bibliography references.yaml
```

Schema validation answers whether the file has a supported data shape. It does
not guarantee that every style renders every valid field. Styles choose which
fields apply to each reference type. If a valid field is missing from rendered
output, check another style or a minimal fixture before reporting the problem;
the result may expose a style coverage gap rather than an input error.

When reporting an output problem, include the style name, a minimal valid
bibliography, the expected output, and the actual output. That information
separates data-model questions from style behavior quickly.
