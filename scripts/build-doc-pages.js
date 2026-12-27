#!/usr/bin/env node
// Render selected markdown docs to themed HTML pages in docs/.
//
// Used for evergreen policy/architecture documents that should appear on
// docs.citum.org as proper pages instead of raw GitHub markdown views.
// Pair with scripts/build-layout.js, which fills the nav/footer markers
// after this script writes each page.

const fs = require('fs');
const path = require('path');
const { marked } = require('marked');

const DOCS_DIR = path.join(__dirname, '../docs');

const PAGES = [
    {
        src: 'guides/STYLE_AND_LOCALE_SCHEMAS.md',
        out: 'guides/style-and-locale-schemas.html',
        title: 'Authoring styles and locales',
        kicker: 'Guide',
        description:
            'Task-oriented guidance for writing, validating, and extending Citum style and locale documents.',
    },
    {
        src: 'guides/CITATION_AND_SERVER.md',
        out: 'guides/citation-and-server.html',
        title: 'Citations and JSON-RPC integration',
        kicker: 'Guide',
        description:
            'Task-oriented guidance for citation data, JSON-RPC rendering requests, transports, and structured responses.',
    },
    {
        src: 'guides/REGISTRY_AND_AUXILIARY_SCHEMAS.md',
        out: 'guides/registry-and-auxiliary-schemas.html',
        title: 'Using registry and auxiliary schemas',
        kicker: 'Guide',
        description:
            'Authoring and integration guidance for Citum style registries, document-level abbreviation maps, and generated type mappings.',
    },
    {
        src: 'guides/BIBLIOGRAPHY_DATA.md',
        out: 'guides/bibliography-data.html',
        title: 'Authoring bibliography data',
        kicker: 'Guide',
        description:
            'A practical guide to native Citum bibliography data, including classes, contributors, related works, identifiers, and validation.',
    },
    {
        src: 'reference/DATA_MODEL.md',
        out: 'reference/data-model.html',
        title: 'Data model',
        kicker: 'Reference',
        description:
            'Conceptual tour of the InputReference data model: reference classes, containers, contributors, dates, and ingest architecture.',
    },
    {
        src: 'policies/TYPE_ADDITION_POLICY.md',
        out: 'policies/type-addition-policy.html',
        title: 'Type addition policy',
        kicker: 'Policy',
        description:
            'Active policy governing when and how new data-model and style-discriminated types are added to Citum.',
    },
    {
        src: 'architecture/DESIGN_PRINCIPLES.md',
        out: 'architecture/design-principles.html',
        title: 'Design principles',
        kicker: 'Architecture',
        description:
            'Explicit templates, typed data, processor boundaries, and the explicit-over-magic principle that shape the Citum codebase.',
    },
    {
        src: 'architecture/MIGRATION_STRATEGY_ANALYSIS.md',
        out: 'architecture/migration-strategy.html',
        title: 'Migration strategy',
        kicker: 'Architecture',
        description:
            'Current strategy for migrating CSL 1.0 styles into Citum: hybrid XML pipeline and LLM-authored templates.',
    },
    {
        src: 'reference/NATIVE_FORMAT.md',
        out: 'reference/native-format.html',
        title: 'Native format examples',
        kicker: 'Reference',
        description: 'Worked, test-backed native-YAML examples for every InputReference class.',
    },
    {
        src: 'reference/BIBLATEX_MAPPING.md',
        out: 'reference/biblatex-mapping.html',
        title: 'BibLaTeX field mapping',
        kicker: 'Reference',
        description: 'Reference mapping between biblatex field names and the Citum input data model.',
    },
    {
        src: 'reference/generated/DATA_MODEL_FIELDS.md',
        out: 'reference/generated/data-model-fields.html',
        title: 'Data model field reference',
        kicker: 'Reference',
        description: 'Generated field tables and closed vocabularies for every InputReference class.',
    },
    {
        src: 'reference/generated/CSL_JSON_MAPPING.md',
        out: 'reference/generated/csl-json-mapping.html',
        title: 'CSL-JSON type mapping',
        kicker: 'Reference',
        description: 'Generated mapping from CSL 1.0.2 types to Citum reference types.',
    },
    {
        src: "guides/style-authoring/start.md",
        out: "guides/style-authoring/start.html",
        title: "Start Writing Citum Styles",
        kicker: "Style authoring",
        description: "Learn the mental model for Citum styles and why the YAML format is different from CSL 1.0.",
        group: "style",
        navLabel: "Start",
        intro: "Learn the mental model for Citum styles and why the YAML format is different from CSL 1.0.",
    },
    {
        src: "guides/style-authoring/style-anatomy.md",
        out: "guides/style-authoring/style-anatomy.html",
        title: "Style File Anatomy",
        kicker: "Style authoring",
        description: "The required top-level pieces of a Citum style file.",
        group: "style",
        navLabel: "Style Anatomy",
        intro: "The required top-level pieces of a Citum style file.",
    },
    {
        src: "guides/style-authoring/templates.md",
        out: "guides/style-authoring/templates.html",
        title: "Templates and Type Variants",
        kicker: "Style authoring",
        description: "Build citation and bibliography output from explicit template components.",
        group: "style",
        navLabel: "Templates",
        intro: "Build citation and bibliography output from explicit template components.",
    },
    {
        src: "guides/style-authoring/options.md",
        out: "guides/style-authoring/options.html",
        title: "Options, Sorting, and Document Inputs",
        kicker: "Style authoring",
        description: "Configure shared formatting behavior without duplicating templates.",
        group: "style",
        navLabel: "Options",
        intro: "Configure shared formatting behavior without duplicating templates.",
    },
    {
        src: "guides/style-authoring/locales.md",
        out: "guides/style-authoring/locales.html",
        title: "Locale Messages",
        kicker: "Style authoring",
        description: "Use MessageFormat 2 messages for locale-owned text: labels, role phrases, and compositional patterns.",
        group: "style",
        navLabel: "Locales",
        intro: "Use MessageFormat 2 messages for locale-owned text: labels, role phrases, and compositional patterns.",
    },
    {
        src: "guides/style-authoring/inheritance-and-registries.md",
        out: "guides/style-authoring/inheritance-and-registries.html",
        title: "Inheritance and Registries",
        kicker: "Style authoring",
        description: "Reuse base styles, pin remote parents, and validate distributed style dependencies.",
        group: "style",
        navLabel: "Inheritance",
        intro: "Reuse base styles, pin remote parents, and validate distributed style dependencies.",
    },
    {
        src: "guides/style-authoring/validation.md",
        out: "guides/style-authoring/validation.html",
        title: "Validation and Compatibility",
        kicker: "Style authoring",
        description: "Check styles before publishing and understand the existing version enforcement boundaries.",
        group: "style",
        navLabel: "Validation",
        intro: "Check styles before publishing and understand the existing version enforcement boundaries.",
    },
    {
        src: "guides/style-authoring/advanced-examples.md",
        out: "guides/style-authoring/advanced-examples.html",
        title: "Advanced Style Examples",
        kicker: "Guide",
        description: "Worked examples for advanced Citum features: integral citations, archival references, EDTF dates, annotated bibliographies, and abbreviation maps.",
        group: "style",
        navLabel: "Advanced Examples",
        intro: "Worked examples for features that go beyond basic bibliography rendering —\n                    integral citations with name memory, archival references, EDTF dates, annotated\n                    bibliographies, and abbreviation maps.",
    },
    {
        src: "guides/integrations/scholar-cli.md",
        out: "guides/integrations/scholar-cli.html",
        title: "Format a Markdown or Djot document on the command line",
        kicker: "Integration recipe",
        description: "Render a Markdown or Djot manuscript with citations into HTML, LaTeX, Typst, or PDF using the citum CLI.",
        group: "integrations",
        navLabel: "CLI / Scholar",
    },
    {
        src: "guides/integrations/djot.md",
        out: "guides/integrations/djot.html",
        title: "Write citations in Djot — Citum’s native format",
        kicker: "Integration recipe",
        description: "Djot is Citum's default input format. It supports richer inline markup in reference fields than Pandoc Markdown and uses explicit citation syntax.",
        group: "integrations",
        navLabel: "Djot",
    },
    {
        src: "guides/integrations/static-site.md",
        out: "guides/integrations/static-site.html",
        title: "Add citations to your static-site or docs build",
        kicker: "Integration recipe",
        description: "Wire the citum CLI into a Makefile, npm script, or CI job to render Markdown with citations as part of your static-site build.",
        group: "integrations",
        navLabel: "Static sites",
    },
    {
        src: "guides/integrations/rust-library.md",
        out: "guides/integrations/rust-library.html",
        title: "Embed Citum in a Rust binary or library",
        kicker: "Integration recipe",
        description: "Depend on citum-engine as a Rust crate and format citations directly from your own binary or library.",
        group: "integrations",
        navLabel: "Rust library",
    },
    {
        src: "guides/integrations/editor-plugin.md",
        out: "guides/integrations/editor-plugin.html",
        title: "Use Citum as a long-lived process from your editor or plugin",
        kicker: "Integration recipe",
        description: "Run citum-server as a long-lived JSON-RPC process and call it from an editor, IDE plugin, or word-processor add-in.",
        group: "integrations",
        navLabel: "Editor plugin",
    },
    {
        src: "guides/integrations/typst.md",
        out: "guides/integrations/typst.html",
        title: "Publish to PDF with Typst",
        kicker: "Integration recipe",
        description: "Render citations and bibliography to Typst markup with Citum, then compile to PDF with the Typst CLI. Citum handles citation formatting; Typst handles layout.",
        group: "integrations",
        navLabel: "Typst PDF",
    },
    {
        src: "guides/integrations/lualatex.md",
        out: "guides/integrations/lualatex.html",
        title: "Use Citum from LuaLaTeX",
        kicker: "Integration recipe — experimental (citum-labs)",
        description: "Experimental: a LuaLaTeX citation workflow backed by the Citum Rust engine via C FFI or JSON-RPC. No Biber, no external bibliography tool — two lualatex passes replaces them.",
        group: "integrations",
        navLabel: "LuaLaTeX",
    },
    {
        src: "guides/djot-documents.md",
        out: "guides/djot-documents.html",
        title: "Djot document authoring",
        kicker: "Document authoring",
        description: "What you can do with Djot documents in Citum: citation syntax, name memory, bibliography grouping, rich text in reference fields, EDTF dates, multilingual sources, and multiple output formats.",
    },
    {
        src: "guides/style-authoring-skill.md",
        out: "guides/style-authoring-skill.html",
        title: "AI-Assisted Style Authoring",
        kicker: "Style authoring",
        description: "Use the Citum AI skill to author, port, and validate Citum YAML styles with Claude Code or Codex — no local citum-core checkout required.",
        intro: "Author, port, and validate Citum styles with an AI agent — no local citum-core checkout required.",
    },
];

// src -> out, used to rewrite cross-page markdown links (e.g. "NATIVE_FORMAT.md")
// to the rendered .html path instead of leaving them pointed at raw markdown.
const PAGE_MAP = new Map(PAGES.map((p) => [p.src, p.out]));

const renderer = new marked.Renderer();

// marked@v5+ passes a token object to renderers; fall back to legacy signatures
// for older versions so this script is portable across the project's bumps.
function pluckHeading(arg1, arg2) {
    if (typeof arg1 === 'object') return { text: arg1.text, level: arg1.depth };
    return { text: arg1, level: arg2 };
}

renderer.heading = function (arg1, arg2) {
    const { text, level } = pluckHeading(arg1, arg2);
    // Strip the first H1 — we render the page title from front-matter instead.
    if (level === 1) return '';
    return `<h${level}>${marked.parseInline(text)}</h${level}>`;
};

// Mutable per-page context the link renderer below closes over; set before
// each marked.parse() call in build().
let currentSrcDir = '';
let currentRootPrefix = '';

const baseLink = renderer.link.bind(renderer);

// Rewrite relative .md links that resolve to another page in PAGES (e.g.
// DATA_MODEL.md linking to "NATIVE_FORMAT.md") to that page's rendered .html
// path. Keep links to files under docs/ local and send links to other
// repository files to GitHub, since the Pages artifact only contains docs/.
renderer.link = function (token) {
    const href = token.href || '';
    if (!href || /^(?:[a-z][a-z0-9+.-]*:|\/|#)/i.test(href)) return baseLink(token);

    const suffixIndex = href.search(/[?#]/);
    const pathPart = suffixIndex === -1 ? href : href.slice(0, suffixIndex);
    const suffix = suffixIndex === -1 ? '' : href.slice(suffixIndex);
    const resolvedSrc = path.posix.normalize(path.posix.join(currentSrcDir, pathPart));
    const mappedOut = PAGE_MAP.get(resolvedSrc);
    if (mappedOut) {
        return baseLink({ ...token, href: currentRootPrefix + mappedOut + suffix });
    }
    if (resolvedSrc.startsWith('../')) {
        const repoPath = resolvedSrc.slice(3);
        const ref = pathPart.endsWith('/') ? 'tree' : 'blob';
        return baseLink({
            ...token,
            href: `https://github.com/citum/citum-core/${ref}/main/${repoPath}${suffix}`,
        });
    }
    return baseLink(token);
};

const baseTable = renderer.table.bind(renderer);

// Wrap generated tables in the themed shell (border, rounded corners, its own
// horizontal scroll) instead of a bare <table> — needed for the wide field
// tables in generated/DATA_MODEL_FIELDS.md so the page body never scrolls
// sideways.
renderer.table = function (token) {
    const html = baseTable(token).replace('<table>', '<table class="doc-table">');
    return `<div class="doc-table-shell">${html}</div>`;
};

marked.setOptions({ renderer });

// The four generated reference docs open with a "do not edit" banner comment
// meant for repo contributors, not site readers; strip any single leading
// HTML comment line before rendering.
function stripLeadingComment(md) {
    return md.replace(/^<!--[^\n]*-->\n+/, '');
}

const TEMPLATE = `<!-- PAGE_ID: {{PAGE_ID}} -->
<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>{{TITLE}} | Citum Docs</title>
    <meta name="description" content="{{DESCRIPTION}}" />
    <link rel="stylesheet" href="{{ROOT}}assets/citum-theme.css" />
</head>
<body>
    <nav class="site-nav">
        <!-- LAYOUT_NAV_START -->
        <!-- LAYOUT_NAV_END -->
    </nav>

    <main class="doc-shell">
        <header class="doc-section-header">
            <span class="citum-kicker">{{KICKER}}</span>
            <h1>{{TITLE}}</h1>
{{INTRO}}
        </header>
{{CONTENT}}
    </main>

    <footer style="padding: 3rem 0; border-top: 1px solid var(--citum-border); background: var(--citum-surface);">
        <!-- LAYOUT_FOOTER_START -->
        <!-- LAYOUT_FOOTER_END -->
    </footer>
    <script src="{{ROOT}}assets/citum-interactive.js"></script>
</body>
</html>
`;

function rootPrefixFor(outRelative) {
    const depth = outRelative.split('/').length - 1;
    return depth === 0 ? '' : '../'.repeat(depth);
}

function escapeHtml(text) {
    return text.replace(/[&<>"']/g, (char) => ({
        '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;',
    })[char]);
}

function pageContent(page, rootPrefix, body) {
    if (!page.group) {
        return `        <section class="doc-section"><div class="doc-prose">
${body}</div></section>`;
    }
    const styleGuide = page.group === 'style';
    const label = styleGuide ? 'Style authoring sections' : 'Integration recipes';
    const heading = styleGuide ? 'Guide' : 'Recipes';
    const links = PAGES.filter((target) => target.group === page.group).map((target) => {
        const active = target === page ? ' active' : '';
        const current = target === page ? ' aria-current="page"' : '';
        return `            <a class="doc-sidebar-link${active}" href="${rootPrefix}${target.out}"${current}>${escapeHtml(target.navLabel)}</a>`;
    });
    return `        <div class="doc-sidebar-layout">
        <aside class="doc-sidebar" aria-label="${label}">
            <div class="doc-sidebar-title">${heading}</div>
${links.join('\n')}
        </aside>
        <article class="doc-prose">
${body}
        </article>
        </div>`;
}

function build() {
    const templates = path.join(__dirname, 'doc-templates/pages');
    fs.cpSync(templates, DOCS_DIR, { recursive: true });
    for (const page of PAGES) {
        const srcPath = path.join(DOCS_DIR, page.src);
        const outPath = path.join(DOCS_DIR, page.out);

        if (!fs.existsSync(srcPath)) {
            console.error(`Markdown source missing: ${srcPath}`);
            process.exit(1);
        }

        const md = stripLeadingComment(fs.readFileSync(srcPath, 'utf8'));
        const rootPrefix = rootPrefixFor(page.out);

        currentSrcDir = path.posix.dirname(page.src);
        currentRootPrefix = rootPrefix;
        const body = marked.parse(md);

        const pageId = page.group === 'integrations' ? 'developer' : page.group || 'docs';
        const html = TEMPLATE
            .replace(/{{PAGE_ID}}/g, () => pageId)
            .replace(/{{TITLE}}/g, () => escapeHtml(page.title))
            .replace(/{{KICKER}}/g, () => escapeHtml(page.kicker))
            .replace(/{{DESCRIPTION}}/g, () => escapeHtml(page.description))
            .replace(/{{INTRO}}/g, () => page.intro ? `            <p>${escapeHtml(page.intro)}</p>` : '')
            .replace(/{{ROOT}}/g, () => rootPrefix)
            .replace(/{{CONTENT}}/g, () => pageContent(page, rootPrefix, body));

        fs.mkdirSync(path.dirname(outPath), { recursive: true });
        fs.writeFileSync(outPath, html);
        console.log(`Built: ${page.out}`);
    }
    console.log('Done. Run scripts/build-layout.js next to fill nav/footer.');
}

build();
