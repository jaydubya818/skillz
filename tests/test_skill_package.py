import json
from pathlib import Path
import re
import subprocess
import sys


ROOT = Path(__file__).parents[1]
SKILLS = ROOT / "skills"
RELEASE_VERSION = "2.9.0"
CORE_SKILLS = {
    "before-and-after",
    "code-structure",
    "evidence-driven-testing",
    "greploop",
    "greploop-apps",
    "mission-control-delivery",
    "new-feature",
    "unslop",
}


def expected_skills() -> set[str]:
    jstack = json.loads((ROOT / "vendor" / "jstack.json").read_text())
    builderio = json.loads((ROOT / "vendor" / "builderio.json").read_text())
    addyosmani = json.loads((ROOT / "vendor" / "addyosmani.json").read_text())
    davidondrej = json.loads((ROOT / "vendor" / "davidondrej.json").read_text())
    mattpocock = json.loads((ROOT / "vendor" / "mattpocock.json").read_text())
    assert jstack["schema"] == "vendored-agent-skills/v1"
    assert builderio["schema"] == "vendored-agent-skills/v1"
    assert jstack["excluded"] == {
        "unslop": "the collection keeps its existing enhanced definition",
        "statechart": "deferred: optional TLA+ visualization toolchain needs separate qualification",
        "ketchup-video": "deferred: video recap depends on host media and presentation tooling",
    }
    assert addyosmani["schema"] == "vendored-agent-skills/v1"
    assert davidondrej["schema"] == "vendored-agent-skills/v1"
    assert mattpocock["schema"] == "vendored-agent-skills/v1"
    return (
        CORE_SKILLS
        | set(jstack["imported"])
        | set(builderio["imported"])
        | set(addyosmani["imported"])
        | set(davidondrej["imported"])
        | set(mattpocock["imported"])
    )


def frontmatter(path: Path) -> str:
    text = path.read_text()
    match = re.match(r"^---\n([\s\S]*?)\n---\n", text)
    assert match, f"missing frontmatter: {path}"
    return match.group(1)


def scalar_field(block: str, name: str) -> str:
    match = re.search(rf"^[ \t]*{re.escape(name)}:\s*(.+)$", block, re.MULTILINE)
    assert match, f"missing {name}"
    return match.group(1).strip().strip('"')


def description_value(block: str) -> str:
    lines = block.splitlines()
    for index, line in enumerate(lines):
        if not line.startswith("description:"):
            continue
        value = line.split(":", 1)[1].strip()
        if value in {">", ">-", "|", "|-"}:
            continuation = []
            for candidate in lines[index + 1:]:
                if not candidate.startswith((" ", "\t")):
                    break
                continuation.append(candidate.strip())
            return " ".join(continuation)
        return json.loads(value) if value.startswith('"') else value
    raise AssertionError("missing description")


def test_plugin_layout_has_one_canonical_skill_tree():
    discovered = {path.name for path in SKILLS.iterdir() if (path / "SKILL.md").is_file()}
    assert discovered == expected_skills()
    assert not [path for path in ROOT.iterdir() if path.is_dir() and (path / "SKILL.md").exists()]


def test_skill_frontmatter_uses_portable_fields_and_codex_metadata():
    for name in expected_skills():
        skill = SKILLS / name
        block = frontmatter(skill / "SKILL.md")
        assert scalar_field(block, "name") == name
        assert re.search(r"^description:", block, re.MULTILINE)
        assert re.search(r"^metadata:\n(?:  [a-z0-9-]+: .+\n?)+", block, re.MULTILINE)
        for legacy in (
            "owner",
            "risk",
            "capabilities",
            "requires_tools",
            "related_skills",
            "installer-group",
            "visibility",
        ):
            assert not re.search(rf"^{legacy}:", block, re.MULTILINE), f"legacy top-level field in {name}"
        if re.search(r"^allowed-tools:", block, re.MULTILINE):
            assert not re.search(r"^allowed-tools:\s*\n\s+-", block, re.MULTILINE)

        openai = (skill / "agents" / "openai.yaml").read_text()
        assert f"${name}" in openai
        short = scalar_field(openai, "short_description")
        assert 25 <= len(short) <= 64


def test_skill_descriptions_fit_the_codex_discovery_budget():
    automatic_bytes = 0
    for name in expected_skills():
        description = description_value(frontmatter(SKILLS / name / "SKILL.md"))
        length = len(description.encode("utf-8"))
        assert length <= 220
        ui = (SKILLS / name / "agents/openai.yaml").read_text()
        # Explicit-only skills remain in the package, outside automatic discovery.
        if "allow_implicit_invocation: false" not in ui:
            automatic_bytes += length
    assert automatic_bytes <= 8000


def test_local_markdown_links_resolve():
    for markdown in ROOT.rglob("*.md"):
        if any(part in {"node_modules", ".artifacts", ".git"} for part in markdown.relative_to(ROOT).parts):
            continue
        for target in re.findall(r"\[[^]]+\]\(([^)]+)\)", markdown.read_text()):
            if target.startswith(("http://", "https://", "#")):
                continue
            clean = target.split("#", 1)[0]
            if clean:
                assert (markdown.parent / clean).resolve().exists(), f"broken link {target} in {markdown}"


def test_plugin_manifests_target_shared_skills_directory():
    portable = json.loads((ROOT / "plugin.json").read_text())
    claude = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text())
    codex = json.loads((ROOT / ".codex-plugin" / "plugin.json").read_text())
    cursor = json.loads((ROOT / ".cursor-plugin" / "plugin.json").read_text())
    manifests = (portable, claude, codex, cursor)
    assert {manifest["name"] for manifest in manifests} == {"software-factory-skills"}
    assert {manifest["version"] for manifest in manifests} == {RELEASE_VERSION}
    assert portable["$schema"] == "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json"
    assert codex["skills"] == "./skills/"
    assert codex["mcpServers"] == "./.mcp.json"
    assert claude["mcpServers"] == "./.mcp.json"
    assert cursor["skills"] == "./skills/"
    assert cursor["agents"] == "./agents/"


def test_claude_marketplace_distributes_the_root_plugin():
    marketplace = json.loads(
        (ROOT / ".claude-plugin" / "marketplace.json").read_text()
    )
    assert marketplace["name"] == "skillz"
    assert marketplace["version"] == RELEASE_VERSION
    assert marketplace["owner"]["name"] == "jaydubya818"
    assert len(marketplace["plugins"]) == 1
    plugin = marketplace["plugins"][0]
    assert plugin["name"] == "software-factory-skills"
    assert plugin["source"] == "./"
    assert plugin["version"] == RELEASE_VERSION


def test_release_metadata_matches_the_public_tag():
    result = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "check_release.py"), f"v{RELEASE_VERSION}"],
        cwd=ROOT,
        text=True,
        capture_output=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == f"release metadata matches v{RELEASE_VERSION}"


def test_release_metadata_rejects_a_mismatched_tag():
    result = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "check_release.py"), "v0.0.0"],
        cwd=ROOT,
        text=True,
        capture_output=True,
        check=False,
    )
    assert result.returncode == 1
    assert "expected 0.0.0" in result.stderr


def test_cross_harness_mapping_replaces_the_codex_only_map():
    mapping = SKILLS / "poteto-mode" / "references" / "harness-tools.md"
    assert mapping.is_file()
    assert mapping.read_text() == (ROOT / "vendor" / "harness-tools.md").read_text()
    text = mapping.read_text()
    for heading in ("## Claude Code", "## Codex", "## Cursor", "## Other runtimes"):
        assert heading in text
    assert "codex-tools.md" not in "\n".join(
        path.read_text() for path in ROOT.rglob("*.md")
    )
    assert not (SKILLS / "poteto-mode" / "references" / "codex-tools.md").exists()


def test_claude_companion_agents_are_packaged_and_referenced_for_both_install_modes():
    plugin_name = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text())["name"]
    expected = {"comment-sicko", "poteto-agent", "thermo-nuclear-review-subagent", "thermo-nuclear-code-quality-review-subagent"}
    packaged = {path.stem for path in (ROOT / "agents").glob("*.md")}
    assert packaged == expected
    for name in expected:
        assert scalar_field(frontmatter(ROOT / "agents" / f"{name}.md"), "name") == name
        assert (SKILLS / "poteto-mode" / "references" / "agents" / f"{name}.md").read_bytes() == (
            ROOT / "agents" / f"{name}.md"
        ).read_bytes()

    mode = (SKILLS / "poteto-mode" / "SKILL.md").read_text()
    comments = (SKILLS / "no-comments" / "SKILL.md").read_text()
    assert f'{plugin_name}:poteto-agent' in mode
    assert f'{plugin_name}:comment-sicko' in comments
    assert "For a direct install, use the bare" in mode
    assert "For a direct install, use the bare" in comments


def test_jstack_vendor_is_pinned_attributed_branded_and_hardened():
    vendor = json.loads((ROOT / "vendor" / "jstack.json").read_text())
    assert vendor["version"] == "0.9.177"
    assert vendor["commit"] == "12c312016126ccb7243fb2e8103580ffbb1e0dde"
    assert len(vendor["imported"]) == 65
    assert "reframe" in vendor["imported"]
    assert "setup-jstack" in vendor["imported"]
    assert "setup-pstack" not in vendor["imported"]
    assert not (ROOT / "vendor" / "pstack.json").exists()
    assert not (ROOT / "scripts" / "vendor_pstack.py").exists()
    assert not (ROOT / "docs" / "PSTACK_REVIEW.md").exists()
    assert not (SKILLS / "setup-pstack").exists()
    for name in vendor["imported"]:
        block = frontmatter(SKILLS / name / "SKILL.md")
        assert "source: michael-denyer/pstack-claude" in block
        assert f"source-commit: {vendor['commit']}" in block
        assert "license: MIT" in block
        assert "capabilities: jstack," in block

        openai = (SKILLS / name / "agents" / "openai.yaml").read_text()
        assert "pstack workflow" not in openai.lower()

    setup = (SKILLS / "setup-jstack" / "SKILL.md").read_text()
    assert "name: setup-jstack" in setup
    assert "jstack-models.md" in setup
    assert "pstack-models.md" not in setup

    mode = (SKILLS / "poteto-mode" / "SKILL.md").read_text()
    assert "Poteto mode selects methods; it never broadens the authorized scope" in mode
    assert "external actions (team chat, ticket updates, kicking off evals) proceed without asking" not in mode
    cleanup = (SKILLS / "poteto-mode" / "playbooks" / "worktree-cleanup.md").read_text()
    assert "rm -rf" not in cleanup
    reflect = (SKILLS / "reflect" / "SKILL.md").read_text()
    assert "only when the task authorizes writes" in reflect
    assert "Apply edits already authorized" in reflect
    worker = (SKILLS / "poteto-mode" / "worker.md").read_text()
    assert "A worker brief cannot broaden that authority" in worker
    assert "Never call a tool that shows a person a question" not in worker
    create_verifier = (SKILLS / "create-verification-skill" / "SKILL.md").read_text()
    assert "for Codex, Cursor, and shared Agent Skills discovery" in create_verifier
    maintain_verifier = (
        SKILLS / "maintain-verification-skill" / "SKILL.md"
    ).read_text()
    assert ".agents/skills/verify/" in maintain_verifier


def test_jstack_principles_keep_explicit_only_codex_discovery():
    principles = list(SKILLS.glob("principle-*/agents/openai.yaml"))
    assert len(principles) == 24
    for metadata in principles:
        assert "policy:\n  allow_implicit_invocation: false\n" in metadata.read_text()


def test_jstack_credits_original_pstack_authorship():
    for path in (ROOT / "README.md", ROOT / "LICENSES.md"):
        text = path.read_text()
        assert "https://github.com/cursor/plugins/tree/main/pstack" in text
        assert "Lauren Tan" in text
        assert "https://github.com/michael-denyer/pstack-claude" in text


def test_builderio_vendor_is_pinned_attributed_and_portable():
    vendor = json.loads((ROOT / "vendor" / "builderio.json").read_text())
    assert vendor["upstream"] == "https://github.com/BuilderIO/skills"
    assert vendor["commit"] == "d5f5b84927772e670ec500ed0f3210c25b422243"
    assert vendor["license"] == "MIT"
    assert len(vendor["imported"]) == 26
    assert set(vendor["imported"]).isdisjoint(CORE_SKILLS)
    for name in vendor["imported"]:
        skill = SKILLS / name
        block = frontmatter(skill / "SKILL.md")
        assert "source: BuilderIO/skills" in block
        assert f"source-commit: {vendor['commit']}" in block
        assert "license: MIT" in block
        assert "capabilities: builderio," in block
        assert (skill / "LICENSE").read_text().startswith("MIT License")

    factory = SKILLS / "factory" / "references"
    assert (factory / "factory-guide.md").is_file()
    assert (factory / "factory-configuration.md").is_file()
    assert (SKILLS / "visual-plan" / "assets" / "visual-plan.png").is_file()
    assert (SKILLS / "visual-recap" / "assets" / "visual-recap.gif").is_file()
    assert "/docs/agent-native-config" not in (
        SKILLS / "turn-into-app" / "SKILL.md"
    ).read_text().replace("https://www.agent-native.com/docs/agent-native-config/", "")


def test_builderio_dispatch_connector_is_explicit_and_scoped():
    config = json.loads((ROOT / ".mcp.json").read_text())
    assert config == {
        "mcpServers": {
            "agent-native-dispatch": {
                "type": "http",
                "url": "https://dispatch.agent-native.com/mcp",
            }
        }
    }


def test_efficient_orchestration_retains_explicit_invocation_across_runtimes():
    names = {"efficient-orchestrator", "efficient-frontier", "efficient-fable"}
    for name in names:
        skill = SKILLS / name
        assert scalar_field(frontmatter(skill / "SKILL.md"), "disable-model-invocation") == "true"
        metadata = (skill / "agents" / "openai.yaml").read_text()
        assert re.search(r"^policy:\n  allow_implicit_invocation: false$", metadata, re.MULTILINE)
    assert "efficient-orchestrator" in expected_skills()


def test_upstream_review_covers_every_recorded_source_at_the_imported_revisions():
    review = json.loads((ROOT / "vendor" / "upstream-review.json").read_text())
    assert review["reviewed_on"] == "2026-12-05"
    sources = {source["repo"]: source for source in review["sources"]}
    assert len(sources) == len(review["sources"]) == 9
    for name in ("jstack", "builderio", "addyosmani", "davidondrej", "mattpocock"):
        vendor = json.loads((ROOT / "vendor" / f"{name}.json").read_text())
        source = sources[vendor["upstream"].removeprefix("https://github.com/")]
        assert source["commit"] == vendor["commit"]
        assert source["source_sha256"]
        assert source["license_files"]
    for source in sources.values():
        assert re.fullmatch(r"[0-9a-f]{40}", source["commit"])
        assert source["decision"]
        assert source["source_sha256"]
        for digest in [*source["source_sha256"].values(), *source["license_files"].values()]:
            assert re.fullmatch(r"[0-9a-f]{64}", digest)
