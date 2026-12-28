# Explicit personal name sort keys

**Status:** Active

**Version:** 1.0

**Date:** 2026-12-28

**Related:** Bean `csl26-q86e`, [Multilingual sorting](MULTILINGUAL_SORTING.md),
[Unicode bibliography sorting](UNICODE_BIBLIOGRAPHY_SORTING.md), and
[BibLaTeX sorting prior art](../architecture/PRIOR_ART.md#6-sorting-templates-biblatex)

## Purpose

Record a contributor as credited, even when the credit consists of a single
name. When a bibliography needs a different filing order, let the record
specify it independently of how the style displays the name.

## Scope

Extend native structured names and apply explicit keys consistently across
the existing bibliography sort fields and modes. Preserve the collation,
sort key order, and automatic transliteration policy of each style.
Per-name templates, automatic detection of naming conventions, generated
transliterations and BibLaTeX conversion changes are outside this proposal.

The first implementation covers name representation. Explicit key resolution
lands in the second implementation PR.

## Design

### Recording a name

Use `name` for an indivisible credit, including a mononym or an organization.
The existing literal form preserves the name in full and short citations
and retains its existing `short-name` rules. A literal credit can carry a
filing key inside the existing multilingual value of `name`.

```yaml
author:
  - name: Björk
```

A structured personal name must supply at least one of `given` or `family`.
If only one part is known or applicable, omit the other. Serialization
preserves the omission, and existing data with explicit empty strings
remains readable. Render a sole part in full, even in short citations and
styles that initialize given names. Sort by the available part.

```yaml
author:
  - family: Smith
```

### Choosing a filing key

Locale-aware collation handles accents in the original spelling. Use
`sort-as` when the intended filing order differs from the style's usual
order. This optional string gives the complete filing key for one
structured name without requiring a multilingual wrapper.

In a bibliography that normally files this author under Jónsdóttir,
the following key files her under Ásta.

```yaml
author:
  - given: Ásta
    family: Jónsdóttir
    sort-as: Ásta Jónsdóttir
```

### Prior art

BibLaTeX uses given-name filing for Icelandic names to illustrate how a
sorting template can build a key from a single contributor's name parts.
Biber allows an individual name to select that template in its extended name
format, which also supports specifying only the name parts that are present.
In Citum, the author supplies the filing string directly on the name.
[BibLaTeX manual, extended name format](https://ctan.csail.mit.edu/macros/latex/contrib/biblatex/doc/biblatex.pdf#page=80) ·
[BibLaTeX manual, name sorting templates](https://ctan.csail.mit.edu/macros/latex/contrib/biblatex/doc/biblatex.pdf#page=226) ·
[BibLaTeX manual, per-name options](https://ctan.csail.mit.edu/macros/latex/contrib/biblatex/doc/biblatex.pdf#page=345)

BibLaTeX's entry-level `sortname` can replace a whole list for sorting.
CSL distinguishes structured names requiring `family` from literal credits.
See [the comparison of name models](../architecture/PRIOR_ART.md#6-sorting-templates-biblatex).

### Resolving keys

Both `uniform` (the default) and `romanized` consult explicit keys on plain
names, multilingual names, titles, and name parts that already support a key.
Treat empty or whitespace-only keys as absent. When several keys apply, use
the whole multilingual name key first, then the whole key on its original
structured name, then the existing part-level rule. Apply this resolution
to each contributor after role selection, merging and substitution. Compare
successive contributors when earlier keys tie.

If no explicit key applies, `uniform` uses original text and `romanized`
can select a transliteration before falling back to original text. Styles
continue to use the declared collation and sort direction. The filing key
is internal to sorting. Display still uses the existing fields and display
modes. Exclude filing keys from contributor identity comparisons.

## Implementation notes

Reuse the engine's existing sort-text resolution for all supported keys.
Bibliography ordering and year-suffix ordering share the configured sort
policy, so exercise both. Existing data with explicit keys can change order
under `uniform` after an upgrade. Mention that behavior change in the
release notes. Regenerate the public bibliography schema and field
reference when the implementation lands.

## Acceptance criteria

- [x] Björk appears in full in long and short citations. A sole given or
  family name renders and sorts in full. Organization short forms still work.
- [x] The native reader and published schema reject a structured name
  missing both parts, including a record containing only `sort-as`.
- [ ] A plain name with a key round-trips in native bibliography data and the
  published schema describes the field.
- [ ] Given-only and family-only structured names round-trip with the other
  field omitted, with or without `sort-as`. Existing names with empty
  placeholders still load, as do organization and multilingual contributors.
- [ ] In default ordering, plain and multilingual names, organizations, and
  titles with explicit keys file by those keys. Unkeyed references retain
  their original-text ordering.
- [ ] In romanized ordering, explicit keys win over transliterations. A
  multilingual whole-name key wins over a conflicting key on its original
  name or family name.
- [ ] Sorting with and without the key produces the expected opposite order
  in representative data. The key remains absent from displayed output.
- [ ] Co-author ties, merged roles and substitute contributors respect
  filing keys while preserving contributor identity.
- [ ] Bibliography and year-suffix ordering both use the revised policy.

## Changelog

- 2026-12-27. Draft the native field and define explicit keys in default
  bibliography sorting.
- 2026-12-28. Specify one-part structured names and document the BibLaTeX
  precedent for filing by given name.
