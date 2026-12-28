# Locale Messages

<a id="messages-block"></a>

## The `messages` block

Locale files own language. Style templates express structure; locale files supply the words, inflections, and phrase order via a top-level `messages` block. Enable the message system with two header fields:

```yaml
locale-schema-version: "2"
locale: en-US
evaluation:
  message-syntax: mf2
messages:
  term.and: "and"
  term.et-al: "et al."
```

<a id="message-id-namespaces"></a>

## Message ID namespaces

All message IDs follow a dot-namespaced convention:

- `term.*` — localized labels and abbreviations (page markers, connectors)
- `role.*` — contributor role phrases, both label and verb forms
- `pattern.*` — compositional phrase templates; the locale controls word order and glue

<a id="plain-strings"></a>

## Plain strings and variable substitution

Most messages are plain strings. Use `{$variable}` to splice in a rendered value supplied by the engine.

```yaml
messages:
  term.and: "and"
  term.et-al: "et al."
  pattern.accessed-date: "accessed {$date}"
  pattern.in-container: "in {$container}"
  pattern.retrieved-from: "retrieved from {$url}"
```

<a id="plural-dispatch"></a>

## Plural dispatch

Use `.match {$count :plural}` to select between singular and plural forms. `when one` matches a count of one; `when *` is the catch-all.

```yaml
term.page-label: |
  .match {$count :plural}
  when one {p.}
  when * {pp.}

term.chapter-label: |
  .match {$count :plural}
  when one {chap.}
  when * {chaps.}
```

<a id="gender-aware-role-labels"></a>

## Gender-aware role labels

Use `.match {$gender :select}` for gender agreement. Combine with `{$count :plural}` when both dimensions matter. The `$gender` argument comes from contributor gender metadata on the reference; `when *` is the neutral fallback.

```yaml
# verb form — gender only
role.editor.verb: |
  .match {$gender :select}
  when masculine {editado por}
  when feminine {editada por}
  when * {editado por}

# role label — gender × count
role.editor.label-long: |
  .match {$gender :select} {$count :plural}
  when masculine one {editor}
  when masculine * {editores}
  when feminine one {editora}
  when feminine * {editoras}
  when * * {equipo editorial}
```

A `gender:` field on the contributor entry feeds the `$gender` selector. Mixed-gender groups receive the `when *` form; Citum does not silently choose a masculine-specific label for a mixed group.

<a id="compositional-patterns"></a>

## Compositional patterns

`pattern.*` messages assemble pre-rendered values into natural-language phrases. The engine fills the named variables; the locale controls word order and connecting words. This is where languages differ most — date component order, prepositions, postpositions.

```yaml
# English — month first
pattern.date-full: "{$month} {$day}, {$year}"

# Spanish — day first
pattern.date-full: "{$day} de {$month} de {$year}"

# Page range
pattern.page-range: "{$start}–{$end}"
```

ℹ️ **Current plural scope** MF2 select dispatch (`:select`) is fully supported, including gendered verb forms. Plural dispatch (`:plural`) currently recognises `one` and `*` (catch-all) — sufficient for most Western-European languages. Full CLDR plural categories (`zero`, `two`, `few`, `many`) are planned pending ICU4X stabilisation.

<a id="multilingual-references"></a>

## Display and sort multilingual references

With [the Japanese title record](../bibliography-data.html#multilingual-titles), this style displays `Snow Country` in an English bibliography. Save it as `multilingual-style.yaml`. Set `title-mode: transliterated` to display `Yukiguni`, or `title-mode: primary` to display `雪国`.

```yaml schema:style
info:
  id: multilingual-example
  title: Multilingual Example
  default-locale: en-US
options:
  processing: author-date
  multilingual:
    title-mode: translated
  sorting:
    multilingual: romanized
citation:
  template:
    - title: primary
bibliography:
  options:
    multilingual:
      term-locale: item
  sort:
    template:
      - key: author
  template:
    - title: primary
    - date: issued
      form: month
      prefix: ", "
```

```
citum render refs -b multilingual.yaml -s multilingual-style.yaml -m bib --show-keys
```

```
[snow] Snow Country, 1月
[berlin] Berliner Mauer, Januar
```

Default and romanized sorting both read the contributor's `sort-as` key `Kawabata`, which places this entry before `Lehmann`. To group by script, set `bibliography.options.sort-partitioning` to `{ by: script, mode: sort-and-sections }` and configure `order` and `headings` for the scripts in your bibliography. The original script determines the partition. Filing keys order entries within it. Use `by: language` to group by the declared item language.

`term-locale: item` uses the item's language for words such as contributor labels and month names when a matching locale is available. Style typography such as quotation marks stays with `en-US`. Here, the translated title appears beside a Japanese month name, while the German item uses `Januar`. See the [term locale rules](../../specs/PER_ITEM_TERM_LOCALE.md) for fallbacks and per-locale bibliography branches.
