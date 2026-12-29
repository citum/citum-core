#!/usr/bin/env python3
"""Regression tests for release workflow invariants."""

from __future__ import annotations

import hashlib
import io
import os
import re
import subprocess
import tarfile
import tempfile
import textwrap
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parent.parent
WORKFLOW_PATH = REPO_ROOT / ".github/workflows/release.yml"
CI_WORKFLOW_PATH = REPO_ROOT / ".github/workflows/ci.yml"
DEPENDENCY_SECURITY_WORKFLOW_PATH = (
    REPO_ROOT / ".github/workflows/dependency-security.yml"
)
RELEASE_CONFIG_PATH = REPO_ROOT / "release.toml"
SCHEMA_LIB = REPO_ROOT / "crates/citum-schema-style/src/version.rs"
INSTALL_SCRIPT = REPO_ROOT / "scripts/install.sh"
PUBLISH_CRATES_SCRIPT = REPO_ROOT / "scripts/publish-crates.sh"
BUILD_JSR_SCRIPT = REPO_ROOT / "scripts/build-jsr-package.sh"
JSR_README_SOURCE = REPO_ROOT / "crates/citum-bindings/README-JSR.md"


class ReleaseWorkflowTests(unittest.TestCase):
    """Ensure release workflow semantics stay aligned with policy."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.workflow = WORKFLOW_PATH.read_text(encoding="utf-8")
        cls.ci_workflow = CI_WORKFLOW_PATH.read_text(encoding="utf-8")
        cls.dependency_security_workflow = (
            DEPENDENCY_SECURITY_WORKFLOW_PATH.read_text(encoding="utf-8")
        )
        cls.release_config = RELEASE_CONFIG_PATH.read_text(encoding="utf-8")
        cls.install_script = INSTALL_SCRIPT.read_text(encoding="utf-8")
        cls.publish_crates_script = PUBLISH_CRATES_SCRIPT.read_text(encoding="utf-8")
        cls.build_jsr_script = BUILD_JSR_SCRIPT.read_text(encoding="utf-8")
        cls.jsr_readme_source = JSR_README_SOURCE.read_text(encoding="utf-8")
        release_pr = re.search(
            r"\n  release-pr:\n(?P<block>.*?)(?=\n  [a-zA-Z0-9_-]+:|\Z)",
            cls.workflow,
            flags=re.DOTALL,
        )
        if release_pr is None:
            raise AssertionError("release-pr job not found")
        cls.release_pr = release_pr.group("block")

    def test_release_branch_is_always_release_next(self) -> None:
        self.assertIn('echo "branch=release/next"', self.workflow)
        self.assertNotIn('echo "branch=main"', self.workflow)

    def test_release_pr_is_always_enabled(self) -> None:
        self.assertIn('echo "create_pr=true"', self.workflow)
        self.assertNotIn('echo "create_pr=false"', self.workflow)

    def test_cargo_release_does_not_use_metadata_flag_for_commit_message(self) -> None:
        bump_workspace_block = re.search(
            r"- name: Bump workspace version.*?cargo release .*?\n",
            self.workflow,
            flags=re.DOTALL,
        )
        self.assertIsNotNone(bump_workspace_block)
        assert bump_workspace_block is not None
        self.assertNotIn(" -m ", bump_workspace_block.group(0))

    def test_release_config_does_not_hardcode_changelog_output(self) -> None:
        self.assertNotIn('"git-cliff", "-o", "CHANGELOG.md"', self.release_config)

    def test_publish_crates_dry_run_accepts_current_dependency_gap_wording(self) -> None:
        """Cargo may report unpublished internal deps as version selection gaps."""
        self.assertIn(
            "failed to select a version for the requirement \\`$crate =",
            self.publish_crates_script,
        )
        self.assertIn(
            "candidate versions found which didn't match",
            self.publish_crates_script,
        )
        self.assertIn(
            "no matching package named \\`$crate\\` found",
            self.publish_crates_script,
        )

    def test_jsr_package_license_uses_jsr_supported_identifier(self) -> None:
        self.assertIn('"license": "MIT"', self.build_jsr_script)
        self.assertNotIn('"license": "(MIT OR Apache-2.0)"', self.build_jsr_script)
        self.assertNotIn('"license": "MIT OR Apache-2.0"', self.build_jsr_script)

    def test_jsr_package_uses_package_specific_readme(self) -> None:
        self.assertIn("crates/citum-bindings/README-JSR.md", self.build_jsr_script)
        self.assertNotIn('cp "$REPO_ROOT/README.md"', self.build_jsr_script)
        self.assertIn("# @citum/engine", self.jsr_readme_source)
        self.assertIn("Package metadata is `MIT` for JSR compatibility", self.jsr_readme_source)

    def test_publish_jsr_tag_job_uses_oidc_and_publishes(self) -> None:
        publish_jsr = re.search(
            r"\n  publish-jsr:\n(?P<block>.*?)(?=\n  [a-zA-Z0-9_-]+:|\Z)",
            self.workflow,
            flags=re.DOTALL,
        )
        self.assertIsNotNone(publish_jsr)
        assert publish_jsr is not None
        block = publish_jsr.group("block")

        self.assertIn("startsWith(github.ref, 'refs/tags/v')", block)
        self.assertIn("inputs.command == 'publish-jsr'", block)
        self.assertNotIn("needs: build", block)
        self.assertIn("id-token: write", block)
        self.assertIn("run: ./scripts/build-jsr-package.sh", block)
        self.assertIn('node-version: "24"', block)
        self.assertIn("denoland/setup-deno@22d081ff2d3a40755e97629de92e3bcbfa7cf2ed", block)
        self.assertIn("node scripts/test-jsr-package.mjs", block)
        self.assertIn("deno run --allow-read scripts/test-jsr-package.mjs", block)
        self.assertIn("node scripts/test-jsr-package-browser.mjs", block)
        self.assertIn("run: ./scripts/validate-registry-catalog.sh", block)
        self.assertIn("working-directory: target/jsr/citum", block)
        self.assertIn("run: npx --yes jsr publish --dry-run", block)
        self.assertRegex(
            block,
            r"- name: Publish to JSR[\s\S]*?run: npx --yes jsr publish",
            "publish-jsr must include a real publish step after dry-run",
        )

    def test_release_workflow_has_manual_publish_recovery_commands(self) -> None:
        self.assertIn("- recover-release", self.workflow)
        self.assertIn("- publish-jsr", self.workflow)
        self.assertIn("- publish-crates", self.workflow)

    def test_release_pr_refreshes_style_versions_and_registry_pins(self) -> None:
        self.assertIn("python3 scripts/sync-style-versions.py", self.workflow)
        self.assertIn("python3 scripts/pin-registry-sources.py", self.workflow)

    def test_release_pr_jobs_are_serialized_without_cancelling_active_work(self) -> None:
        self.assertRegex(
            self.release_pr,
            r"concurrency:\s+group: release-pr\s+cancel-in-progress: false",
        )

    def test_release_pr_regenerates_from_latest_main_and_refreshes_inference(self) -> None:
        fetch = self.release_pr.index(
            '"+refs/heads/main:refs/remotes/origin/main"'
        )
        checkout = self.release_pr.index(
            'git checkout -B "${{ steps.config.outputs.branch }}"'
        )
        infer = self.release_pr.index("- name: Refresh release inputs from latest main")
        semver = self.release_pr.index("- name: Semver safety check")
        self.assertLess(fetch, checkout)
        self.assertLess(checkout, infer)
        self.assertLess(infer, semver)
        self.assertIn("refs/remotes/origin/main", self.release_pr)
        self.assertIn("if: steps.infer.outputs.code-changed == 'true'", self.release_pr)
        self.assertIn('LEVEL="${{ steps.infer.outputs.level }}"', self.release_pr)
        self.assertIn("if: steps.infer.outputs.schema-changed == 'true'", self.release_pr)

    def test_dependency_security_runs_daily_and_on_manual_dispatch(self) -> None:
        workflow = self.dependency_security_workflow
        self.assertIn('cron: "17 9 * * *"', workflow)
        self.assertRegex(workflow, r"\n  workflow_dispatch:\s*\n")
        self.assertIn("permissions:\n  contents: read", workflow)
        self.assertIn("cargo audit --deny warnings --no-yanked", workflow)
        self.assertIn(
            "cargo deny check advisories licenses bans sources",
            workflow,
        )

    def test_release_pr_commits_registry_pins_before_clean_worktree_audits(self) -> None:
        """Coverage baselines must run after release-only registry edits are committed."""
        text = self.release_pr
        pin = text.index("python3 scripts/pin-registry-sources.py")
        pin_commit = text.index('chore(release): pin registry sources')
        audit = text.index("node scripts/refresh-style-coverage-audits.js")
        self.assertLess(pin, pin_commit)
        self.assertLess(pin_commit, audit)

    def test_schema_release_repins_coverage_manifests(self) -> None:
        audit = re.search(
            r"- name: Refresh coverage audit evidence.*?(?=\n      - name:|\Z)",
            self.release_pr,
            flags=re.DOTALL,
        )
        self.assertIsNotNone(audit)
        assert audit is not None
        block = audit.group(0)
        self.assertIn("npm ci --prefix scripts", block)
        self.assertNotIn("npm install --prefix scripts", block)
        self.assertIn('if [ "${{ steps.infer.outputs.schema-changed }}" = "true" ]', block)
        self.assertIn("MANIFEST_ARGS+=(--update-manifest)", block)
        self.assertIn('"${MANIFEST_ARGS[@]}"', block)

    def test_audit_failure_updates_release_pr_before_failing_job(self) -> None:
        audit = self.release_pr.index("- name: Refresh coverage audit evidence")
        push = self.release_pr.index("- name: Push release branch")
        upsert = self.release_pr.index("- name: Create or update release PR")
        report = self.release_pr.index("- name: Report coverage audit failure")
        self.assertLess(audit, push)
        self.assertLess(push, upsert)
        self.assertLess(upsert, report)
        self.assertRegex(
            self.release_pr,
            r"- name: Refresh coverage audit evidence\s+id: coverage-audits\s+continue-on-error: true",
        )
        self.assertIn("if: steps.coverage-audits.outcome == 'failure'", self.release_pr)

    def test_release_branch_push_and_pr_upsert_are_race_safe(self) -> None:
        self.assertIn("git push --force-with-lease origin", self.release_pr)
        self.assertNotIn("git push -f origin", self.release_pr)
        self.assertIn("BODY_FILE=\"$RUNNER_TEMP/release-pr-body.md\"", self.release_pr)
        self.assertIn('--body-file "$BODY_FILE"', self.release_pr)
        pr_list = re.search(r"EXISTING=\$\(gh pr list.*?\)", self.release_pr, flags=re.DOTALL)
        self.assertIsNotNone(pr_list)
        assert pr_list is not None
        self.assertNotIn("|| true", pr_list.group(0))

    def test_ci_executes_the_staged_jsr_package_in_all_supported_runtimes(self) -> None:
        release_dry_runs = re.search(
            r"\n  release-dry-runs:\n(?P<block>.*?)(?=\n  [a-zA-Z0-9_-]+:|\Z)",
            self.ci_workflow,
            flags=re.DOTALL,
        )
        self.assertIsNotNone(release_dry_runs)
        assert release_dry_runs is not None
        block = release_dry_runs.group("block")
        self.assertIn('node-version: "24"', block)
        self.assertIn("node scripts/test-jsr-package.mjs", block)
        self.assertIn("deno run --allow-read scripts/test-jsr-package.mjs", block)
        self.assertIn("node scripts/test-jsr-package-browser.mjs", block)
        self.assertIn("run: ./scripts/validate-registry-catalog.sh", block)

    def release_job(self, name: str) -> str:
        match = re.search(
            rf"^  {re.escape(name)}:\n(.*?)(?=^  [\w-]+:|\Z)",
            self.workflow,
            flags=re.MULTILINE | re.DOTALL,
        )
        self.assertIsNotNone(match, f"{name} job not found")
        assert match is not None
        return match.group(1)

    def test_recovery_publishers_require_the_full_matrix_and_checkout_one_commit(self) -> None:
        build = self.release_job("build")
        self.assertIn("needs: release-source", build)
        self.assertIn("REF_NAME: ${{ needs.release-source.outputs.tag }}", build)
        targets = re.findall(r"^\s+- target: (\S+)$", build, re.MULTILINE)
        self.assertCountEqual(
            targets,
            [
                "x86_64-unknown-linux-musl",
                "aarch64-unknown-linux-musl",
                "x86_64-unknown-linux-gnu",
                "aarch64-apple-darwin",
                "x86_64-pc-windows-msvc",
            ],
        )

        release = self.release_job("release")
        self.assertIn("TAG: ${{ needs.release-source.outputs.tag }}", release)
        self.assertIn("--verify-tag", release)

        for name in ("build", "release", "publish-crates"):
            with self.subTest(job=name):
                job = self.release_job(name)
                self.assertIn("ref: ${{ needs.release-source.outputs.sha }}", job)
                if name != "build":
                    self.assertIn("needs: [release-source, build]", job)

    def test_dispatch_commands_gate_the_expected_publishers(self) -> None:
        for name, commands in {
            "release-source": {"recover-release", "publish-crates"},
            "release": {"recover-release"},
            "publish-crates": {"recover-release", "publish-crates"},
            "publish-jsr": {"publish-jsr"},
        }.items():
            with self.subTest(job=name):
                job = self.release_job(name)
                condition = re.search(r"^    if: \|\n((?:^      .*\n)+)", job, re.MULTILINE)
                self.assertIsNotNone(condition)
                assert condition is not None
                self.assertIn("startsWith(github.ref, 'refs/tags/v')", condition.group(1))
                self.assertEqual(
                    set(re.findall(r"inputs.command == '([^']+)'", condition.group(1))),
                    commands,
                )

    def test_recovery_resolves_an_existing_tag_once_and_rejects_invalid_input(self) -> None:
        source = self.release_job("release-source")
        script = textwrap.dedent(source.split("        run: |\n", 1)[1])
        sha = "309bb982116caf14a00909e758ec4f00b8f5f739"
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            gh = root / "gh"
            gh.write_text(
                '#!/bin/bash\nprintf "%s\\n" "$@" >> "$GH_CALLS"\n'
                '[[ "$2" == "repos/citum/citum-core/commits/refs/tags/v0.86.0" ]] || exit 1\n'
                f'printf "%s\\n" {sha}\n',
                encoding="utf-8",
            )
            gh.chmod(0o755)
            for tag, expected_calls, valid in (
                ("", False, False),
                ("main", False, False),
                ("v0.86.0-rc.1", False, False),
                ("v00.86.0", False, False),
                ("v0.86.1", True, False),
                ("v0.86.0", True, True),
            ):
                with self.subTest(tag=tag):
                    calls = root / "calls"
                    output = root / "output"
                    calls.unlink(missing_ok=True)
                    output.unlink(missing_ok=True)
                    result = subprocess.run(
                        ["bash", "-c", script],
                        env={
                            **os.environ,
                            "PATH": f"{root}{os.pathsep}{os.environ['PATH']}",
                            "EVENT": "workflow_dispatch",
                            "COMMAND": "recover-release",
                            "RELEASE_REF": tag,
                            "GITHUB_REPOSITORY": "citum/citum-core",
                            "GITHUB_OUTPUT": str(output),
                            "GH_CALLS": str(calls),
                        },
                        capture_output=True,
                        text=True,
                    )
                    self.assertEqual(result.returncode, 0 if valid else 1, result.stdout)
                    self.assertEqual(calls.exists(), expected_calls)
                    if expected_calls:
                        self.assertEqual(
                            calls.read_text().splitlines(),
                            ["api", f"repos/citum/citum-core/commits/refs/tags/{tag}", "--jq", ".sha"],
                        )
                    if valid:
                        self.assertEqual(output.read_text(), f"tag={tag}\nsha={sha}\n")
                    else:
                        self.assertFalse(output.exists())

    def test_existing_github_release_stops_before_creating_or_uploading(self) -> None:
        release = self.release_job("release")
        script = textwrap.dedent(
            release.split("      - name: Create release\n", 1)[1].split("        run: |\n", 1)[1]
        )
        mock_gh = 'gh() { [[ "$*" == "release view v0.86.0 --json tagName" ]]; }\n'
        result = subprocess.run(
            ["bash", "-c", mock_gh + script],
            env={**os.environ, "TAG": "v0.86.0"},
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 1)
        self.assertEqual(
            result.stdout.strip(),
            "::error::A GitHub Release already exists for v0.86.0. Use publish-crates for crates.io recovery.",
        )

    def test_release_binary_matrix_drops_intel_macos_but_keeps_windows(self) -> None:
        self.assertNotIn("target: x86_64-apple-darwin", self.workflow)
        self.assertIn("target: aarch64-apple-darwin", self.workflow)
        self.assertIn("target: x86_64-pc-windows-msvc", self.workflow)

    def test_release_binary_matrix_keeps_only_x86_64_gnu_migrate_target(self) -> None:
        """rusty_v8 (citum-migrate's V8 dep) has no musl prebuilt but does
        have an x86_64 gnu one — see issue #1054. The matrix must retain that
        target without requiring the unsupported ARM GNU V8 link."""
        self.assertIn("target: x86_64-unknown-linux-gnu", self.workflow)
        self.assertNotIn("target: aarch64-unknown-linux-gnu", self.workflow)
        # musl targets must still be present — they remain the default for
        # citum/citum-server.
        self.assertIn("target: x86_64-unknown-linux-musl", self.workflow)
        self.assertIn("target: aarch64-unknown-linux-musl", self.workflow)

    def test_installer_fetches_migrate_from_x86_64_gnu_fallback_on_musl(self) -> None:
        """install.sh must not silently drop citum-migrate on Linux; it
        should fetch the binary from the gnu tarball instead (issue #1054)."""
        self.assertIn("migrate_fallback_target", self.install_script)
        self.assertIn("x86_64-unknown-linux-gnu", self.install_script)
        self.assertNotIn("aarch64-unknown-linux-gnu", self.install_script)
        self.assertIn("fetch_tarball", self.install_script)
        self.assertIn('if [ -n "$MIGRATE_TARGET" ]; then', self.install_script)
        # The graceful degrade path (gnu fetch itself unavailable) must
        # remain, so a stale/offline mirror doesn't hard-fail the install.
        self.assertIn("cargo install citum-migrate --locked", self.install_script)

    def test_installer_does_not_map_intel_macos_to_missing_tarball(self) -> None:
        self.assertNotIn('echo "x86_64-apple-darwin"', self.install_script)
        self.assertIn("prebuilt Intel macOS binaries are no longer shipped", self.install_script)
        self.assertIn("cargo install citum --locked", self.install_script)
        self.assertIn("cargo install citum-server --locked", self.install_script)
        self.assertIn('arm64)               echo "aarch64-apple-darwin"', self.install_script)
        self.assertIn("sysctl.proc_translated", self.install_script)

    def test_crate_changelogs_are_absent(self) -> None:
        tracked = subprocess.run(
            ["git", "ls-files", "crates/*/CHANGELOG.md"],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            check=True,
        )
        existing_tracked = [
            path
            for path in tracked.stdout.splitlines()
            if (REPO_ROOT / path).exists()
        ]

        self.assertEqual(existing_tracked, [])

    def test_schema_tag_steps_do_not_use_heredoc(self) -> None:
        """Heredoc closing delimiters can gain indentation via YAML processing,
        causing 'unexpected EOF' shell errors. Both schema-tag steps must use
        a plain command instead of a Python heredoc to extract the version."""
        schema_tag_blocks = re.findall(
            r"- name: Tag schema release when schema changed.*?(?=\n      -|\Z)",
            self.workflow,
            flags=re.DOTALL,
        )
        self.assertTrue(schema_tag_blocks, "Expected at least one 'Tag schema release' step")
        for block in schema_tag_blocks:
            self.assertNotIn("<<'PY'", block, "Python heredoc found in schema tag step")
            self.assertNotIn("python3 -", block, "Python heredoc invocation found in schema tag step")
            self.assertIn("STYLE_SCHEMA_VERSION", block, "Step must reference STYLE_SCHEMA_VERSION")

    def test_schema_version_sed_pattern_extracts_correctly(self) -> None:
        """The sed command used in auto-tag must extract the correct version
        from the actual lib.rs file on disk."""
        result = subprocess.run(
            [
                "sed",
                "-n",
                r"s/.*STYLE_SCHEMA_VERSION: \&str = \"\([^\"]*\)\".*/\1/p",
                str(SCHEMA_LIB),
            ],
            capture_output=True,
            text=True,
            check=True,
        )
        version = result.stdout.strip()
        self.assertRegex(
            version,
            r"^\d+\.\d+\.\d+$",
            f"sed did not extract a valid semver from {SCHEMA_LIB}; got: {version!r}",
        )


class InstallerTests(unittest.TestCase):
    """Exercise installer component selection against a local fake release."""

    version = "9.9.9"
    musl_target = "x86_64-unknown-linux-musl"
    gnu_target = "x86_64-unknown-linux-gnu"

    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)
        self.release_dir = self.root / "release"
        self.release_dir.mkdir()
        self.bin_dir = self.root / "bin"
        self.bin_dir.mkdir()
        self.curl_log = self.root / "curl.log"
        self._write_tarball(self.musl_target, ("citum", "citum-server"))
        self._write_tarball(self.gnu_target, ("citum-migrate",))
        self._write_checksum_manifest()
        self._write_fake_curl()

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def _tarball_name(self, target: str) -> str:
        return f"citum-{self.version}-{target}.tar.gz"

    def _write_tarball(self, target: str, components: tuple[str, ...]) -> None:
        archive = self.release_dir / self._tarball_name(target)
        stage = f"citum-{self.version}-{target}"
        with tarfile.open(archive, "w:gz") as tar:
            for component in components:
                contents = f"fixture {component}\n".encode()
                info = tarfile.TarInfo(f"{stage}/{component}")
                info.mode = 0o755
                info.size = len(contents)
                tar.addfile(info, fileobj=io.BytesIO(contents))

    def _write_checksum_manifest(self) -> None:
        lines = []
        for archive in sorted(self.release_dir.glob("*.tar.gz")):
            digest = hashlib.sha256(archive.read_bytes()).hexdigest()
            lines.append(f"{digest}  {archive.name}\n")
        (self.release_dir / "SHA256SUMS").write_text("".join(lines), encoding="utf-8")

    def _write_fake_curl(self) -> None:
        curl = self.bin_dir / "curl"
        curl.write_text(
            "#!/usr/bin/env sh\n"
            "set -eu\n"
            "output=\n"
            "url=\n"
            "while [ \"$#\" -gt 0 ]; do\n"
            "  case \"$1\" in\n"
            "    --output) output=\"$2\"; shift 2 ;;\n"
            "    *) url=\"$1\"; shift ;;\n"
            "  esac\n"
            "done\n"
            "name=${url##*/}\n"
            "printf '%s\\n' \"$name\" >> \"$CURL_LOG\"\n"
            "cp \"$FAKE_RELEASE/$name\" \"$output\"\n",
            encoding="utf-8",
        )
        curl.chmod(0o755)

    def _run_installer(
        self, *args: str, components: str | None = None
    ) -> tuple[subprocess.CompletedProcess[str], Path]:
        install_dir = self.root / f"install-{'-'.join(args) or components or 'default'}"
        environment = os.environ | {
            "CITUM_VERSION": self.version,
            "CITUM_INSTALL_DIR": str(install_dir),
            "FAKE_RELEASE": str(self.release_dir),
            "CURL_LOG": str(self.curl_log),
            "PATH": f"{self.bin_dir}:{os.environ['PATH']}",
        }
        if components is not None:
            environment["CITUM_COMPONENTS"] = components
        result = subprocess.run(
            ["sh", str(INSTALL_SCRIPT), *args],
            cwd=REPO_ROOT,
            env=environment,
            capture_output=True,
            text=True,
        )
        return result, install_dir

    def test_components_option_installs_all_with_gnu_migrate_fallback(self) -> None:
        result, install_dir = self._run_installer("--components", "all")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            sorted(path.name for path in install_dir.iterdir()),
            ["citum", "citum-migrate", "citum-server"],
        )
        self.assertIn(self._tarball_name(self.gnu_target), self.curl_log.read_text())

    def test_components_option_overrides_environment_selection(self) -> None:
        result, install_dir = self._run_installer(
            "--components=citum-server", components="citum"
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual([path.name for path in install_dir.iterdir()], ["citum-server"])

    def test_environment_component_selection_remains_supported(self) -> None:
        result, install_dir = self._run_installer(components="citum,citum-migrate")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            sorted(path.name for path in install_dir.iterdir()),
            ["citum", "citum-migrate"],
        )

    def test_malformed_options_fail_without_downloading(self) -> None:
        for args, message in (
            (("--components",), "--components requires a value"),
            (("--unknown",), "unknown option: --unknown"),
        ):
            with self.subTest(args=args):
                result, _ = self._run_installer(*args)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(message, result.stderr)
                self.assertFalse(self.curl_log.exists())

    def test_help_explains_cli_component_selection_without_downloading(self) -> None:
        result, _ = self._run_installer("--help")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("--components <list>", result.stdout)
        self.assertIn("sh -s -- --components all", result.stdout)
        self.assertFalse(self.curl_log.exists())


if __name__ == "__main__":
    unittest.main()
