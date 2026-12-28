---
# csl26-drtv
title: Fix dependencies and complete Renovate automation
status: in-progress
type: bug
priority: high
created_at: 2026-11-14T17:01:18Z
updated_at: 2026-12-28T19:59:21Z
---

Patch four affected lockfile packages and repair Renovate configuration and future update coverage.

- [x] Apply targeted security updates
- [x] Repair Renovate warning and enable OSV and daily lockfile maintenance
- [x] Add strict pinned configuration validation in CI
- [x] Validate audit, dependency policy, Rust gate, workflow security, and Renovate dry run
- [x] Prepare review and verify PR CI
- [ ] Verify hosted Renovate configuration after merge

## Validation evidence

- just pre-commit: passed; fmt and clippy clean, 2,838 tests passed.
- cargo audit --deny warnings --no-yanked: passed.
- cargo deny check advisories licenses bans sources: passed with existing policy warnings.
- Renovate 44.239.1 strict repository validation on Node 24.15.0: passed.
- actionlint 1.7.12 and zizmor 1.23.1: passed for the new workflow.
- Read-only extraction found 199 Cargo dependency references across 19 manifests and confirmed daily maintenance, immediate security PRs, Monday routine updates, and automerge disabled.
- Hosted verification remains pending merge.

Authenticated Renovate lookup completed and exercised OSV scanning. OSV reported GHSA-98p4-xjmm-8mfh for gix 0.83.0 after skipping an invalid version event; GitHub confirms only gix <0.62 is affected, so no suppression or extra dependency update was added. See https://github.com/advisories/GHSA-98p4-xjmm-8mfh.

Pre-push policy also exposed the pre-existing invalid Renovate deps commit scope. Cargo, lockfile maintenance, and security updates now inherit the allowed tooling scope; Actions retain ci.

## Security review follow-up

PR #1309 passed all applicable CI checks on ca5496c7, but code scanning reported ref-version-mismatch in the setup-node annotation. The existing SHA is verified against upstream v6.4.0; changing the floating v6 comment to v6.4.0 resolves the mismatch without changing executed code. The follow-up is validated with authenticated online zizmor and actionlint, then PR checks are watched again. Hosted Renovate verification remains pending merge.

## CI installer reliability

The documentation hygiene run failed before linting because the SHA-pinned alint action defaults its binary to latest, which calls an unauthenticated GitHub releases API and received HTTP 403. Pin both alint consumers to binary v0.22.1, matching the earlier successful CI run, so installation skips that lookup. Fold the setup-node annotation correction and installer fix into the original implementation commit as requested.

Pinned alint v0.22.1 installation succeeded with SHA-256 verification and no latest-release API request. Its repository check passed all 29 rules. Actionlint passed all changed workflows. Online zizmor found no issues in the new validator workflow; the two existing workflows have identical baseline findings before and after the version input changes (42 each, zero introduced).


## November 23 RustSec follow-up

- [x] Upgrade gix to 0.91.0 and remove the affected heapless 0.8.0 from the workspace lockfile.
- [x] Update url to 2.5.9 in the workspace and fuzz lockfiles.
- [x] Verify both lockfiles with cargo audit and pass cargo deny.
- [x] Verify the hosted dependency audit on main after merge.

The gix upgrade resolves faster-hex 2.0.0 without its optional heapless
dependency. Remove the existing RUSTSEC-2026-0186 exception from both
audit configurations because the lockfile already contains a patched
memmap2 release.


## Cargo bundle compatibility

- [x] Restore dependency resolution for the Typst, reqwest and Specta upgrades.
- [x] Verify embedded Deno parity with the updated runtime.
- [x] Generate and type-check TypeScript declarations using the public exporter.
- [x] Compile a one-page PDF and verify the retained Typst source.
- [ ] Verify the repaired Cargo bundle in hosted PR checks.

The post-merge dependency audit passed on main at 429d7969 in run
45214241231. The superseded URL update in PR #1318 is closed.

## December 5 lockfile maintenance CI failure

PR #1327 passed Rust CI, Security Audit, and Release Dry Runs. Both
Commit Policy setup and zizmor online auditing encountered access failures
for the third-party alint action repository. CI now installs the same alint
version from its attested PyPI wheel, pinned by SHA-256.

- [ ] Verify Commit Policy, Docs Hygiene, and zizmor on the CI repair PR.
- [ ] Verify all applicable checks on Renovate PR #1327 after rebasing onto the repair.


## December 9 Renovate failures

- [x] Pin the citeproc oracle and install scripts dependencies from a committed npm lockfile in CI.
- [x] Update yanked Serde packages in both lockfiles and pass their audits and dependency policy.
- [x] Isolate Deno and require dashboard approval for the coupled Specta upgrade. Strict Renovate configuration validation passed.
- [x] Verify the GB/T 7714 comparison and coverage audit with the pinned oracle. GB/T exact parity is 240/276, the existing baseline, and the published 0.84.1 binary regenerates the registered audit byte for byte.
- [x] Verify the regenerated Actions and lockfile maintenance PRs and Cargo grouping after merge. PRs #1330 and #1333 passed CI and merged. Renovate closed #1331, split Deno into a scheduled update, and listed Specta for dashboard approval.


Local verification passed the full core-quality baseline check and `just pre-commit` (2,839 tests). The source-built CLI verified coverage freshness and GB/T exact parity.


PR #1334 surfaced a release workflow test that still required an unlocked npm install. Updated the assertion for npm ci. All 48 Python tests and the hook regression tests passed.


## Scripts dependency security fixes

- [x] Combine the js-yaml 4.3.2 and fast-uri 3.1.9 fixes from Dependabot PRs #1335 and #1336 under an accepted commit.
- [ ] Verify the replacement security PR and GitHub alerts after merge.

## Renovate PR body summaries

- [x] Add package files and references to routine dependency PR tables.
- [x] Generate a Cargo lockfile summary in Renovate PR bodies and replay PR #1338.
- [ ] After merge, verify a hosted Renovate lockfile PR shows one current summary and retains the rebase checkbox.


## Routine Renovate queue and build cost

- [x] Limit routine work to one PR and inherited branch slot. Allow new
  packages and Actions on any run, refresh stale branches, and keep manual
  merging, daily lockfile maintenance, and immediate security updates.
- [x] Validate with Renovate 44.239.1 on Node 24.15.0. Authenticated local
  lookup found 334 dependencies across 30 files and seven candidate branches.
  Exercised the pinned limit and package-rule functions for an empty and
  occupied queue, security bypass, Deno isolation and Specta approval.
  All nine lockfile summary tests passed.
- [ ] After rollout, observe an in-place version bump, rebase onto main,
  and the next routine PR after maintainer merge.

On 2026-12-22, Rust CI job 157644538394 restored about 1.5 GB and took
8m08s including 5m19s for optimized test compilation and 8s running tests.
The main push job 157660135682 took 10m25s including 6m10s compiling tests.
Fidelity job 157660002125 took 4m27s including about 27s restoring 2 GB,
with 429 Rust cache hits and 38 misses. Its workload differs from Rust CI.
V8 cleanup took 2–4s. Those logs do not isolate V8 compilation time.

A local two-job, offline citum-edtf all-features test with incremental
compilation off used an isolated source copy and Cargo timings. Cold runs
took 17.62s with Cargo and 16.01s with sccache 0.23.0. Restoring a complete
target tree took under 0.5s including tests in both cases. Adding one
test took 2.26s and 2.07s respectively, including 0.20s linking each.
An empty target with warm sccache took 11.11s (7 hits, 2 misses).
Single samples on this crate cannot establish a workspace-wide speedup.
Keep Cargo pending a matched all-feature CI comparison.


## Rust 1.101 CI repair for #1348 and #1350

- [x] Trace both failures to deprecated_attributes_without_since in
  citum-migrate and verify v0.25.1 first shipped both deprecations.
- [x] Pass Rust 1.101 just pre-commit (2,852 tests) and regenerate schemas
  with no generated diff. Simplify the analyzer fallback and move two
  test modules intact to satisfy the remaining Clippy diagnostics.
- [ ] Verify hosted checks for the shared fix.
- [ ] Confirm both automated PRs refresh after the fix lands.


PR #1351 passed Clippy and exposed a rustdoc failure in the legacy
parser. Link model::Style explicitly to crate::model::Style. Workspace
documentation with all features and just pre-commit both passed locally.


## Release PR Renovate validator

PR #1350 failed before validation when npm could not resolve
`@aws-sdk/xml-builder@^3.972.46`. Run strict validation in Renovate
44.239.1’s official digest-pinned image with networking disabled.

- [ ] Verify hosted Renovate validation on the release PR.
