#!/usr/bin/env node
// Wrap the engine HTML from stdin in the public demo page.
// Run through scripts/build-demo.sh to render and fill layout markers.

'use strict';

const fs = require('fs');
const path = require('path');

const REPO_ROOT = path.join(__dirname, '..');
const DOCS_DIR = path.join(REPO_ROOT, 'docs');

// Engine output order:
//   <p class="citum-demo-notice">…</p>
//   <hr>
//   <p>Features illustrated…</p>
//   <hr>
//   <section id="The-Infrastructure-of-Scholarly-Memory"><h1>…</h1>…</section>
//   <section id="Bibliography"><h1>Bibliography</h1>…</section>
//
// We keep only the two <section> elements. The leading meta paragraphs/hrs are
// page furniture supplied by the template below. We strip the article's <h1>
// because the page <header> already carries the title.
// ---------------------------------------------------------------------------

function extractFragment(raw) {
  // Drop everything before the first <section
  const sectionStart = raw.indexOf('<section ');
  if (sectionStart === -1) {
    console.error('Engine output did not contain any <section> elements.');
    process.exit(1);
  }
  let fragment = raw.slice(sectionStart);

  // Add class="content" to the article section so .content p+p indent rule fires
  fragment = fragment.replace(
    /^(<section\s+id="The-Infrastructure[^"]*")/,
    '$1 class="content"'
  );

  // Remove the duplicate <h1> inside the article section (page header carries the title)
  fragment = fragment.replace(/<h1>[^<]*<\/h1>\n/, '');

  return fragment.trim();
}

// ---------------------------------------------------------------------------
// 4. Page template
//
// Furniture that is NOT derived from the djot: head, nav markers, page header
// with subtitle, demo notice + feature tags, layout controls, "Reproduce"
// block, footer markers, asset links, toggle script.
// ---------------------------------------------------------------------------

const TEMPLATE = fs.readFileSync(path.join(__dirname, 'doc-templates/demo.html'), 'utf8');

// ---------------------------------------------------------------------------
// 5. Build and write
// ---------------------------------------------------------------------------

function build() {
  console.log('Rendering docs/demo.djot via Citum engine…');
  const style = process.argv[2] || 'styles/embedded/chicago-author-date-18th.yaml';
  const raw = fs.readFileSync(0, 'utf8');
  const fragment = extractFragment(raw);

  const indented = fragment.split('\n').map(l => l ? '      ' + l : '').join('\n');
  const styleLabel = style.replace(/[&<>"']/g, (char) => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;',
  })[char]);
  const html = TEMPLATE.replace('{{BODY}}', () => indented)
    .replace('{{STYLE}}', () => styleLabel);

  const outPath = path.join(DOCS_DIR, 'demo.html');
  fs.writeFileSync(outPath, html);
  console.log('Written: docs/demo.html');
  console.log('Run `node scripts/build-layout.js` to fill nav/footer markers.');
}

build();
