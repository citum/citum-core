/*
SPDX-License-Identifier: MIT OR Apache-2.0
SPDX-FileCopyrightText: © 2023-2026 Bruce D'Arcus and Citum contributors
*/

#![allow(missing_docs, clippy::unwrap_used, reason = "test assertions")]

use citum_engine::Processor;
use citum_schema::{
    InputBibliography, Style,
    citation::{Citation, CitationItem, CitationMode, IntegralNameState, Position},
    reference::StructuredName,
};
use rstest::rstest;

const STYLE: &str = r#"
info:
  title: Personal short name tests
options:
  sorting:
    locale: is
    multilingual: romanized
  processing:
    sort:
      template:
      - key: author
      - key: year
    group:
      template: [author, year]
    disambiguate:
      names: false
      year-suffix: true
  substitute:
    candidates: [editor]
citation:
  collapse: same-author
  delimiter: " "
  multi-cite-delimiter: "; "
  non-integral:
    wrap:
      punctuation: parentheses
  template:
  - contributor: author
    form: short
  - date: issued
    form: year
  integral:
    template:
    - contributor: author
      form: short
    - date: issued
      form: year
      wrap:
        punctuation: parentheses
bibliography:
  sort: author-date-title
  template:
  - contributor: author
    form: long
    name-order: given-first
    name-form: full
"#;

const REFERENCES: &str = r#"
references:
- id: avery
  class: monograph
  type: book
  author: {given: Joan, family: Avery}
  issued: '2012'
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
  issued: '2012'
- id: abel
  class: monograph
  type: book
  author: {given: Joan, family: Abel}
  issued: '2012'
- id: aquinas
  class: monograph
  type: book
  author: {given: Thomas, family: Aquinas, short-name: ' '}
  issued: '1961'
- id: adam
  class: monograph
  type: book
  author: {given: Adam, family: Bockenfield, dropping-particle: of}
  issued: '1240'
- id: edited
  class: monograph
  type: book
  editor: {given: Hildegard, family: Bingen, short-name: Hildegard}
  issued: '2016'
"#;

fn processor(style: &str, references: &str) -> Processor {
    let style: Style = serde_yaml::from_str(style).unwrap();
    let references: InputBibliography = serde_yaml::from_str(references).unwrap();
    let bibliography = references
        .references
        .into_iter()
        .map(|reference| (reference.id().unwrap().to_string(), reference))
        .collect();
    Processor::new(style, bibliography)
}

fn citation(mode: CitationMode, ids: &[&str]) -> Citation {
    Citation {
        mode,
        items: ids
            .iter()
            .map(|id| CitationItem {
                id: (*id).to_owned(),
                ..Default::default()
            })
            .collect(),
        ..Default::default()
    }
}

fn cite(processor: &Processor, mode: CitationMode, ids: &[&str]) -> String {
    processor.process_citation(&citation(mode, ids)).unwrap()
}

#[rstest]
#[case::absent("", None)]
#[case::present("short-name: Ásta\n", Some("Ásta"))]
fn given_a_structured_name_when_round_tripped_then_short_name_stays_optional(
    #[case] field: &str,
    #[case] expected: Option<&str>,
) {
    let name: StructuredName = serde_yaml::from_str(&format!(
        "given: Ásta Kristjana\nfamily: Sveinsdóttir\n{field}"
    ))
    .unwrap();
    assert_eq!(name.short_name.as_deref(), expected);
    let serialized = serde_yaml::to_value(&name).unwrap();
    assert_eq!(
        serialized
            .get("short-name")
            .and_then(|value| value.as_str()),
        expected
    );
    assert_eq!(
        serde_yaml::from_value::<StructuredName>(serialized).unwrap(),
        name
    );
}

#[test]
fn personal_short_name_controls_citations_independently_of_bibliography() {
    let processor = processor(STYLE, REFERENCES);
    assert_eq!(
        cite(&processor, CitationMode::NonIntegral, &["asta"]),
        "(Ásta 2012)"
    );
    assert_eq!(
        cite(&processor, CitationMode::Integral, &["asta"]),
        "Ásta (2012)"
    );
    assert_eq!(
        cite(&processor, CitationMode::NonIntegral, &["adam"]),
        "(Bockenfield 1240)"
    );
    assert_eq!(
        cite(&processor, CitationMode::NonIntegral, &["aquinas"]),
        "(Aquinas 1961)"
    );
    let entries = processor.process_references().bibliography;
    assert_eq!(
        entries
            .iter()
            .map(|entry| entry.id.as_str())
            .collect::<Vec<_>>(),
        ["abel", "aquinas", "asta", "avery", "edited", "adam"],
    );
    let asta = entries.iter().find(|entry| entry.id == "asta").unwrap();
    assert_eq!(
        asta.template
            .first()
            .map(|component| component.value.as_str()),
        Some("Ásta Kristjana Sveinsdóttir"),
    );
}

#[test]
fn a_substituted_editor_uses_the_personal_short_name() {
    let processor = processor(STYLE, REFERENCES);
    assert_eq!(
        cite(&processor, CitationMode::NonIntegral, &["edited"]),
        "(Hildegard 2016)"
    );
}

#[rstest]
#[case::two_short_names("{given: Ann, family: Þórsdóttir, short-name: Ásta}", "Ann Þórsdóttir")]
#[case::short_name_matches_family("{given: Ann, family: Ásta}", "Ann Ásta")]
fn given_matching_visible_names_when_the_year_matches_then_citations_disambiguate(
    #[case] second_author: &str,
    #[case] second_full_name: &str,
) {
    let references = format!(
        "{REFERENCES}- id: second\n  class: monograph\n  type: book\n  author: {second_author}\n  issued: '2012'\n"
    );
    let with_suffixes = processor(STYLE, &references);
    assert_eq!(
        cite(
            &with_suffixes,
            CitationMode::NonIntegral,
            &["asta", "second"]
        ),
        "(Ásta 2012a; Ásta 2012b)",
    );

    let expand = STYLE.replace(
        "year-suffix: true",
        "add-givenname: true\n      year-suffix: true",
    );
    let with_expansion = processor(&expand, &references);
    assert_eq!(
        cite(
            &with_expansion,
            CitationMode::NonIntegral,
            &["asta", "second"]
        ),
        format!("(Ásta Kristjana Sveinsdóttir 2012; {second_full_name} 2012)"),
    );
}

#[test]
fn multilingual_resolution_uses_the_selected_variants_short_name() {
    use citum_engine::values::resolve_multilingual_name;
    use citum_schema::{options::MultilingualMode, reference::Contributor};

    let contributor: Contributor = serde_yaml::from_str(
        r#"
original: {given: Александр, family: Пушкин, short-name: Пушкин}
lang: ru
transliterations:
  ru-Latn: {given: Aleksandr, family: Pushkin, short-name: Pushkin}
"#,
    )
    .unwrap();
    let names = resolve_multilingual_name(
        &contributor,
        Some(&MultilingualMode::Transliterated),
        Some(&["ru-Latn".to_owned()]),
        None,
        "en-US",
    );
    assert_eq!(
        names.first().and_then(|name| name.short_name.as_deref()),
        Some("Pushkin"),
    );
}

const COLLIDING_ALIASES: &str = r#"
references:
- id: first
  class: monograph
  type: book
  author: {given: Ásta Kristjana, family: Sveinsdóttir, short-name: Ásta}
  issued: '2012'
- id: second
  class: monograph
  type: book
  author: {given: Ann, family: Þórsdóttir, short-name: Ásta}
  issued: '2012'
"#;

#[test]
fn aliases_in_a_subsequent_template_disambiguate() {
    let style = STYLE.replace("form: short", "form: long").replace(
        "  integral:",
        "  subsequent:
    template:
    - contributor: author
      form: short
    - date: issued
      form: year
  integral:",
    );
    let processor = processor(&style, COLLIDING_ALIASES);
    let mut subsequent = citation(CitationMode::NonIntegral, &["first", "second"]);
    subsequent.position = Some(Position::Subsequent);
    assert_eq!(
        processor.process_citation(&subsequent).unwrap(),
        "(Ásta 2012a; Ásta 2012b)",
    );
}

#[test]
fn overlapping_citation_modes_use_the_same_year_suffixes() {
    let style = STYLE
        .replacen("form: short", "form: family-only", 1)
        .replace(
            "year-suffix: true",
            "add-givenname: true
      year-suffix: true",
        );
    let references = COLLIDING_ALIASES.replace("Sveinsdóttir", "Smith").replace(
        "family: Þórsdóttir, short-name: Ásta",
        "family: Smith, short-name: Ann",
    ) + r#"- id: third
  class: monograph
  type: book
  author: {given: Joan, family: Avery, short-name: Ásta}
  issued: '2012'
"#;
    let processor = processor(&style, &references);
    assert_eq!(
        cite(&processor, CitationMode::NonIntegral, &["first", "second"]),
        "(Smith 2012c; Smith 2012b)",
    );
    assert_eq!(
        cite(&processor, CitationMode::Integral, &["first"]),
        "Ásta (2012c)",
    );
    assert_eq!(
        cite(&processor, CitationMode::Integral, &["third"]),
        "Ásta (2012a)",
    );
}

#[rstest]
#[case::base_short("short")]
#[case::memory_short("long")]
fn given_name_memory_when_a_later_mention_needs_disambiguation_then_names_expand(
    #[case] form: &str,
) {
    let style = STYLE
        .replace("form: short", &format!("form: {form}"))
        .replace("  sorting:", "  integral-name-memory: {}\n  sorting:")
        .replace(
            "year-suffix: true",
            "add-givenname: true\n      year-suffix: true",
        );
    let processor = processor(&style, COLLIDING_ALIASES);
    for (id, expected) in [
        ("first", "Ásta Kristjana Sveinsdóttir (2012)"),
        ("second", "Ann Þórsdóttir (2012)"),
    ] {
        let mut subsequent = citation(CitationMode::Integral, &[id]);
        for item in &mut subsequent.items {
            item.integral_name_state = Some(IntegralNameState::Subsequent);
        }
        assert_eq!(processor.process_citation(&subsequent).unwrap(), expected);
    }
}

#[rstest]
#[case::complete("complete-all", false)]
#[case::leading_multilingual("partial-first", true)]
fn given_repeated_author_with_an_alias_on_one_work_when_rendered_then_the_name_is_substituted(
    #[case] rule: &str,
    #[case] multilingual: bool,
) {
    let style = STYLE.replace(
        "bibliography:
",
        &format!(
            "bibliography:
  options:
    subsequent-author-substitute: '———'
    subsequent-author-substitute-rule: {rule}
"
        ),
    );
    let references = COLLIDING_ALIASES.replace(
        "given: Ann, family: Þórsdóttir, short-name: Ásta",
        "given: Ásta Kristjana, family: Sveinsdóttir",
    );
    let references = if multilingual {
        references
            .replace(
                "{given: Ásta Kristjana, family: Sveinsdóttir, short-name: Ásta}",
                "{original: {given: Ásta Kristjana, family: Sveinsdóttir, short-name: Ásta}, lang: is}",
            )
            .replace(
                "{given: Ásta Kristjana, family: Sveinsdóttir}",
                "{original: {given: Ásta Kristjana, family: Sveinsdóttir}, lang: is}",
            )
    } else {
        references
    };
    let entries = processor(&style, &references)
        .process_references()
        .bibliography;
    let repeated_author = entries
        .get(1)
        .and_then(|entry| entry.template.first())
        .map(|part| part.value.as_str());
    assert_eq!(repeated_author, Some("———"));
}
