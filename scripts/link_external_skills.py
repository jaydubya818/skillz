#!/usr/bin/env python3
"""Clone reviewed external skill sources and link their skills into agent runtimes.

The sources stay outside this repository. Each one is checked out at the commit
recorded in vendor/external-skills.json, and a source whose checkout has moved
to another commit is reported and left unlinked until the manifest is updated.
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys


REPO_ROOT = Path(__file__).resolve().parent.parent
MANIFEST = REPO_ROOT / "vendor" / "external-skills.json"
DEFAULT_HARNESSES = ("claude", "codex")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Link reviewed external skills without overwriting existing skills."
    )
    parser.add_argument("--manifest", type=Path, default=MANIFEST, help="manifest to apply")
    parser.add_argument("--home", type=Path, default=Path.home(), help="home directory for ~ paths")
    parser.add_argument("--dry-run", action="store_true", help="print actions without writing")
    return parser.parse_args(argv)


def expand(value: str, home: Path) -> Path:
    return home / value[2:] if value.startswith("~/") else Path(value)


def head_commit(checkout: Path) -> str:
    result = subprocess.run(
        ["git", "-C", str(checkout), "rev-parse", "HEAD"],
        capture_output=True, text=True, check=True,
    )
    return result.stdout.strip()


def clone_at(repo: str, commit: str, checkout: Path) -> None:
    checkout.mkdir(parents=True)
    for command in (
        ["git", "init", "--quiet"],
        ["git", "remote", "add", "origin", repo],
        ["git", "fetch", "--quiet", "--depth", "1", "origin", commit],
        ["git", "checkout", "--quiet", "--detach", "FETCH_HEAD"],
    ):
        subprocess.run(command, cwd=checkout, check=True)


class Linker:
    def __init__(self, dry_run: bool) -> None:
        self.dry_run = dry_run
        self.lines: list[str] = []
        self.problems = 0

    def report(self, status: str, detail: str, problem: bool = False) -> None:
        self.lines.append(f"{status:<9} {detail}")
        self.problems += problem

    def link(self, source: Path, destination: Path, label: str) -> None:
        if destination.is_symlink() or destination.exists():
            if os.path.realpath(destination) == os.path.realpath(source):
                self.report("ok", label)
            else:
                self.report("conflict", f"{label}: {destination} is not a link to {source}", True)
            return
        if not self.dry_run:
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.symlink_to(source)
        self.report("link" if self.dry_run else "linked", label)

    def materialize(self, markdown: Path, skill_dir: Path, label: str) -> None:
        target = skill_dir / "SKILL.md"
        content = markdown.read_bytes()
        if target.is_file() and target.read_bytes() == content:
            return
        if not self.dry_run:
            skill_dir.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content)
        self.report("generate" if self.dry_run else "generated", label)


def apply(manifest: dict, home: Path, dry_run: bool) -> Linker:
    linker = Linker(dry_run)
    sources_dir = expand(manifest["sources_dir"], home)
    targets = {name: expand(path, home) for name, path in manifest["targets"].items()}

    for source in manifest["sources"]:
        checkout = sources_dir / source["id"]
        if not checkout.exists():
            if dry_run:
                linker.report("clone", f"{source['repo']} at {source['commit'][:12]}")
            else:
                clone_at(source["repo"], source["commit"], checkout)
                linker.report("cloned", f"{source['repo']} at {source['commit'][:12]}")
        elif head_commit(checkout) != source["commit"]:
            linker.report(
                "drift",
                f"{source['id']} is not at reviewed commit {source['commit'][:12]}; "
                "review upstream and update the manifest before linking",
                True,
            )
            continue

        flat = source.get("layout") == "flat-markdown"
        present = checkout.exists()
        for skill in source["linked"]:
            name = skill["name"]
            origin = checkout / skill["path"]
            if present and not (origin if flat else origin / "SKILL.md").is_file():
                linker.report("missing", f"{source['id']}/{skill['path']} has no skill", True)
                continue
            if flat:
                skill_dir = sources_dir / "_generated" / source["id"] / name
                if present:
                    linker.materialize(origin, skill_dir, f"{source['id']}/{name}")
            else:
                skill_dir = origin
            for harness in skill.get("harnesses", source.get("harnesses", DEFAULT_HARNESSES)):
                linker.link(skill_dir, targets[harness] / name, f"{harness}/{name}")

    codex_skills = expand(manifest["codex_skills_dir"], home)
    for name in manifest.get("codex_to_claude", []):
        if (codex_skills / name / "SKILL.md").is_file():
            linker.link(codex_skills / name, targets["claude"] / name, f"claude/{name} (from Codex)")
        else:
            linker.report("skip", f"claude/{name}: not installed in {codex_skills}")
    return linker


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    manifest = json.loads(args.manifest.read_text())
    try:
        linker = apply(manifest, args.home, args.dry_run)
    except (OSError, subprocess.CalledProcessError) as error:
        print(f"link_external_skills: {error}", file=sys.stderr)
        return 1
    for line in linker.lines:
        print(line)
    return 1 if linker.problems else 0


if __name__ == "__main__":
    sys.exit(main())
