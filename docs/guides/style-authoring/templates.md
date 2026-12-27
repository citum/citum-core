# Templates and Type Variants

<a id="template-components"></a>

## Template components

Templates are ordered component lists. Each component names the data it renders and optional formatting around that data.

```yaml
bibliography:
  template:
    - contributor: author
    - date: issued
      form: year
      wrap: parentheses
      prefix: " "
    - title: primary
      prefix: " "
    - title: parent-serial
      emph: true
      prefix: ". "
```

| Component     | Common use                                              |
|---------------|---------------------------------------------------------|
| `contributor` | author, editor, translator, and other contributor roles |
| `date`        | issued, accessed, original-date, and other date fields  |
| `title`       | primary title, parent title, collection title           |
| `number`      | volume, issue, pages, edition, citation number          |
| `term`        | localized labels such as page, volume, or editor        |
| `variable`    | direct field output such as publisher, DOI, URL         |

<a id="groups"></a>

## Groups and first-match fallback

`group:` wraps child components and renders them together, joined by its own `delimiter`. By default every non-suppressed child renders (`select: all`). Set `select: first` to render only the first child that produces non-empty output — the declarative way to say "try this, and if it's empty, try that" without a pair of opposite `render-when` conditions.

```yaml
# DOI if present, else URL
    - select: first
      group:
      - variable: doi
        prefix: "https://doi.org/"
      - variable: url
        prefix: " "
```

A candidate can be a bare term-only message, since each candidate is judged only on whether it produces output — no group-level "backed by real data" check applies in `select: first` mode:

```yaml
# Container genre if present, else the term "Episode"
    - select: first
      group:
      - variable: genre
        text-case: capitalize-first
      - message: term.episode
        text-case: capitalize-first
```

A `select: first` group needs at least two children and cannot also declare `delimiter`. See the [Style Guide's Groups and First-Match Fallback section](../../guides/style-author-guide.html#groups-and-first-match-fallback) for the full comparison with `render-when`, `substitute`, and `date-fallback`.

<a id="type-variants"></a>

## Type variants

Use `type-variants` when a reference type needs a different bibliography structure. Prefer small diff variants when the default template is mostly right.

```yaml
bibliography:
  template:
    - contributor: author
    - title: primary
    - variable: publisher
      prefix: ". "

  type-variants:
    article-journal:
      modify:
        - match:
            title: primary
          suffix: ". "
      add:
        - after:
            title: primary
          component:
            title: parent-serial
            emph: true
      remove:
        - match:
            variable: publisher
```

Selectors are partial component matches. `{ title: primary }` matches a primary title component even when that component also has affixes or emphasis.

<a id="citation-modes"></a>

## Citation modes

Use mode-specific citation blocks when narrative and parenthetical citations diverge.

```yaml
citation:
  non-integral:
    wrap: parentheses
    template:
      - contributor: author
        form: short
      - date: issued
        form: year
        prefix: ", "
  integral:
    delimiter: " "
    template:
      - contributor: author
        form: short
      - date: issued
        form: year
        wrap: parentheses
```

Note styles can also define `subsequent` and `ibid` templates for repeated citations.
