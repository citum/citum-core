"""Regression tests for Renovate's Cargo lockfile PR summaries."""

import json
import unittest
from unittest.mock import patch

from renovate_lockfile_summary import END, START, render_summary, update_summary, with_summary


REPOSITORY = "citum/citum-core"
ENDPOINT = f"repos/{REPOSITORY}/pulls/1338"
BODY = "This PR refreshes locks.\n\n- [ ] <!-- rebase-check -->Retry\n"


def lockfile(*packages):
    return "\n".join(
        f'[[package]]\nname = "{name}"\nversion = "{version}"\nsource = "{source}"\n'
        for name, version, source in packages
    )


def pr(body=BODY, *, login="renovate[bot]", head="head"):
    return {
        "state": "open",
        "user": {"login": login},
        "base": {"ref": "main", "sha": "base"},
        "head": {
            "ref": "renovate/lock-file-maintenance-cargo-deps",
            "repo": {"full_name": REPOSITORY},
            "sha": head,
        },
        "body": body,
    }


class SummaryTests(unittest.TestCase):
    def test_groups_changes_and_surfaces_review_cues_before_patches(self):
        before = lockfile(("aaa", "1.0.0", "registry"), ("pxfm", "0.1.30", "registry"))
        after = lockfile(
            ("aaa", "1.0.1", "registry"), ("pxfm", "0.1.30", "registry"),
            ("pxfm", "0.2.0", "registry"),
        )
        summary = render_summary({"Cargo.lock": (before, after), "fuzz/Cargo.lock": (before, after)})
        patch_row = "| `aaa` | `1.0.0` | `1.0.1` | Patch | `Cargo.lock`, `fuzz/Cargo.lock` |"
        extra_row = "| `pxfm` | — | `0.2.0` | Additional version | `Cargo.lock`, `fuzz/Cargo.lock` |"
        self.assertIn("**Other package changes** 1 · **Patch upgrades** 1", summary)
        self.assertEqual(summary.count(patch_row), 1)
        self.assertLess(summary.index(extra_row), summary.index(patch_row))

    def test_uses_cargo_compatibility_boundaries(self):
        before = lockfile(("foo", "0.1.5", "registry"), ("bar", "0.0.1", "registry"))
        after = lockfile(("foo", "0.2.0", "registry"), ("bar", "0.0.2", "registry"))
        summary = render_summary({"Cargo.lock": (before, after)})
        self.assertIn("| `foo` | `0.1.5` | `0.2.0` | Cargo compatibility boundary |", summary)
        self.assertIn("| `bar` | `0.0.1` | `0.0.2` | Cargo compatibility boundary |", summary)

    def test_ambiguous_pairs_and_source_changes_are_additions_and_removals(self):
        before = lockfile(
            ("foo", "1.0.0", "registry"), ("foo", "2.0.0", "registry"), ("bar", "1.0.0", "git"),
        )
        after = lockfile(
            ("foo", "1.1.0", "registry"), ("foo", "2.1.0", "registry"), ("bar", "1.0.1", "registry"),
        )
        summary = render_summary({"Cargo.lock": (before, after)})
        self.assertEqual(summary.count("| Removed package version |"), 3)
        self.assertEqual(summary.count("| Additional version |"), 2)
        self.assertIn("| `bar` | — | `1.0.1` | Added package version |", summary)

    def test_preserves_renovate_body_when_replacing_summary(self):
        original = with_summary(BODY, "Old summary")
        updated = with_summary(original, "New summary")
        self.assertEqual(updated, f"{START}\nNew summary\n{END}\n\n{BODY}")
        self.assertEqual(with_summary(updated, "New summary"), updated)


class UpdateTests(unittest.TestCase):
    @patch("renovate_lockfile_summary.github_api")
    def test_rereads_and_restores_renovate_body(self, api):
        before = lockfile(("foo", "1.0.0", "registry"))
        after = lockfile(("foo", "1.0.1", "registry"))
        rewritten = BODY.replace("refreshes locks", "refreshes both locks")
        api.side_effect = [
            pr(with_summary(BODY, "Old summary")),
            {"merge_base_commit": {"sha": "merge"}},
            before, after, before, after,
            pr(rewritten),
            {},
        ]
        update_summary(REPOSITORY, 1338)
        args, kwargs = api.call_args
        self.assertEqual(args, (ENDPOINT,))
        updated = json.loads(kwargs["body"])["body"]
        self.assertTrue(updated.endswith(rewritten))
        self.assertEqual(updated.count(START), 1)
        self.assertIn("| `foo` | `1.0.0` | `1.0.1` | Patch |", updated)
        paths = [call.args[0] for call in api.call_args_list]
        self.assertIn(f"repos/{REPOSITORY}/contents/fuzz/Cargo.lock?ref=merge", paths)

    @patch("renovate_lockfile_summary.github_api")
    def test_leaves_current_summary_alone(self, api):
        unchanged = lockfile(("foo", "1.0.0", "registry"))
        summary = "## Cargo lockfile changes\n\nNo package versions changed in the Cargo lockfiles."
        current = pr(with_summary(BODY, summary))
        api.side_effect = [
            current, {"merge_base_commit": {"sha": "merge"}},
            unchanged, unchanged, unchanged, unchanged, current,
        ]
        update_summary(REPOSITORY, 1338)
        self.assertEqual(api.call_count, 7)

    @patch("renovate_lockfile_summary.github_api")
    def test_skips_other_authors(self, api):
        api.return_value = pr(login="other")
        update_summary(REPOSITORY, 1338)
        api.assert_called_once_with(ENDPOINT)

    @patch("renovate_lockfile_summary.github_api")
    def test_recomputes_summary_when_head_changes_during_calculation(self, api):
        before = lockfile(("foo", "1.0.0", "registry"))
        stale = lockfile(("foo", "1.0.1", "registry"))
        latest = lockfile(("foo", "1.0.2", "registry"))
        current = pr(head="rebased")
        api.side_effect = [
            pr(), {"merge_base_commit": {"sha": "merge"}},
            before, stale, before, stale, current,
            {"merge_base_commit": {"sha": "merge"}},
            before, latest, before, latest, current,
            {},
        ]
        update_summary(REPOSITORY, 1338)
        writes = [json.loads(call.kwargs["body"])["body"] for call in api.call_args_list if "body" in call.kwargs]
        self.assertEqual(len(writes), 1)
        self.assertIn("| `foo` | `1.0.0` | `1.0.2` | Patch |", writes[0])

    @patch("renovate_lockfile_summary.github_api")
    def test_leaves_body_alone_if_lockfile_cannot_be_parsed(self, api):
        valid = lockfile(("foo", "1.0.0", "registry"))
        api.side_effect = [
            pr(), {"merge_base_commit": {"sha": "merge"}},
            valid, "invalid TOML", valid, valid,
        ]
        with self.assertRaises(ValueError):
            update_summary(REPOSITORY, 1338)
        self.assertTrue(all("body" not in call.kwargs for call in api.call_args_list))
