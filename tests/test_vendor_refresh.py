"""Exercise refresh failures without changing the existing skill collection."""

import argparse
import hashlib
import json
from pathlib import Path

import pytest

from test_addyosmani_skills import load_script


def snapshot(root):
    return {p.relative_to(root).as_posix(): p.read_bytes()
            for p in root.rglob("*") if p.is_file()}


def test_builder_transform_failure_preserves_existing_collection(tmp_path, monkeypatch):
    vendor = load_script("vendor_builderio")
    source = tmp_path / "source"
    root = tmp_path / "destination"
    names = {"an", "factory"}
    for name in names:
        for parent, body in ((source, "new source"), (root, "existing local copy")):
            skill = parent / "skills" / name
            skill.mkdir(parents=True)
            (skill / "SKILL.md").write_text(f"---\nname: {name}\ndescription: example\n---\n{body}\n")
    (source / "LICENSE").write_text("test license\n")
    (root / "vendor").mkdir()
    manifest = root / "vendor/builderio.json"
    manifest.write_text(json.dumps({"imported": sorted(names)}))
    (root / ".mcp.json").write_text('{"mcpServers": {"existing": {}}}\n')
    before = snapshot(root)
    monkeypatch.setattr(vendor, "ROOT", root)
    monkeypatch.setattr(vendor, "DESTINATION", root / "skills")
    monkeypatch.setattr(vendor, "MANIFEST", manifest)
    monkeypatch.setattr(vendor, "MCP_CONFIG", root / ".mcp.json")
    monkeypatch.setattr(vendor, "EXPECTED_SKILLS", names)
    monkeypatch.setattr(vendor, "parse_args", lambda: argparse.Namespace(source=source, replace=True))
    values = {("remote", "get-url", "origin"): "https://github.com/BuilderIO/skills",
              ("status", "--porcelain"): "",
              ("rev-parse", "HEAD"): getattr(vendor, "REVISION", "0" * 40)}
    monkeypatch.setattr(vendor, "git_value", lambda source, *args: values[args])

    def fail_transform(*args):
        raise ValueError("changed resource anchor")

    monkeypatch.setattr(vendor, "package_shared_resources", fail_transform)
    with pytest.raises(ValueError, match="changed resource anchor"):
        vendor.main()
    assert snapshot(root) == before


def test_matt_transform_failure_preserves_existing_collection(tmp_path, monkeypatch):
    vendor = load_script("vendor_mattpocock")
    source = tmp_path / "source"
    root = tmp_path / "destination"
    names = {"ask-matt", "tdd"}
    for name in names:
        source_skill = source / "skills" / name
        source_skill.mkdir(parents=True)
        (source_skill / "SKILL.md").write_text(f"---\nname: {name}\ndescription: example\n---\nnew source\n")
        destination = root / "skills" / f"mattpocock-{name}"
        destination.mkdir(parents=True)
        (destination / "SKILL.md").write_text("existing local copy\n")
    (source / "LICENSE").write_text("test license\n")
    (root / "vendor").mkdir()
    hashes = {p.relative_to(source).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
              for p in source.rglob("*") if p.is_file()}
    (root / "vendor/mattpocock.json").write_text(json.dumps({"source_sha256": hashes}))
    before = snapshot(root)
    monkeypatch.setattr(vendor, "DESCRIPTIONS", {name: "Example skill description" for name in names})
    monkeypatch.setattr(vendor.subprocess, "check_output", lambda command, **kwargs:
                        vendor.REVISION + "\n" if "rev-parse" in command else "")
    original = vendor.port_markdown

    def fail_second_skill(text, name, names):
        if name == "tdd":
            raise ValueError("changed markdown anchor")
        return original(text, name, names)

    monkeypatch.setattr(vendor, "port_markdown", fail_second_skill)
    with pytest.raises(ValueError, match="changed markdown anchor"):
        vendor.vendor(source, root)
    assert snapshot(root) == before


def test_plain_matt_skill_reference_keeps_its_namespace():
    vendor = load_script("vendor_mattpocock")
    assert vendor.namespace("Write MR descriptions with the `pr` skill.", {"pr"}) == (
        "Write MR descriptions with the `mattpocock-pr` skill."
    )
    assert vendor.namespace("Read the `pr` field.", {"pr"}) == "Read the `pr` field."
