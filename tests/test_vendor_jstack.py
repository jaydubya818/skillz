import importlib.util
from pathlib import Path

import pytest


ROOT = Path(__file__).parents[1]
SPEC = importlib.util.spec_from_file_location(
    "vendor_jstack", ROOT / "scripts" / "vendor_jstack.py"
)
vendor_jstack = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(vendor_jstack)


def source_skill(tmp_path, metadata):
    skill = tmp_path / "principle-test-behavior-not-implementation"
    (skill / "agents").mkdir(parents=True)
    (skill / "SKILL.md").write_text(
        "---\nname: principle-test-behavior-not-implementation\n"
        "description: Test observable behavior.\nuser-invocable: false\n---\n"
        "Test through the public API.\n"
    )
    if metadata is not None:
        (skill / "agents" / "openai.yaml").write_text(metadata)
    return skill


@pytest.mark.parametrize("value", ["false", "true"])
def test_generated_metadata_preserves_source_invocation_policy(tmp_path, value):
    skill = source_skill(tmp_path, f"policy:\n  allow_implicit_invocation: {value}\n")
    vendor_jstack.normalize_skill(skill, version="0.9.177", commit="a" * 40)
    output = (skill / "agents" / "openai.yaml").read_text()
    assert "interface:" in output
    assert f"${skill.name}" in output
    assert f"policy:\n  allow_implicit_invocation: {value}\n" in output


def test_absent_source_policy_does_not_disable_discovery(tmp_path):
    skill = source_skill(tmp_path, None)
    vendor_jstack.normalize_skill(skill, version="0.9.177", commit="a" * 40)
    assert "policy:" not in (skill / "agents" / "openai.yaml").read_text()


@pytest.mark.parametrize(
    "metadata",
    [
        "policy:\n  allow_implicit_invocation: perhaps\n",
        "policy:\n  allow_implicit_invocation: false\n  unknown: true\n",
        "interface:\n  display_name: Upstream title\n",
    ],
)
def test_unreviewed_source_metadata_stops_import(tmp_path, metadata):
    skill = source_skill(tmp_path, metadata)
    with pytest.raises(ValueError, match="Codex metadata"):
        vendor_jstack.normalize_skill(skill, version="0.9.177", commit="a" * 40)
