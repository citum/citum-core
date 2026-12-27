#!/usr/bin/env node
// Check repo-relative doc links by default. With --published, check site
// URLs, fragments and assets with docs/ mounted at the Pages domain root.
// Run after the Pages generators have produced the HTML.
const fs = require('fs');
const path = require('path');

const ROOT = path.join(__dirname, '..');
const DOCS_DIR = path.join(ROOT, 'docs');

// The publication workflow generates these after the lightweight PR docs build.
const GENERATED_LATER = new Set([
    'docs/behavior-report.html',
    'docs/compat.html',
    'docs/demo.html',
    'docs/migration-behavior-report.html',
]);

// Pre-existing broken links tracked separately; see the referenced bean.
const KNOWN_BROKEN = new Set([
    'docs/news/index.html', // csl26-hlfh
]);

function walkHtmlFiles(dir, out = []) {
    for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
        const full = path.join(dir, entry.name);
        if (entry.isDirectory()) {
            if (entry.name === 'node_modules') continue;
            walkHtmlFiles(full, out);
        } else if (entry.name.endsWith('.html')) {
            out.push(full);
        }
    }
    return out;
}

function checkFile(file, problems) {
    const content = fs.readFileSync(file, 'utf8');
    const dir = path.dirname(file);
    const hrefRe = /href="([^"]+)"/g;
    let match;
    while ((match = hrefRe.exec(content))) {
        const href = match[1];
        if (/^([a-z][a-z0-9+.-]*:)?\/\//i.test(href)) continue; // absolute / protocol-relative
        if (href.startsWith('#') || href.startsWith('mailto:')) continue;

        const hashIndex = href.indexOf('#');
        const pathPart = hashIndex === -1 ? href : href.slice(0, hashIndex);
        if (!pathPart || !/\.(md|html)$/.test(pathPart)) continue; // skip JSON/assets/directory links

        const resolved = path.normalize(path.join(dir, pathPart));
        const relToRepo = path.relative(ROOT, resolved).split(path.sep).join('/');
        if (GENERATED_LATER.has(relToRepo) || KNOWN_BROKEN.has(relToRepo)) continue;

        if (!fs.existsSync(resolved)) {
            problems.push(`${path.relative(ROOT, file)} -> "${href}" (resolved: ${relToRepo})`);
        }
    }
}

// Resolve URLs as a browser would when docs/ is mounted at the domain root.
const SITE = 'https://docs.citum.org';

function checkPublishedFile(file, problems, htmlCache) {
    const relative = path.relative(DOCS_DIR, file).split(path.sep).join('/');
    const source = htmlCache.get(file);
    const attributes = /<(?:a|link|script|img|source|video|audio)\b[^>]*?\s(?:href|src)=["']([^"']+)["']/gi;
    for (const [, value] of source.matchAll(attributes)) {
        const url = new URL(value.replaceAll('&amp;', '&'), `${SITE}/${relative}`);
        if (url.origin !== SITE) continue;

        const sitePath = decodeURIComponent(url.pathname).replace(/^\//, '');
        let target = path.join(DOCS_DIR, sitePath);
        const stat = fs.statSync(target, { throwIfNoEntry: false });
        if (stat?.isDirectory()) target = path.join(target, 'index.html');
        const repoPath = path.relative(ROOT, target).split(path.sep).join('/');
        if (KNOWN_BROKEN.has(repoPath)) continue;

        if (!fs.statSync(target, { throwIfNoEntry: false })?.isFile()) {
            if (GENERATED_LATER.has(repoPath) && !process.argv.includes('--require-generated')) {
                continue;
            }
            problems.push(`${relative} -> "${value}" (missing from Pages artifact)`);
            continue;
        }
        if (url.hash.length <= 1 || !target.endsWith('.html')) continue;

        const targetHtml = htmlCache.get(target) ?? fs.readFileSync(target, 'utf8');
        const anchor = decodeURIComponent(url.hash.slice(1));
        const ids = /\s(?:id|name)=["']([^"']+)["']/gi;
        if (![...targetHtml.matchAll(ids)].some(([, id]) => id === anchor)) {
            problems.push(`${relative} -> "${value}" (missing fragment in ${sitePath})`);
        }
    }
}

function main() {
    const files = walkHtmlFiles(DOCS_DIR);
    const problems = [];
    const published = process.argv.includes('--published');
    const htmlCache = published
        ? new Map(files.map((file) => [file, fs.readFileSync(file, 'utf8')]))
        : null;
    for (const file of files) {
        if (published) {
            if (!file.endsWith('.template.html')) checkPublishedFile(file, problems, htmlCache);
        } else {
            checkFile(file, problems);
        }
    }
    if (problems.length) {
        console.error(`Found ${problems.length} broken internal link(s):\n`);
        for (const p of problems) console.error(`  ${p}`);
        process.exit(1);
    }
    console.log(`Checked ${files.length} HTML files under docs/ — no broken internal links.`);
}

main();
