import importlib.util
import json
from pathlib import Path
import re

import pytest


ROOT = Path(__file__).parents[1]
SCRIPT = ROOT / "scripts" / "link_external_skills.py"
SPEC = importlib.util.spec_from_file_location("link_external_skills", SCRIPT)
assert SPEC and SPEC.loader
LINKER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(LINKER)
MANIFEST = json.loads((ROOT / "vendor" / "external-skills.json").read_text())
COMMIT = "a" * 40


def test_manifest_pins_attributes_and_explains_every_source():
    assert MANIFEST["schema"] == "linked-agent-skills/v1"
    assert set(MANIFEST["targets"]) == {"claude", "codex"}
    ids = [source["id"] for source in MANIFEST["sources"]]
    assert len(ids) == len(set(ids))
    for source in MANIFEST["sources"]:
        assert source["repo"].startswith("https://github.com/")
        assert re.fullmatch(r"[0-9a-f]{40}", source["commit"])
        assert source["license"]
        if not source["linked"]:
            assert source["note"].startswith("Reference only.")
        for reason in source.get("excluded", {}).values():
            assert reason.strip()


def test_manifest_never_links_two_skills_with_one_name_into_a_runtime():
    seen = {"claude": set(MANIFEST["codex_to_claude"]), "codex": set()}
    assert len(seen["claude"]) == len(MANIFEST["codex_to_claude"])
    for source in MANIFEST["sources"]:
        for skill in source["linked"]:
            for harness in skill.get("harnesses", source.get("harnesses", ["claude", "codex"])):
                assert skill["name"] not in seen[harness], f"{harness}/{skill['name']} linked twice"
                seen[harness].add(skill["name"])


def test_linked_names_do_not_collide_with_this_collection():
    collection = {path.parent.name for path in (ROOT / "skills").glob("*/SKILL.md")}
    linked = {skill["name"] for source in MANIFEST["sources"] for skill in source["linked"]}
    assert not (linked | set(MANIFEST["codex_to_claude"])) & collection


@pytest.fixture
def setup(tmp_path, monkeypatch):
    home = tmp_path / "home"
    sources = home / "sources"
    folder = sources / "folder-source" / "skills" / "alpha"
    folder.mkdir(parents=True)
    (folder / "SKILL.md").write_text("---\nname: alpha\ndescription: test\n---\n")
    flat = sources / "flat-source"
    flat.mkdir(parents=True)
    (flat / "beta.md").write_text("---\nname: beta\ndescription: test\n---\n")
    codex_only = home / ".codex" / "skills" / "gamma"
    codex_only.mkdir(parents=True)
    (codex_only / "SKILL.md").write_text("---\nname: gamma\ndescription: test\n---\n")
    manifest = {
        "sources_dir": "~/sources",
        "targets": {"claude": "~/.claude/skills", "codex": "~/.agents/skills"},
        "codex_skills_dir": "~/.codex/skills",
        "codex_to_claude": ["gamma", "absent"],
        "sources": [
            {"id": "folder-source", "repo": "https://github.com/example/folder", "commit": COMMIT,
             "linked": [{"name": "alpha", "path": "skills/alpha"}]},
            {"id": "flat-source", "repo": "https://github.com/example/flat", "commit": COMMIT,
             "layout": "flat-markdown", "harnesses": ["codex"],
             "linked": [{"name": "beta", "path": "beta.md"}]},
        ],
    }
    monkeypatch.setattr(LINKER, "head_commit", lambda checkout: COMMIT)
    return home, manifest


def test_links_every_runtime_and_a_second_run_changes_nothing(setup):
    home, manifest = setup
    first = LINKER.apply(manifest, home, dry_run=False)
    assert first.problems == 0
    alpha = home / "sources" / "folder-source" / "skills" / "alpha"
    assert (home / ".claude" / "skills" / "alpha").resolve() == alpha.resolve()
    assert (home / ".agents" / "skills" / "alpha").resolve() == alpha.resolve()
    beta = home / ".agents" / "skills" / "beta" / "SKILL.md"
    assert beta.read_text() == (home / "sources" / "flat-source" / "beta.md").read_text()
    assert not (home / ".claude" / "skills" / "beta").exists()
    assert (home / ".claude" / "skills" / "gamma").resolve() == (home / ".codex" / "skills" / "gamma").resolve()
    assert any(line.startswith("skip") and "absent" in line for line in first.lines)

    second = LINKER.apply(manifest, home, dry_run=False)
    assert second.problems == 0
    assert not [line for line in second.lines if line.startswith(("linked", "generated", "cloned"))]


def test_an_existing_skill_with_the_same_name_is_never_replaced(setup):
    home, manifest = setup
    existing = home / ".claude" / "skills" / "alpha"
    existing.mkdir(parents=True)
    (existing / "SKILL.md").write_text("mine\n")
    result = LINKER.apply(manifest, home, dry_run=False)
    assert result.problems == 1
    assert any(line.startswith("conflict") for line in result.lines)
    assert not existing.is_symlink()
    assert (existing / "SKILL.md").read_text() == "mine\n"


def test_a_checkout_off_the_reviewed_commit_is_not_linked(setup, monkeypatch):
    home, manifest = setup
    monkeypatch.setattr(LINKER, "head_commit", lambda checkout: "b" * 40)
    result = LINKER.apply(manifest, home, dry_run=False)
    assert result.problems == 2
    assert not (home / ".claude" / "skills" / "alpha").exists()
    assert not (home / ".agents" / "skills" / "beta").exists()


def test_a_skill_missing_upstream_is_reported_not_linked(setup):
    home, manifest = setup
    manifest["sources"][0]["linked"].append({"name": "removed", "path": "skills/removed"})
    result = LINKER.apply(manifest, home, dry_run=False)
    assert result.problems == 1
    assert any(line.startswith("missing") for line in result.lines)
    assert not (home / ".claude" / "skills" / "removed").is_symlink()


def test_dry_run_writes_nothing_and_does_not_clone(setup, monkeypatch):
    home, manifest = setup
    manifest["sources"].append({
        "id": "new-source", "repo": "https://github.com/example/new", "commit": COMMIT,
        "linked": [{"name": "delta", "path": "skills/delta"}],
    })

    def refuse(*args):
        raise AssertionError("dry run must not clone")

    monkeypatch.setattr(LINKER, "clone_at", refuse)
    result = LINKER.apply(manifest, home, dry_run=True)
    assert any(line.startswith("clone") for line in result.lines)
    assert not (home / ".claude").exists()
    assert not (home / ".agents").exists()
    assert not (home / "sources" / "new-source").exists()


def test_cli_exits_nonzero_when_anything_needs_attention(setup, tmp_path, capsys):
    home, manifest = setup
    (home / ".claude" / "skills" / "alpha").mkdir(parents=True)
    path = tmp_path / "manifest.json"
    path.write_text(json.dumps(manifest))
    assert LINKER.main(["--manifest", str(path), "--home", str(home)]) == 1
    assert "conflict" in capsys.readouterr().out
