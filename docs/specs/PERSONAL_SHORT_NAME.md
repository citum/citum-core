# Personal Short Name Specification

**Status:** Active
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

Author–year disambiguation checks the visible short names in each citation
mode and position. Given-name expansion uses the structured name, including
on later narrative mentions. When the style enables year suffixes, each
work receives a single suffix in bibliography order for any unresolved
collisions across citation forms. Same-author collapse, repeated-author
bibliography substitution, and narrative name memory identify people by
their structured names.

## Acceptance Criteria

- [x] Native references round-trip with and without a personal short name.
- [x] Ásta renders in short citations and files between Abel and Avery while
  the bibliography prints Ásta Kristjana Sveinsdóttir.
- [x] Two contributors citing as Ásta in the same year disambiguate according
  to the style and remain distinct in same-author collapse.
- [x] A substituted editor uses the same short-name rendering as an author.

## Changelog

- 2026-12-10: Specified and implemented native personal short names.
