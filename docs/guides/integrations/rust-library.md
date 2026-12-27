# Embed Citum in a Rust binary or library

You are writing a Rust application — a static-site generator, an mdbook preprocessor, a publishing toolchain, a custom document compiler — and you want citation formatting without spawning a CLI, crossing a WASM boundary, or speaking JSON-RPC. Depend on `citum-engine` as an ordinary crate and call its public API directly.

## 1. Add the dependency

```
cargo add citum-engine
```

The engine pulls in the schema, EDTF, and resolver-API crates transitively; for most callers `citum-engine` is the only direct dependency you need.

## 2. Minimal example — everything in-memory

Construct a style, a one-entry bibliography, and a citation programmatically, then render. This is the shape of the doctest in `citum_engine::lib.rs` and is the fastest way to see that the dependency is wired correctly.

```
use citum_engine::{
    Bibliography, Citation, CitationItem, CitationSpec, Config, Contributor, ContributorForm,
    ContributorList, ContributorRole, DateForm, EdtfString, Monograph, MonographType,
    MultilingualString, Processing, Processor, Reference, Rendering, StructuredName, Style,
    StyleInfo, TemplateComponent, TemplateContributor, TemplateDate, TemplateDateVariable,
    Title, WrapPunctuation,
};

let style = Style {
    info: StyleInfo {
        title: Some("Simple".to_string()),
        id: Some("simple".into()),
        ..Default::default()
    },
    options: Some(Config { processing: Some(Processing::AuthorDate), ..Default::default() }),
    citation: Some(CitationSpec {
        template: Some(vec![
            TemplateComponent::Contributor(TemplateContributor {
                contributor: ContributorRole::Author,
                form: ContributorForm::Short,
                rendering: Rendering::default(),
                ..Default::default()
            }),
            TemplateComponent::Date(TemplateDate {
                date: TemplateDateVariable::Issued,
                form: DateForm::Year,
                rendering: Rendering::default(),
                ..Default::default()
            }),
        ]),
        wrap: Some(WrapPunctuation::Parentheses.into()),
        ..Default::default()
    }),
    ..Default::default()
};

let mut bib = Bibliography::new();
bib.insert("kuhn1962".to_string(), Reference::Monograph(Box::new(Monograph {
    id: Some("kuhn1962".into()),
    r#type: MonographType::Book,
    title: Some(Title::Single("The Structure of Scientific Revolutions".to_string())),
    author: Some(Contributor::ContributorList(ContributorList(vec![
        Contributor::StructuredName(StructuredName {
            family: MultilingualString::Simple("Kuhn".to_string()),
            given: MultilingualString::Simple("Thomas".to_string()),
            suffix: None, dropping_particle: None, non_dropping_particle: None,
        }),
    ]))),
    issued: EdtfString("1962".to_string()),
    ..Default::default()
}));

let processor = Processor::new(style, bib);
let citation = Citation {
    id: Some("c1".into()),
    items: vec![CitationItem { id: "kuhn1962".to_string(), ..Default::default() }],
    ..Default::default()
};
assert_eq!(processor.process_citation(&citation).unwrap(), "(Kuhn, 1962)");
```

The lower-level `Processor::new(style, bib)` + `process_citation` path is the right one for one-off renders or interactive use. For batch document rendering with proper note positions, ibid disambiguation, and bibliography sorting, use `format_document` — shown next.

## 3. Load style and references from disk

Most real applications keep styles and bibliographies in files. The engine reads YAML styles natively, and `format_document` accepts references through `RefsInput` as a local path, inline YAML, inline JSON, or a legacy bare JSON map.

```
use citum_engine::{RefsInput, StyleInput};
use std::fs;

// Style: YAML on disk, inline string, or a registry id (id/uri variants need
// the citum-server resolver chain; path/yaml resolve locally).
let style = StyleInput::Path("apa-7th.yaml".to_string());

// References: native Citum JSON maps can be passed through RefsInput::Json.
// For BibLaTeX or CSL-JSON inputs, convert first with `citum convert refs`.
let refs = RefsInput::Json(
    serde_json::from_str(&fs::read_to_string("references-native.json")?)?
);
```

## 4. Format a document with `format_document`

The Tier-1 API takes a list of `CitationOccurrence`s in document order and emits formatted citations and a rendered bibliography. Your application owns the job of scanning Markdown / Djot / your own AST for citation keys; the engine only needs the resolved occurrence list and the references they point at.

```
use citum_engine::{
    CitationOccurrence, CitationOccurrenceItem, FormatDocumentRequest, OutputFormatKind,
    format_document,
};

let citations = vec![
    CitationOccurrence {
        id: "c1".to_string(),
        items: vec![CitationOccurrenceItem {
            id: "smith2010".to_string(),
            locator: None, prefix: None, suffix: None, integral_name_state: None,
            org_abbreviation_state: None,
        }],
        mode: None, note_number: None, suppress_author: None, grouped: None,
        prefix: None, suffix: None, sentence_start: None,
    },
    // ...one entry per citation in document order
];

let result = format_document(FormatDocumentRequest {
    style,                             // from step 3
    locale: Some("en-US".to_string()),
    output_format: OutputFormatKind::Html,
    refs,                              // from step 3
    citations,
    document_options: None,
    style_overrides: None,
    nocite: Vec::new(),
    bibliography_blocks: Vec::new(),
})?;

for cite in &result.formatted_citations {
    println!("{}: {}", cite.id, cite.text);
}
println!("\n{}", result.bibliography.content);
```

`OutputFormatKind` covers `Plain`, `Html`, `Djot`, `Latex`, and `Typst`. `document_options` exposes bibliography grouping, sort partitioning, semantic-markup toggles, and an abbreviation map — all optional.

## 5. Wiring this into your document model

The engine is intentionally a citation formatter, not a document compiler. To use it inside an mdbook preprocessor, a static-site generator, or any Rust tool with its own document representation, the integration shape is:

1.  Walk your document, finding citation tokens (`[@key]`, `@key`, or whatever syntax you support).
2.  Build a `Vec<CitationOccurrence>` in document order, recording the stable id you'll use to splice results back in.
3.  Call `format_document` once per document.
4.  Substitute each `FormattedCitation.text` into the position of the corresponding citation token, and emit `result.bibliography.content` wherever your document wants the bibliography to appear.

For an mdbook preprocessor specifically, the same code goes inside the preprocessor's `run` entry point: read the `[Context, Book]` JSON from stdin, run steps 1–4 against each chapter's content, and write the modified `Book` back to stdout. The engine call itself does not change.

## Reproduce this recipe

A runnable copy of steps 3 and 4 lives in [fixtures/rust-library/](https://github.com/citum/citum-core/tree/main/docs/guides/integrations/fixtures/rust-library/): a self-contained crate with `Cargo.toml`, `src/main.rs`, `apa-7th.yaml`, and `references-native.json`. From that directory, run `cargo run` to build against the published engine crate and format the sample citations.

Coming from the CLI? See [Format a document on the CLI](scholar-cli.html). Wiring this into a build pipeline? See [Add citations to your static-site or docs build](static-site.html). Need live formatting from an editor? See [Use Citum as a long-lived process](editor-plugin.html).
