# Options, Sorting, and Document Inputs

<a id="global-options"></a>

## Global options

Global options apply across citation and bibliography rendering unless a section or component overrides them.

```yaml
options:
  processing: author-date
  contributors: apa
  dates: long
```

| Option family  | Controls                                       |
|----------------|------------------------------------------------|
| `processing`   | author-date, numeric, note, or label behavior  |
| `contributors` | name order, initials, conjunctions, shortening |
| `dates`        | long, short, numeric, or ISO date rendering    |
| `titles`       | title casing and title form behavior           |

<a id="range-and-number-formatting"></a>

## Range and number formatting

`options.range-format` controls how a closed numeric range abbreviates its second number (`112–118` → `112–18`). It's the style-wide default for the bibliography page count and, unless a locator kind opts out, every citation locator kind too — a page locator and a chapter locator both inherit it.

```yaml
options:
  range-format: chicago16
  locators:
    kinds:
      chapter:
        range-format: expanded   # opt this one kind out
```

| Value                   | 112–118 becomes                        |
|-------------------------|----------------------------------------|
| `expanded` (default)    | 112–118                                |
| `minimal`               | 112–8                                  |
| `minimal-two`           | 112–18                                 |
| `chicago` / `chicago16` | 112–18 (Chicago Manual of Style rules) |

Citation-number ranges (`[1–3]` in a numeric style) and compound sub-entry / same-author-suffix letter ranges (`1a–c`, `2020a–c`) don't inherit `options.range-format` — they're list positions and disambiguation letters, not prose page numbers, so citeproc-js and Citum both treat them as their own kind of thing. Citation numbers default to `expanded` independently; opt them into abbreviation with their own key:

```yaml
options:
  range-format: chicago
  citation-numbers:
    range-format: expanded   # stays its own default
```

The join character is separate from the abbreviation rule. `options.range-delimiter` overrides the locale delimiter for page and locator ranges. American Medical Association, for example, uses a hyphen. Citation-number, compound sub-label, and same-author suffix ranges use `options.identifier-range-delimiter`. Its default is an en dash and remains independent of the page/locator delimiter.

```yaml
options:
  range-delimiter: "-"                 # pages and locators
  identifier-range-delimiter: "~"      # [1~3], 1a~c, 2020a~c
```

Migration note: the former top-level keys `page-range-format` and `page-range-delimiter` are now `range-format` and `range-delimiter`. Update authored styles before loading them with this schema version.

<a id="structured-titles"></a>

## Punctuate and case structured titles

`primary-delimiter` joins the main title to the subtitle group. `subtitle-delimiter` joins successive subtitles. Set either under `options.titles.<category>`, using `monograph` for these books. Each missing delimiter falls back to the locale's `grammar-options`, where the keys are `title-subtitle-delimiter` and `subtitle-delimiter`. The English defaults are a colon and semicolon, each followed by a space.

Save this style as `title-style.yaml` and use [the title bibliography](../bibliography-data.html#structured-titles).

```yaml schema:style
info:
  id: title-example
  title: Title Example
  default-locale: en-US
options:
  processing: author-date
  titles:
    monograph:
      primary-delimiter: ". "
      subtitle-delimiter: " / "
      text-case: sentence-apa
citation:
  template:
    - title: primary
      form: short
bibliography:
  template:
    - title: primary
```

```
citum render refs -b titles.yaml -s title-style.yaml -m bib --show-keys
```

```
[rivers] Mapping rivers. A field guide
[flat] Mapping rivers: a field guide
[wetlands] Mapping wetlands. Methods for fieldwork / Notes on sources
```

Remove both delimiter settings to get `Mapping wetlands: Methods for fieldwork; Notes on sources`. Use `" — "` for `primary-delimiter` to join the same parts with a dash.

`sentence-apa` capitalizes the first word of each English subtitle. `sentence-nlm` lowercases the subtitles, yielding `Mapping rivers. a field guide` with the period setting above. The citation's `form: short` selects the main title `Mapping rivers`.

<a id="calendar-date-annotations"></a>

## Display a calendar date annotation

With the [annotated bibliography](../bibliography-data.html#annotated-dates), this complete style prints `1947(民國三十六年)`. Without `note-wrap`, its date output is `1947`. Save this as `date-style.yaml` and run `citum render refs -b dates.yaml -s date-style.yaml -m bib`.

```yaml schema:style
info:
  id: date-note-example
  title: Date Note Example
  default-locale: en-US
options:
  processing: author-date
citation:
  template:
    - date: issued
      form: year
bibliography:
  options:
    dates:
      note-wrap: parentheses
  template:
    - date: issued
      form: year
```

<a id="locator-rendering"></a>

## Locator rendering

`options.locators` controls locator labels beyond range formatting: label form, casing, trailing periods, and the delimiter attaching a locator to its preceding sibling. Use a bare preset, a preset with overrides, or an explicit block.

| Preset | Behavior |
|----|----|
| `note` | Bare page numbers; short labels for other kinds |
| `author-date` | Short labels for all kinds |
| `numeric` | Same as `author-date`, plus strips trailing periods (Vancouver-family convention) |

```yaml
# APA §8.13: page/paragraph abbreviate, every other kind gets a long label
options:
  locators:
    default-label-form: long
    label-case: capitalize-first
    kinds:
      page: { label-form: short, label-case: as-is }
      paragraph: { label-form: short, label-case: as-is }
```

`label-case: as-is` on a kind opts that kind out of a config-level `label-case`. `attach` overrides the delimiter joining a top-level locator to its preceding sibling — MLA uses it to render `(Smith 42)` with no comma:

```yaml
options:
  locators:
    preset: note
    kinds:
      page: { attach: " " }
      line: { attach: " " }
```

See the [Style Guide's Locators section](../../guides/style-author-guide.html#locators) for the full preset table and precedence rules.

<a id="component-rendering-options"></a>

## Component rendering options

Use component options for punctuation, wrapping, and emphasis.

```yaml
- title: parent-serial
  prefix: ". "
  emph: true

- number: pages
  prefix: ", "
  label-form: short
```

⚠️ **Do not hardcode localized labels** Avoid `prefix: "pp. "` or `prefix: "In: "`. Use `term` components or label options so locale files own language-specific text.

<a id="options-inheritance"></a>

## Options inheritance

More local options override broader options:

1.  component-level options
2.  citation or bibliography section options
3.  global options

```yaml
options:
  contributors: apa

citation:
  options:
    contributors:
      shorten: { min: 3, use-first: 1 }
```

<a id="bibliography-sort-and-groups"></a>

## Bibliography sort and groups

```yaml
bibliography:
  sort: author-date-title
  groups:
    - id: primary
      heading:
        localized:
          en-US: "Primary Sources"
      selector:
        type: legal-case
```

<a id="online-access"></a>

## Online access designator

`bibliography.options.online-access` is a bibliography-scoped bundle for the Vancouver/NLM style family: an `[Internet]`-style marker bracketed onto a title, plus a `[cited …]`-style access-date bracket — both fire only when the reference has a URL.

```yaml
bibliography:
  options:
    online-access:
      medium-marker: { message: term.internet }
      cited-date-label: { message: term.cited }
      cited-date-form: year-month-abbr-day
```

⚠️ **Engine-injected, not a template component** Both fields are resolved directly from `bibliography.options`. Do not also author a template component to reproduce the marker or date bracket.

Both fields are independently optional, and there is no per-type exclusion — see the [Style Guide's Online Access Designator section](../../guides/style-author-guide.html#online-access-designator) for the Springer limitation and workaround.

<a id="document-level-abbreviation-maps"></a>

## Document-level abbreviation maps

Abbreviation maps belong to the document input, not the style. They replace full rendered strings after value extraction and before output assembly.

```yaml
abbreviation-map:
  Estates Gazette: EG
  "Lloyd's Law Reports": "Lloyd's Rep"
  "World Health Organization": WHO
```
