# Release Workflow

This document describes how the Citum Core release pipeline works and what happens when code lands on `main`.

## Trigger

The release workflow is triggered when:
1. A non-release PR merges to `main` (automatic)
2. Manual workflow dispatch via GitHub Actions

The workflow does **not** trigger on direct pushes to `main`. All code arrives via merged pull requests.

## Conventional Commits and Bump Levels

The release workflow infers the bump level from conventional commit messages in the inspected commit range and applies the highest matching impact:

| Commit Type | Bump Level | Note |
|---|---|---|
| `feat:` | **Minor** | New feature release |
| `fix:`, `perf:` | **Patch** | Maintenance release |
| `feat!:`, `fix!:`, or footer `BREAKING CHANGE:` | **Major** | Breaking change (pre-1.0: capped at Minor) |
| `chore:`, `docs:` | None | No release triggered |

## Schema Version Bumps

If committed generated JSON schemas in `docs/schemas/*.json` change structurally, the schema version is bumped **within the same bump level** as the workspace (e.g., if it's a patch release, schema bumps its patch version). Version-default-only schema diffs produced by the release bump itself are ignored when deciding whether the schema track changed.

## Changelog

The repository uses one canonical root `CHANGELOG.md` for the shared workspace version. Crate-local changelogs are intentionally not tracked.

## Release PR Creation

When code merges to `main`, the `detect` job:
1. Reads the commit history since the last tag
2. Infers the bump level
3. Starts the `release-pr` job when the range contains a release-worthy change

The `release-pr` job then:
1. Waits for any active release-PR update to finish
2. Fetches `main` after acquiring the concurrency lock, then recreates `release/next` from that remote tip
3. Recalculates the bump level and schema status from that checkout
4. Bumps all crate versions via `cargo-release`
5. Updates schema versions and regenerates schema files
6. Refreshes registered coverage-audit evidence
7. Pushes `release/next` and creates or updates the pull request titled `chore: release v<version>`

All release levels (`patch`, `minor`, pre-1.0-capped `major`) use this same `release/next` PR flow.

## Coverage audits during release preparation

A schema release changes the `version` field in every shipped style. The release workflow passes `--update-manifest` to `scripts/refresh-style-coverage-audits.js` for that case so registered audit manifests record the new style hashes. Releases without a schema bump retain strict manifest checking.

Coverage-audit generation is not allowed to strand the release PR. If generation fails, the workflow still pushes the release commits and updates the PR. The final workflow step then reports the audit failure and exits with an error. The PR remains visible for diagnosis but cannot be treated as ready until its checks pass.

The post-lock fetch is required even though the workflow initially checks out the repository. A queued run retains the merge event's original commit, so using that checkout directly can make an older event replace a release branch that already contains newer merges.

## Public documentation during release review

For a change to bibliography data, style or locale options, document commands,
or an integration API, use the
[public documentation inventory](../architecture/audits/2026-12-27_PUBLIC_DOCS_COVERAGE.md)
to find the owning guide. Update the guide and its example or documented limit
in the same release. Run complete examples with the release candidate and
check that the site's entry points reach them in the generated Pages artifact.

## Dependency security monitoring

Dependency security uses two complementary channels:

1. GitHub vulnerability alerts and Dependabot security updates detect advisories from the GitHub Advisory Database and can open remediation pull requests.
2. `.github/workflows/dependency-security.yml` runs daily and on manual dispatch, enforcing RustSec advisories plus the repository's license, ban, and source policy.

Pull-request CI continues to run the same Cargo security checks when Rust dependency inputs change. The scheduled workflow ensures newly published advisories are detected even when no Rust pull request is open.

## Tag and Publish (Future)

When the release PR merges to `main`, the `auto-tag` job:
1. Detects the merged release PR from `release/next`
2. Tags the workspace version as `v<version>`
3. Tags the schema version as `schema-v<schema-version>` (if schema changed)
4. Pushes both tags to the remote

**Publishing is deferred.** When ready to publish crates to crates.io:

```bash
# Publish only public crates (in dependency order)
cargo publish -p citum-edtf
cargo publish -p citum-schema-data
cargo publish -p citum-schema-style
cargo publish -p citum-schema
cargo publish -p citum-migrate
cargo publish -p citum-engine

# Schema is not published to crates.io; it is versioned via git tags
```

## Repository Settings

To enable the release pipeline, ensure:

1. **Branch Protection on `main`**:
   - Require status checks before merge
   - Require at least 1 approving review (if enforced by your team)

2. **Auto-Merge Settings**:
   - Enabled in repo settings
   - Allow squash merge (preferred for release PRs)

3. **Secrets** (for future publishing):
   - Add `CARGO_REGISTRY_TOKEN` to repo secrets
   - Token should have publish scopes for the crates.io registry
   - Only enable publishing step when ready (currently disabled)

4. **Dependency Security**:
   - Enable vulnerability alerts and Dependabot security updates
   - Keep the daily `Dependency Security` workflow active

## Crate Visibility

### Public Library Crates (Published to crates.io)

These crates are published when the release workflow runs:
- `citum-schema`
- `citum-schema-data`
- `citum-schema-style`
- `citum-migrate`
- `citum-edtf`
- `citum-engine`

Each has a descriptive `description` field in its `Cargo.toml` and inherits workspace metadata (`repository`, `homepage`, `authors`).

### Internal Crates (Not Published)

These crates are marked `publish = false` in their `Cargo.toml`:
- `csl-legacy`: CSL 1.0 XML parser (internal use only)
- `citum` (citum-cli): CLI binary (distributed separately)
- `citum-server`: JSON-RPC server (distributed separately)
- `citum-analyze`: Analysis and testing tools (internal use only)
- `citum-pdf`: Typst PDF rendering (internal; may be published later)
- `citum_store`: Configuration/cache storage (internal; may be published later)
- `citum-bindings`: Language bindings (internal; published separately as language-specific packages)

## Troubleshooting

**Release PR fails to create:**
1. Check that the merged PR is not from `release/next`
2. Verify the commit message follows conventional commit format
3. Check workflow logs under `.github/workflows/release.yml` for details

**Release PR is not created or updated:**
1. Verify the release workflow has `pull-requests: write` and `contents: write`
2. Confirm `RELEASE_TOKEN` is available and has repo write permissions
3. Check whether the release trigger inferred `should-release=false`

**Release PR updates but the release workflow fails:**
1. Open the `Refresh coverage audit evidence` step and repair the reported audit input or generator error
2. Push the repair to `main`; the next serialized release run rebuilds the PR from the latest main branch
3. Use a manual workflow dispatch with `release-pr` selected only when no new merge will trigger a retry

**Tag not created after PR merges:**
1. Ensure the `auto-tag` job has `contents:write` permission
2. Check that the release PR was merged from `release/next` branch

## See Also

- `CLAUDE.md`: Citum project instructions document the versioning signals
- `release.toml`: cargo-release configuration
- `scripts/infer-release-bump.py`: bump inference logic
