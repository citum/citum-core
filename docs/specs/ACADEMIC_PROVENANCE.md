# Academic provenance for published books

**Status:** Draft

**Version:** 1.0

**Date:** 2026-12-31

**Related:** [csl26-ifug](../../.beans/csl26-ifug--support-academic-provenance-for-published-monograp.md) · [Original publication relations](./ORIGINAL_PUBLICATION_RELATION_SUPPORT.md)

## Purpose

[Felix asks on the CSL forum](https://discourse.citationstyles.org/t/separate-fields-for-title-and-subtitle/2098/5)
how to record “[Zugl. Dissertation Goethe-Universität Frankfurt, 2024]”.
Here is one way his example might appear in a fictional bibliography entry.

> Müller, Hans. *Die deutsche Rechtsordnung. Eine historische Untersuchung*
> [Zugl. Dissertation Goethe-Universität Frankfurt, 2024]. Berlin: Beispielverlag, 2026.

The reader is citing a book published in 2026. The bracketed note says that
the same work was also a doctoral dissertation at Goethe University Frankfurt
in 2024. *Zugl.* abbreviates *zugleich* (“also”). German cataloguers call
this kind of note a *Hochschulschriftenvermerk*.

Can we record those facts once and let each style decide where, or whether,
to print them? **All YAML below is provisional.** Citum does not yet support
the proposed `thesis` property or style component.

## Questions for reviewers

Examples from published work or style guides would help, especially a full
entry paired with a citation to the same book.

1. Do you also print this information in a first footnote, a later note or
   an in-text citation? Where does it go in the bibliography?
2. Which kinds of academic work should we cover? Do you need the faculty,
   degree or city as well as the institution?
3. Which year do you give when submission, examination, acceptance and the
   award of the degree fall in different years?
4. How do you distinguish a book that also served as a dissertation from a
   substantially revised version? What wording do you use for each?
5. Would you prefer to link to a separate thesis record? When would you
   have enough information to create one?
6. Which other additions to a title need a general-purpose field? For a
   Festschrift, for example, what appears on the title page and what does
   the style add?

## Scope

This draft covers published monographs that also served as dissertations
or habilitation theses. When citing the thesis itself, continue to use a
record of type `thesis`. A book described only as *based on* a dissertation
does not by itself warrant the label *Zugl.*.

An actual subtitle stays in the title, even if it identifies a Festschrift
or names the person honoured. A style-supplied description of that occasion
is a separate question. This proposal leaves Festschrift metadata, general
title additions and the existing title structure unchanged.

## Design

### Record the academic details on the book

Add an optional `thesis` object to the book record. This excerpt contains
the fields relevant to the example.

```yaml
type: book
title:
  main: Die deutsche Rechtsordnung
  sub: Eine historische Untersuchung
issued: 2026
thesis:
  type: doctoral
  institution: Goethe-Universität Frankfurt
  place: Frankfurt am Main
  year: 2024
```

Use `thesis.type` to select the label, initially `doctoral` or `habilitation`.
Record the institution, its location and the academic year when known.
The place may differ from the publisher's city. Keep the year independent
of `issued`, even when only one date is available. The choice of academic
event for `year` is open for review.

### Let the style place the note

These are alternative renderings of the same data. The English example
assumes an English name is available for the institution. Otherwise keep
the supplied name.

| Context | Text contributed by the academic details |
| --- | --- |
| German bibliography | [Zugl. Dissertation Goethe-Universität Frankfurt, 2024] |
| Abbreviated German bibliography | (Zugl. Diss., Frankfurt am Main 2024) |
| English bibliography | [Originally a doctoral dissertation, Goethe University Frankfurt, 2024] |
| Short citation | Omitted |

In this proposed template excerpt the bibliography puts the note immediately
after the title, outside the title's italics. The short citation requests
only the author and short title.

```yaml
bibliography:
  template:
    - title: primary
      emph: true
    - thesis: [institution, year]
      form: long
      prefix: " ["
      suffix: "]"
citation:
  template:
    - contributor: author
      form: short
    - title: primary
      form: short
      prefix: ", "
```

The proposed `thesis` component selects the details to include. The locale
supplies the wording and punctuation within the note for each type and form.
For example, the long German doctoral form starts with *Zugl. Dissertation*.
For the abbreviated example a style could put this component at the end of
the entry, after the publication details.

```yaml
- thesis: [place, year]
  form: short
  prefix: " ("
  suffix: ")"
```

Omit missing details and their separators. With no year the first example
ends in *Frankfurt]*. With no thesis object, omit the entire component,
including its space and brackets. A style can also request it in a full note.

### Alternatives

We recommend the compact object because a cataloguer may have only the
printed note. A typed link to a thesis would be useful when it has its own
title, identifier or catalogue record. Citum's [`WorkRelation`](../../crates/citum-schema-data/src/reference/mod.rs)
can hold an embedded work or point to one by ID. We welcome examples where
that extra record would make data entry or reuse easier.

Using `original` would expose the academic year as an original publication
date. Putting the note in a subtitle would subject it to title casing and
formatting. A free-text `note` can reproduce one rendering today, but a
style cannot reliably extract the institution or change *Dissertation* to
*Diss.* while preserving unrelated notes.

## Implementation notes

Three precedents inform the proposal. They describe different practices.

- [German National Library, field 4204](https://wiki.dnb.de/spaces/ILTIS/pages/242291552/4204)
  separates the kind of academic work, institution and year. It gives
  priority to the examination year and lists alternatives when unavailable.
- [MARC 21, field 502](https://loc.gov/marc/bibliographic/bd502.html)
  records details of the thesis itself, including the year the degree was
  granted. MARC directs notes about a book based on a thesis, including
  revisions, to field 500. A conversion cannot assume every such note
  asserts that the two works are identical.
- [biblatex-juradiss, page 6](https://mirror.math.princeton.edu/pub/CTAN/macros/latex/contrib/biblatex-contrib/biblatex-juradiss/doc/biblatex-juradiss.pdf#page=6)
  uses `addendum` for the university and dissertation details in the
  bibliography. Its footnote cites the book without those details.

## Acceptance criteria

The following checks apply to a future implementation.

- [ ] The book retains both years. An author–date citation uses 2026.
- [ ] A style can request localized long and abbreviated labels for both
      doctoral dissertations and habilitation theses.
- [ ] The same record supports both German placements above, an English
      note and a short citation without the note.
- [ ] Omitting a place, institution, year or the entire object leaves no
      stray spaces, separators or empty brackets.
- [ ] Adding the object leaves title casing, sort order and short titles
      unchanged. Direct citations of a thesis continue to work as before.

## Changelog

- 2026-12-31 · v1.0 · Initial draft for community review.
