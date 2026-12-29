# Releasing Citum

This file documents how Citum releases work. Most of the pipeline is
automated by `.github/workflows/release.yml`; the human review points
are marked explicitly.

## What ships, where

| Channel | Format | Audience |
|---|---|---|
| **crates.io** | 13 published crates (see list below) | Rust developers (`cargo install citum`, library users) |
| **JSR** | `@citum/engine` WASM + TypeScript package | JavaScript, TypeScript, Deno, and browser integrations |
| **GitHub Releases** | Cross-platform tarballs + `SHA256SUMS` + `install.sh` | End-users (`curl ... \| sh`), distro packagers |

Out of scope for now (deliberately): Homebrew tap, npm wrapper, Docker
image. Each can be added later as an additional job that consumes the
GitHub Release artifacts or WASM package already produced.

### Published crates (13)

| Order | Crate | Notes |
|---|---|---|
| 1 | `citum-edtf` | Leaf — Extended Date/Time Format parser |
| 2 | `citum-resolver-api` | Leaf — style resolution interfaces |
| 3 | `csl-legacy` | Leaf — CSL 1.0 parsers (infrastructure) |
| 4 | `citum-schema-data` | Bibliographic data schema |
| 5 | `citum-schema-style` | Style schema |
| 6 | `citum-schema` | Facade re-exporting `-data` + `-style` |
| 7 | `citum-refs` | Reference data loading and parsing |
| 8 | `citum-engine` | Core citation processor |
| 9 | `citum-io` | I/O + format conversion |
| 10 | `citum_store` | Style + reference storage |
| 11 | `citum-migrate` | CSL 1.0 → Citum migration |
| 12 | `citum-server` | JSON-RPC server (binary: `citum-server`) |
| 13 | `citum` | CLI (binary: `citum`) |

Publish order matters because each crate's dependents need it
available on crates.io. `scripts/publish-crates.sh` enforces the
order and is idempotent: re-running after partial failure skips
already-published versions.

## Cut a release

The release is automated end-to-end. Day-to-day, the work is:

1. **Merge conventional commits to `main`.** The `detect` and
   `release-pr` jobs in `release.yml` watch every PR merge and open
   (or update) a `release/next` PR with the inferred version bump.

2. **Review the `release/next` PR.** It bumps `[workspace.package].version`,
   regenerates schemas (if relevant), and updates the changelog via
   `git-cliff`. Land it when you're ready to release.

3. **Watch the tag-push pipeline.** Merging `release/next` triggers
   the `auto-tag` job, which pushes `v<x.y.z>` (and `schema-v<x.y.z>`
   when the schema changed). The tag push fans out to:

   - `build` (~10–15 min, parallel matrix across five targets)
   - `release` (~1 min, gated on `build`) — creates the GitHub Release
     with tarballs + `SHA256SUMS` + `install.sh`
   - `publish-crates` (~5 min, gated on `build`) — runs
     `scripts/publish-crates.sh` against `CARGO_REGISTRY_TOKEN`
   - `publish-jsr` (~5 min, runs independently) — builds the WASM/TypeScript
     package and publishes `@citum/engine` to JSR using GitHub OIDC

4. **Verify** (described in [§ Post-release verification](#post-release-verification)).

## What fires on tag push

| Job | Trigger | Time | Notes |
|---|---|---|---|
| `build` | `push: tags: ["v*"]` | ~15 min | x86_64-musl, aarch64-musl, x86_64-gnu, aarch64-darwin, and x86_64-windows. Uses `cross` for aarch64-musl. |
| `release` | `needs: build` | ~1 min | Aggregates per-target `.sha256` into one `SHA256SUMS`; uploads tarballs + `install.sh` to GitHub Release. |
| `publish-crates` | `needs: build` | ~5 min | Idempotent; safe to re-run from the Actions UI. |
| `publish-jsr` | `push: tags: ["v*"]` | ~5 min | Uses JSR trusted publishing via GitHub OIDC. |

The pre-existing `detect` / `release-pr` / `auto-tag` jobs are gated
on `pull_request` events and don't fire on tag push — there's no
overlap.

## Post-release verification

After the tag-push pipeline completes:

```sh
# Library install (Rust developers):
cargo install citum --locked
cargo install citum-server --locked

# End-user install (everyone):
curl -fsSL https://github.com/citum/citum-core/releases/latest/download/install.sh | sh

# Sanity:
citum --version
citum-server --version

# JavaScript/WASM package:
# Verify https://jsr.io/@citum/engine shows the new version.
```

The install script verifies the SHA256 of the downloaded tarball
against the release's `SHA256SUMS` before extracting; a checksum
mismatch aborts before any files are written.

GitHub Release tarballs support Apple Silicon macOS only. Intel macOS
users should install from source:

```sh
cargo install citum --locked
cargo install citum-server --locked
```

## First-time setup (one-time, before the very first release)

### crates.io first publish and `citum` name claim

1. **crates.io account.** Sign in at https://crates.io via GitHub and
   verify the account email address.

2. **First-use API token.** crates.io → Account → API Tokens → Generate,
   with scopes `publish-new` + `publish-update`. Save the value.

3. **GitHub secret.** Repo Settings → Secrets and variables → Actions
   → New repository secret named `CARGO_REGISTRY_TOKEN` (GitHub
   secret names accept only uppercase letters, digits, and
   underscores — no hyphens).

4. **Pre-publish supporting crates.** Before the `citum` name becomes
   available, publish every internal dependency in order:

   ```sh
   CARGO_REGISTRY_TOKEN=... ./scripts/publish-crates.sh --skip citum
   ```

5. **Claim `citum`.** At the availability window from crates.io support,
   repeatedly attempt only the final CLI crate. The real source of truth
   is `cargo publish`; do not rely on the web UI or API cache alone.

   ```sh
   until CARGO_REGISTRY_TOKEN=... ./scripts/publish-crates.sh --only citum; do
     date
     sleep 60
   done
   ```

6. **GitHub team.** Confirm `https://github.com/orgs/citum/teams/cargo-release`
   exists (create if not). After the first publish completes, run locally:

   ```sh
   for c in citum-edtf citum-resolver-api csl-legacy \
            citum-schema-data citum-schema-style citum-schema \
            citum-refs citum-engine citum-io citum_store \
            citum-migrate citum-server citum; do
     cargo owner --add github:citum:cargo-release "$c"
   done
   ```

7. **Rotate the token.** Generate a fresh crates.io
   token scoped to just those 13 crate names (no `publish-new` —
   they all exist now), replace the GitHub secret, and revoke the
   original wide-scope token.

### JSR first publish

1. **JSR account, scope, and package.** Sign in at https://jsr.io, then
   open https://jsr.io/new. JSR creates scopes from the package-publish
   form: in the **Scope** selector, choose the existing `citum` scope if
   it is listed, or choose the create-new-scope option and enter `citum`.
   Then set the package name to `engine`, producing `@citum/engine`.
   This is not a token setup step.

2. **Trusted publishing.** In the JSR package settings, link the package
   to the GitHub repository `citum/citum-core` and allow publishing from
   the release workflow. The workflow uses GitHub OIDC (`id-token: write`)
   and does not need a JSR token secret.

3. **First publish.** The tag workflow runs `scripts/build-jsr-package.sh`,
   validates with `npx --yes jsr publish --dry-run`, then publishes from
   `target/jsr/citum`.

## Recovery

If a release build fails or GitHub cancels it before a runner picks it up,
re-run that job in the original tag workflow. GitHub reuses the successful
builds and runs the dependent publishing jobs.

```sh
gh run rerun --repo citum/citum-core --job <job-id>
```

If the original run can no longer be retried, dispatch the **Release** workflow
from `main` with `command=recover-release` and `release_ref` set to the existing
`vX.Y.Z` tag. The workflow resolves that tag to a commit, rebuilds all five
targets, then publishes the GitHub Release and crates.io packages. JSR has its
own `publish-jsr` command.

```sh
gh workflow run release.yml --repo citum/citum-core --ref main \
  -f command=recover-release -f release_ref=v0.86.0
```

If the GitHub Release already exists, use `command=publish-crates` with the
same `release_ref` to recover crates.io only. The full build matrix is required
for either command. Verify the GitHub Release has the five tarballs,
`SHA256SUMS`, and `install.sh`. Verify that each crate in the publisher's list
is available on crates.io at the release version.

| Failure | Recovery |
|---|---|
| `publish-crates` partial fail | Re-run the job from the Actions UI. The script's idempotency check skips already-published versions. |
| `publish-jsr` fail before publish | Fix the package build or JSR trusted-publishing settings, then re-run the job from the Actions UI. |
| Bad release tarball | `gh release delete v<x.y.z> --cleanup-tag`, fix the issue, re-tag and let the workflow re-run. |
| Bad crate published | `cargo yank --version <x.y.z> <crate>`. **Cannot un-yank with the same version**; bump to the next version and re-publish. |
| Tag pushed before workflow updated | Land the workflow fix on `main`, then dispatch `recover-release` for the existing tag. |

## Locally dry-run a publish

```sh
./scripts/publish-crates.sh --dry-run
./scripts/publish-crates.sh --dry-run --skip citum
./scripts/publish-crates.sh --dry-run --only citum
```

Does no uploads. Before the first real publish, the leaf crates
(`citum-edtf`, `citum-resolver-api`, `csl-legacy`) verify cleanly.
Dependent crates report the expected "no matching package … found"
registry gap for internal dependencies; the script treats that as a
dry-run-only note and continues. In production, each successful publish
makes the next dependent's version available.

## Locally dry-run the JSR package

```sh
./scripts/build-jsr-package.sh
cd target/jsr/citum
npx --yes jsr publish --dry-run
```

The generated package is intentionally staged under `target/`; wasm-pack
output is not committed.

## Locally dry-run a binary build

```sh
./scripts/release-binary.sh aarch64-apple-darwin v0.52.0
ls release-out/aarch64-apple-darwin/
```

Produces the tarball + `.sha256` exactly as the CI matrix would. Useful
when changing build flags or adding new bundled files.

## Locally test the installer

```sh
# Against a release that exists:
CITUM_INSTALL_DIR=/tmp/citum-test ./scripts/install.sh
/tmp/citum-test/citum --version

# Against a specific release:
CITUM_VERSION=v0.52.0 CITUM_INSTALL_DIR=/tmp/citum-test ./scripts/install.sh
```
