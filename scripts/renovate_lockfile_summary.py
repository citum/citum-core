"""Summarize Cargo lockfile changes in the body of a Renovate pull request."""

import json
import os
import re
import subprocess
import tomllib
from collections import defaultdict
from dataclasses import dataclass


LOCKFILES = ("Cargo.lock", "fuzz/Cargo.lock")
START = "<!-- citum-renovate-lockfile-summary:start -->"
END = "<!-- citum-renovate-lockfile-summary:end -->"
SUMMARY_BLOCK = re.compile(rf"\A{START}\r?\n.*?\r?\n{END}\r?\n\r?\n", re.DOTALL)
VERSION = re.compile(r"(\d+)\.(\d+)\.(\d+)(-[0-9A-Za-z.-]+)?(?:\+[0-9A-Za-z.-]+)?")
PATCH = "Patch"


@dataclass(frozen=True)
class Change:
    name: str
    source: str
    old: str | None
    new: str | None
    kind: str


def package_versions(lockfile):
    packages = defaultdict(set)
    for package in tomllib.loads(lockfile)["package"]:
        name, version = package["name"], package["version"]
        if not re.fullmatch(r"[A-Za-z0-9_-]+", name) or not VERSION.fullmatch(version):
            raise ValueError("Invalid Cargo package name or version")
        packages[name, package.get("source", "")].add(version)
    return packages


def version_change(old, new):
    before, after = VERSION.fullmatch(old), VERSION.fullmatch(new)
    major, minor, patch = map(int, before.groups()[:3])
    new_major, new_minor, new_patch = map(int, after.groups()[:3])
    if major != new_major or (major == 0 and minor != new_minor):
        return "Cargo compatibility boundary"
    if major == minor == 0 and patch != new_patch:
        return "Cargo compatibility boundary"
    if before[4] or after[4]:
        return "Prerelease change"
    if minor != new_minor:
        return "Minor version change"
    if new_patch > patch:
        return PATCH
    if new_patch < patch:
        return "Downgrade"
    return "Build metadata change"


def compare_lockfiles(before, after):
    old_packages, new_packages = package_versions(before), package_versions(after)
    for name, source in old_packages.keys() | new_packages.keys():
        previous, current = old_packages[name, source], new_packages[name, source]
        removed, added = previous - current, current - previous
        if len(removed) == len(added) == 1:
            old, new = removed.pop(), added.pop()
            yield Change(name, source, old, new, version_change(old, new))
            continue

        for version in sorted(added):
            kind = "Additional version" if len(current) > 1 else "Added package version"
            yield Change(name, source, None, version, kind)
        for version in sorted(removed):
            yield Change(name, source, version, None, "Removed package version")


def render_summary(lockfiles):
    paths_by_change = defaultdict(list)
    for path, (before, after) in lockfiles.items():
        for change in compare_lockfiles(before, after):
            paths_by_change[change].append(path)

    lines = ["## Cargo lockfile changes", ""]
    if not paths_by_change:
        lines.append("No package versions changed in the Cargo lockfiles.")
        return "\n".join(lines)

    patch_count = sum(change.kind == PATCH for change in paths_by_change)
    review_count = len(paths_by_change) - patch_count
    lines.extend([
        f"**Other package changes** {review_count} · **Patch upgrades** {patch_count}",
        "",
        "| Package | Previous | New | Review cue | Lockfiles |",
        "| --- | --- | --- | --- | --- |",
    ])
    changes = sorted(
        paths_by_change,
        key=lambda change: (change.kind == PATCH, change.name, change.source, change.old or "", change.new or ""),
    )
    for change in changes:
        old = f"`{change.old}`" if change.old else "—"
        new = f"`{change.new}`" if change.new else "—"
        paths = ", ".join(f"`{path}`" for path in sorted(paths_by_change[change]))
        lines.append(f"| `{change.name}` | {old} | {new} | {change.kind} | {paths} |")
    return "\n".join(lines)


def with_summary(body, summary):
    renovate_body = SUMMARY_BLOCK.sub("", body, count=1)
    return f"{START}\n{summary}\n{END}\n\n{renovate_body}"


def github_api(endpoint, *, raw=False, body=None):
    command = ["gh", "api", endpoint]
    if raw:
        command.extend(["-H", "Accept: application/vnd.github.raw+json"])
    if body is not None:
        command.extend(["--method", "PATCH", "--input", "-"])
    response = subprocess.run(command, input=body, capture_output=True, text=True, check=False)
    if response.returncode:
        raise RuntimeError(f"GitHub API request failed for {endpoint} (exit {response.returncode})")
    return response.stdout if raw else json.loads(response.stdout)


def eligible(pr, repository):
    branch = pr["head"]["ref"]
    return (
        pr["state"] == "open"
        and pr["user"]["login"] == "renovate[bot]"
        and (pr["head"]["repo"] or {}).get("full_name") == repository
        and pr["base"]["ref"] == "main"
        and (
            branch == "renovate/lock-file-maintenance"
            or branch.startswith("renovate/lock-file-maintenance-")
        )
    )


def update_summary(repository, number):
    repo = f"repos/{repository}"
    endpoint = f"{repo}/pulls/{number}"
    pr = github_api(endpoint)

    for _ in range(3):
        if not eligible(pr, repository):
            return
        base, head = pr["base"]["sha"], pr["head"]["sha"]
        merge_base = github_api(f"{repo}/compare/{base}...{head}")["merge_base_commit"]["sha"]
        lockfiles = {
            path: tuple(
                github_api(f"{repo}/contents/{path}?ref={sha}", raw=True)
                for sha in (merge_base, head)
            )
            for path in LOCKFILES
        }
        summary = render_summary(lockfiles)

        # Renovate can rebase or rewrite its body while we are reading the lockfiles.
        pr = github_api(endpoint)
        if not eligible(pr, repository):
            return
        if (pr["base"]["sha"], pr["head"]["sha"]) != (base, head):
            continue
        original = pr["body"] or ""
        updated = with_summary(original, summary)
        if updated != original:
            github_api(endpoint, body=json.dumps({"body": updated}))
            print(f"Updated Cargo lockfile summary on PR #{number}")
        return

    raise RuntimeError("PR commits changed repeatedly while calculating the Cargo lockfile summary")


if __name__ == "__main__":
    with open(os.environ["GITHUB_EVENT_PATH"], encoding="utf-8") as event_file:
        event = json.load(event_file)
    update_summary(os.environ["GITHUB_REPOSITORY"], int(event["number"]))
