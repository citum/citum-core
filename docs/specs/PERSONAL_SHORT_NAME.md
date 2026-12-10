# Personal Short Name Specification

**Status:** Draft
**Version:** 1.0
**Date:** 2026-12-10
**Related:** csl26-8jfa · [Contributor Short-Name](SHORT_NAME.md) · [Multilingual Sorting](MULTILINGUAL_SORTING.md)

## Purpose

A personal contributor can supply a citation name independently of their full
name and bibliography filing key. For example, Ásta Kristjana Sveinsdóttir
can appear as Ásta in an author–date citation.

## Scope

This specification covers native Citum references, citation rendering, and
author–year disambiguation. BibLaTeX import of alternate name lists and a
bracketed bibliography display are follow-up work.

## Design

A structured name accepts an optional `short-name` string. A multilingual
contributor uses the value on the selected name variant.

```yaml
author:
  original:
    given: Ásta Kristjana
    family: Sveinsdóttir
    short-name: Ásta
  lang: is
  sort-as: Asta
```

Citation components with effective `form: short` use the supplied name in
parenthetical and narrative citations. An empty or whitespace-only value
falls back to the standard short form. Long citations and bibliography
entries use the structured name. The existing bibliography sort policy can
use `sort-as` with `options.sorting.multilingual: romanized`.

Author–year disambiguation compares the visible short names and applies the
style's existing strategy. Given-name expansion uses the structured name.
The bibliography order determines year suffixes when the style enables
them and names still collide. Same-author collapse and narrative name memory
continue to identify contributors by their existing keys.

## Acceptance Criteria

- [ ] Native references round-trip with and without a personal short name.
- [ ] Ásta renders in short citations and files between Abel and Avery while
  the bibliography prints Ásta Kristjana Sveinsdóttir.
- [ ] Two contributors citing as Ásta in the same year disambiguate according
  to the style and remain distinct in same-author collapse.
- [ ] A substituted editor uses the same short-name rendering as an author.

## Changelog

- 2026-12-10: Initial draft.
