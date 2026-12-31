# Associative relationships and relational templates

**Status:** Draft

**Date:** 2026-12-31

**Related:** [csl26-km38](../../.beans/csl26-km38--generalized-associative-relationships-and-relation.md) · [Academic provenance discussion](https://github.com/citum/citum-core/pull/1361) · [Relational container model](./GENERALIZED_RELATIONAL_CONTAINER_MODEL.md) · [Original publication support](./ORIGINAL_PUBLICATION_RELATION_SUPPORT.md)

## Purpose

A style can print the publisher and year of an original edition. What if
it also needs the original editor? A review may discuss three books. How
can a style print the author and title of each, in order, without mixing
up the authors and titles?

This draft proposes one way to render fields from a related work. It also
asks a separate question about how to record the relationship. **We can
try the rendering proposal with existing data before deciding whether to
add a new data structure.** All new syntax below is provisional.

## Scope

An *associative relationship* links works that have independent metadata.
A review has its own author and date even when the reviewed book has both.
Only the existing `container` hierarchy supports inheritance. Never fill a
missing field on the citing record from an associative target.

This draft covers explicit links, lookup and rendering in citations and
bibliographies. It leaves automatic discovery of links, reverse links,
bibliography expansion and changes to sorting or disambiguation out of scope.

## Design

### 1. Render a related work with familiar components

[MHRA notes](../../styles/mhra-notes.yaml) currently uses
`variable: original-publisher` and `date: original-published` together.
Consider this illustrative record.

```yaml
type: book
issued: 2026
publisher:
  name: Linden
original:
  type: book
  issued: 1984
  publisher:
    name: Eiche
```

A style could express the two publication statements with the same fields.

```yaml
- group:
    - relation: original
      template:
        - variable: publisher
        - date: issued
          form: year
      delimiter: ", "
    - group:
        - variable: publisher
        - date: issued
          form: year
      delimiter: ", "
  delimiter: "; "
```

The result is **Eiche, 1984; Linden, 2026**. The first pair uses the
original edition. The second uses the cited book again. Adding the original
editor would take one ordinary contributor component inside the template.

The proposed `relation` component selects a named link on the current record.
For each target, evaluate the nested template against that target, including
field conditions, contributor roles, title forms and dates. A nested relation
starts from that same target. Restore the previous record on exit, including
when the template produces nothing.

Keep the surrounding citation or bibliography context and style settings.
Apply the usual item-language rules to the target's text. The target gets
no new citation number, bibliography entry or citation history. Reading a
related work never counts as citing it.

### 2. Keep fields from each target together

A review of two books makes the difference between two delimiters visible.
Suppose the first book has the title *Rivers* and year 2018, and the second
has the title *Coasts* and year 2021.

```yaml
- relation: reviewed
  template:
    - title: primary
    - date: issued
      form: year
  delimiter: ", "
  target-delimiter: "; "
  prefix: "["
  suffix: "]"
```

The result is **[Rivers, 2018; Coasts, 2021]**. The inner delimiter joins
fields of one work. The target delimiter joins the nonempty results in
input order. Apply the outer affixes once. If only the second year is
missing, print **[Rivers, 2018; Coasts]**. If no target contributes text,
omit the entire component. This example requires a way to supply multiple
targets, an open data question below.

### 3. Decide how to name and store links

Citum's [`WorkRelation`](../../crates/citum-schema-data/src/reference/mod.rs)
already represents either an embedded record or an ID. The field holding
it supplies the meaning. The following alternatives concern that meaning
and the number of targets.

| Option | Example | Tradeoff |
| --- | --- | --- |
| Keep dedicated fields | `reviewed: rivers` | Clear per-record validation. Each new role or repeatable field needs a schema change. |
| Use a controlled mapping | `relations: {reviewed: [rivers, coasts]}` | Groups targets by role. Order across different roles and details about individual links are harder to express. |
| Use a list of typed links | `relations: [{type: reviewed, work: rivers}]` | Preserves order across roles and leaves room for metadata on a link. Each entry repeats the role. |

Start with dedicated fields for the rendering experiment. If repeated
targets are the only new requirement, allowing a list on `reviewed` may
suffice. If many roles recur across record types, consider the mapping.
Prefer the list if examples require ordering across roles or unique details
on each link. The three encodings are alternatives. Only one would be needed.

For a mapping, this is how a review could name two independently stored
records, using their IDs.

```yaml
relations:
  reviewed:
    - rivers
    - coasts
```

Use a controlled set of names shared by data and styles. Start with
`original` and `reviewed` for the experiment. Keep existing meanings intact.
An original publication date alone cannot establish whether the current
book is a translation, revision or reprint. If a future mapping coexists
with dedicated fields, reject conflicting declarations of the same role
rather than silently combining them. Keep `container` outside this set.

### 4. Test the boundary with academic provenance

The [academic provenance draft](https://github.com/citum/citum-core/pull/1361)
asks whether a book also served as a dissertation or was based on an
earlier thesis. Both could point to the same thesis. Only the first
relationship would justify the German label *Zugl.* (“also”).

```yaml
relations:
  also-submitted-as: mueller2024
```

Here `also-submitted-as` and `based-on` are candidate names. A dedicated
`thesis` field would need a way to distinguish those meanings if it covers
both. If the book simply records an academic qualification, there may be
no second work to link. That case could use metadata on the book.

By default a relation prints only the selected fields. A style can request
a localized relationship label with `label: short` or `label: long`.
For example, `label: short` on `relation: also-submitted-as` selects
*Zugl.* in German. The target's genre supplies *Dissertation*.
Print the label once before the first nonempty result, inside any outer
affixes. Omit it when every target is empty. A style that requests only
the original year gets the year alone.

## Implementation notes

- Resolve an ID against the current document's reference collection before
  evaluating the nested template. Use the same rendering path for an
  embedded record. [Existing original accessors](../../crates/citum-schema-data/src/reference/accessors.rs)
  read embedded data, so accepting an ID in the schema alone is insufficient.
- Report a missing ID with the source, role and target. Skip that target
  and continue with its siblings. Check for self-links and cycles along
  the active traversal path. Stop the offending branch with a diagnostic.
  A later sibling can legitimately refer to a previously visited work.
- Preserve existing input fields, style variables and their fallback rules.
  In particular, compare the original date when the target supplies only
  `created`. Keep the legacy accessor if ordinary `issued` rendering differs.
  No existing style or reference needs conversion for this experiment.

## Questions for reviewers

1. Which styles need related fields that today's variables cannot express?
   A complete entry and the source records would help.
2. Do you need to interleave roles, or to attach information to a specific
   link? Which details belong to the link and which to the work?
3. Does the proposed opt-in label work for your style? How should a label
   change when it introduces several works?
4. Can a review's target order differ between the bibliography and a note?
   Is preserving the supplied order sufficient?

## Acceptance criteria

These are proposed checks for a future implementation.

- [ ] Embedded and ID-linked originals give the same two publication
      statements above. The existing MHRA style retains its current output.
- [ ] A missing book publisher stays missing even when the original has one.
      Nested templates restore the enclosing work at every level.
- [ ] A multi-work review keeps titles paired with dates and preserves order.
      Empty targets leave no extra separators, labels or brackets.
- [ ] Missing IDs, self-links and cycles produce bounded diagnostics while
      valid siblings still render. Reusing a target in another branch works.
- [ ] Related works acquire no citation state or bibliography entries merely
      by being rendered. Existing container inheritance is unchanged.
- [ ] If academic roles are adopted, a style can distinguish the two thesis
      relationships and suppress the label independently of the target text.

## Changelog

- 2026-12-31 · Initial draft for discussion.
