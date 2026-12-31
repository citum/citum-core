# Academic provenance for published books

**Status:** Draft

**Date:** 2026-12-31

**Related:** [csl26-ifug](../../.beans/csl26-ifug--support-academic-provenance-for-published-monograp.md) · [Associative relationships and relational templates](./ASSOCIATIVE_RELATIONS.md) · [Original publication relations](./ORIGINAL_PUBLICATION_RELATION_SUPPORT.md)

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

The central question is what the note tells us about the book. Does it
record an academic qualification attached to this publication? Or does it
refer to a separate thesis that readers could look up and cite? Both cases
may occur. **The choice of data model is open.** All YAML below illustrates
possible designs for discussion.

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
5. Can you share a case where the thesis has its own title, catalogue
   entry or identifier, and one where the printed note is all you have?
   Would you ever cite both versions in the same document?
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

## Requirements

- Keep the book's publication date and city separate from the academic year
  and university location. Never fill in one from the other.
- Let someone record just the details printed in the book, even without a
  separate thesis title or identifier.
- Preserve the distinction between “also a dissertation” and “based on a
  dissertation”. A style needs that distinction to choose accurate wording.
- Let a style put the note after the title or at the end of the entry,
  abbreviate it, or omit it independently in citations and bibliographies.

These are alternative renderings of the same data. The English example
assumes an English name is available for the institution. Otherwise keep
the supplied name.

| Context | Text contributed by the academic details |
| --- | --- |
| German bibliography | [Zugl. Dissertation Goethe-Universität Frankfurt, 2024] |
| Abbreviated German bibliography | (Zugl. Diss., Frankfurt am Main 2024) |
| English bibliography | [Originally a doctoral dissertation, Goethe University Frankfurt, 2024] |
| Short citation | Omitted |

## Design

Each of the following alternatives records the Frankfurt example. The book
title and author are omitted for brevity. The examples use 2024 for the
academic year, leaving open which academic event it represents.

### A. Record an academic qualification on the book

```yaml
type: book
issued: 2026
academic:
  qualification: doctoral
  institution: Goethe-Universität Frankfurt
  place: Frankfurt am Main
  year: 2024
```

This fits a book whose only evidence is a printed note. It gives the year
and institution their own meanings. If the thesis also has its own title,
identifier or edition, this object offers no way to point to that record.

### B. Give the book a dedicated link to a thesis

```yaml
type: book
issued: 2026
thesis:
  type: thesis
  genre: phd-thesis
  publisher:
    name: Goethe-Universität Frankfurt
    place: Frankfurt am Main
  issued: 2024
```

Citum's [work relations](./GENERALIZED_RELATIONAL_CONTAINER_MODEL.md)
allow a short record inside another record, as above, or a reference by ID
such as `thesis: mueller2024`. A separate record can carry its own title
and be cited independently. The link names the kind of work but leaves
ambiguous whether the book reproduces or revises it.

### C. Name the relationship between the works

```yaml
type: book
issued: 2026
relations:
  also-submitted-as:
    type: thesis
    genre: phd-thesis
    publisher:
      name: Goethe-Universität Frankfurt
      place: Frankfurt am Main
    issued: 2024
```

Here the relationship supplies the reason for printing *Zugl.*. For a
reworked book, `based-on` could point to the very same thesis and call for
different wording. This approach asks the person entering the data to
choose a relationship. What evidence would justify that choice if the
publisher only mentions a dissertation in passing?

Both B and C reuse the institution and date fields found in [Citum thesis
records](../../examples/chicago-note-converted.yaml). If the university
published the thesis a year after the examination, its `issued` date alone
cannot express both dates. Such examples would help establish whether a
separate academic date is needed.

### How a style could use a related work

This provisional example uses C. Inside `relation`, the style reads the
thesis's details. Outside it, the style reads the book's. The bibliography
puts the note after the italicized title. The short citation omits it.

```yaml
bibliography:
  template:
    - title: primary
      emph: true
    - relation: also-submitted-as
      label: short
      template:
        - group:
            - variable: genre
            - variable: publisher
          delimiter: " "
        - date: issued
          form: year
      delimiter: ", "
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

Here `label: short` requests the German abbreviation *Zugl.* inside the
brackets. Omitting `label` leaves just the selected details. The genre
supplies *Dissertation* independently. For the abbreviated example a style
could request the short genre, use the university's city and move the group
to the end of the entry. Missing details leave no extra punctuation.

The same idea could let a style select the publisher and year of an
original edition with `relation: original`. B could use `relation: thesis`
if the meaning of that link were defined. A would need a way to format
the book's own academic fields. The [relational template proposal](./ASSOCIATIVE_RELATIONS.md#4-test-the-boundary-with-academic-provenance)
explains label selection. Reviewers can comment on the examples
without choosing a template syntax.

### Limits of existing fields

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
- [ ] A style omits *Zugl.* when the source says only “based on a thesis”.
- [ ] A style can request localized long and abbreviated labels for both
      doctoral dissertations and habilitation theses.
- [ ] The same record supports both German placements above, an English
      note and a short citation without the note.
- [ ] Omitting a place, institution, year or the entire note leaves no
      stray spaces, separators or empty brackets.
- [ ] Adding academic details leaves title casing, sort order and short titles
      unchanged. Direct citations of a thesis continue to work as before.

## Changelog

- 2026-12-31 · Opened the choice of data model and compared three alternatives.
- 2026-12-31 · Initial draft for community review.
