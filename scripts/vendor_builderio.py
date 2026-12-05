#!/usr/bin/env python3
"""Vendor the reviewed BuilderIO/skills collection into Skillz."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile


ROOT = Path(__file__).resolve().parents[1]
REVISION = "d5f5b84927772e670ec500ed0f3210c25b422243"
DESTINATION = ROOT / "skills"
MANIFEST = ROOT / "vendor" / "builderio.json"
MCP_CONFIG = ROOT / ".mcp.json"

EXPECTED_SKILLS = {
    "agent-watchdog",
    "an",
    "efficient-fable",
    "efficient-frontier",
    "efficient-orchestrator",
    "factory",
    "factory-babysit-pr",
    "factory-collect",
    "factory-human-digest",
    "factory-lookback",
    "factory-recover",
    "factory-review-prs",
    "factory-ship",
    "factory-watchdog",
    "plan-arbiter",
    "plow-ahead",
    "quick-recap",
    "read-the-damn-docs",
    "rewind",
    "remix",
    "stay-within-limits",
    "turn-into-app",
    "visual-edit",
    "visual-plan",
    "visual-recap",
    "webmcp",
}

DESCRIPTIONS = {
    "agent-watchdog": "Audit or repair another agent's session or PR when asked.",
    "an": "Operate granted Agent-Native apps through Dispatch MCP; use for /an.",
    "efficient-fable": "Use /efficient-fable for the efficient-orchestrator workflow.",
    "efficient-frontier": "Use /efficient-frontier for efficient-orchestrator.",
    "efficient-orchestrator": "Use /efficient-orchestrator for cost-aware delegation.",
    "factory": "Configure governed delivery sources, schedules, isolation, and action gates.",
    "factory-babysit-pr": "Monitor one authorized PR with separate fix, publish, reply, and merge gates.",
    "factory-collect": "Triage configured product signals under separate fix, reply, and close policies.",
    "factory-human-digest": "Read-only summary of configured work needing human decisions.",
    "factory-lookback": "Audit signal history for recurring problems and systemic fixes.",
    "factory-recover": "Resume eligible interrupted runs without repeating completed actions.",
    "factory-review-prs": "Triage PR queues under separate reply, approval, and merge gates.",
    "factory-ship": "Ship authorized work under separate publish, merge, deploy, and notification gates.",
    "factory-watchdog": "Monitor authorized delivery tasks for verified stalls.",
    "plan-arbiter": "Compare plans and choose one executable path.",
    "plow-ahead": "Proceed through routine ambiguity when autonomous progress is requested.",
    "quick-recap": "Write compact agent completion reports with a status color.",
    "read-the-damn-docs": "Read primary docs for external APIs, packages, or high-stakes behavior.",
    "remix": "Rebuild or explain a website effect in original code.",
    "rewind": "Retrieve recent local screen context with Clips Rewind.",
    "stay-within-limits": "Check usage limits between bounded work batches.",
    "turn-into-app": "Build a verified Agent-Native app from a workflow, skill, or visible artifact.",
    "visual-edit": "Edit or review a running local app through Agent-Native Design.",
    "visual-plan": "Create an interactive Agent-Native plan for visual review.",
    "visual-recap": "Create a visual recap of code changes with Agent-Native.",
    "webmcp": "Operate a web app through its page MCP tools; use for /webmcp.",
}

SHORT_DESCRIPTIONS = {
    "agent-watchdog": "Audit agent work and repair verified gaps",
    "an": "Operate Agent-Native apps through Dispatch",
    "efficient-fable": "Explicit alias for efficient orchestrator",
    "efficient-frontier": "Explicit alias for efficient orchestrator",
    "efficient-orchestrator": "Delegate bounded work with explicit control",
    "factory": "Configure governed delivery automation",
    "factory-babysit-pr": "Follow one authorized PR through its gates",
    "factory-collect": "Collect and triage configured product signals",
    "factory-human-digest": "Build a read-only human decision queue",
    "factory-lookback": "Find recurring signals and systemic fixes",
    "factory-recover": "Resume eligible interrupted coding runs",
    "factory-review-prs": "Review configured pull-request queues",
    "factory-ship": "Ship authorized work through explicit gates",
    "factory-watchdog": "Report verified stalls in delivery work",
    "plan-arbiter": "Choose one executable plan from alternatives",
    "plow-ahead": "Keep moving through routine ambiguity",
    "quick-recap": "End agent responses with clear status",
    "read-the-damn-docs": "Ground external behavior in current docs",
    "remix": "Rebuild website effects with source comparisons",
    "rewind": "Retrieve bounded local Rewind context",
    "stay-within-limits": "Throttle long work around usage limits",
    "turn-into-app": "Package repeatable workflows as apps",
    "visual-edit": "Edit a running local app in Design",
    "visual-plan": "Publish an interactive visual plan",
    "visual-recap": "Publish a grounded visual change recap",
    "webmcp": "Use a web app through its page tools",
}

RISK = {
    "agent-watchdog": "medium",
    "an": "medium",
    "efficient-fable": "low",
    "efficient-frontier": "low",
    "efficient-orchestrator": "low",
    "factory": "medium",
    "factory-babysit-pr": "high",
    "factory-collect": "medium",
    "factory-human-digest": "low",
    "factory-lookback": "medium",
    "factory-recover": "medium",
    "factory-review-prs": "high",
    "factory-ship": "high",
    "factory-watchdog": "medium",
    "plan-arbiter": "low",
    "plow-ahead": "medium",
    "quick-recap": "medium",
    "read-the-damn-docs": "low",
    "rewind": "high",
    "remix": "medium",
    "stay-within-limits": "low",
    "turn-into-app": "high",
    "visual-edit": "high",
    "visual-plan": "medium",
    "visual-recap": "medium",
    "webmcp": "high",
}

CAPABILITY = {
    "agent-watchdog": "agent-review",
    "an": "agent-native-apps",
    "efficient-fable": "model-orchestration",
    "efficient-frontier": "model-orchestration",
    "efficient-orchestrator": "model-orchestration",
    "factory": "factory-configuration",
    "factory-babysit-pr": "factory-pr-delivery",
    "factory-collect": "factory-signal-intake",
    "factory-human-digest": "factory-human-review",
    "factory-lookback": "factory-systemic-review",
    "factory-recover": "factory-recovery",
    "factory-review-prs": "factory-pr-review",
    "factory-ship": "factory-delivery",
    "factory-watchdog": "factory-monitoring",
    "plan-arbiter": "plan-review",
    "plow-ahead": "autonomous-execution",
    "quick-recap": "status-reporting",
    "read-the-damn-docs": "documentation-research",
    "rewind": "local-screen-memory",
    "remix": "visual-effect-recreation",
    "stay-within-limits": "usage-governance",
    "turn-into-app": "agent-native-app-building",
    "visual-edit": "visual-editing",
    "visual-plan": "visual-planning",
    "visual-recap": "visual-review",
    "webmcp": "browser-page-tools",
}

COMPATIBILITY = {
    "efficient-fable": "Requires efficient-orchestrator alongside this alias.",
    "efficient-frontier": "Requires efficient-orchestrator alongside this alias.",
    "an": "Requires the Agent-Native Dispatch MCP connector and a host that supports MCP Apps or returned links.",
    "factory": "Works in Agent Skills runtimes with the configured integrations and scheduler capabilities used by the selected workflow.",
    "remix": "Repo mode needs browser inspection and a local coding host. Optional Design mode also needs visual-edit and the user-authorized Design connection.",
    "rewind": "Requires macOS, Clips Desktop with Rewind enabled, and the local Screen Memory MCP connection.",
    "turn-into-app": "Local builds require Node.js, pnpm, and a coding host; browser-only handoffs require authenticated Agent-Native Dispatch.",
    "visual-edit": "Requires a browser-capable coding host plus the hosted Agent-Native Design connector or page WebMCP tools.",
    "visual-plan": "Hosted mode requires the Agent-Native Plan connector; local-files mode requires the Agent-Native CLI.",
    "visual-recap": "Hosted mode requires the Agent-Native Plan connector; local-files mode requires the Agent-Native CLI.",
    "webmcp": "Requires a built-in browser with native WebMCP support or a page-world JavaScript evaluator.",
}

FACTORY_SKILLS = {name for name in EXPECTED_SKILLS if name == "factory" or name.startswith("factory-")}
EXPORTED_SKILLS = {"an", "remix", "rewind", "turn-into-app", "visual-edit", "visual-plan", "visual-recap", "webmcp"}
EXPLICIT_ONLY_SKILLS = {"efficient-orchestrator", "efficient-frontier", "efficient-fable"}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Vendor BuilderIO/skills into the Skillz collection."
    )
    parser.add_argument("source", type=Path, help="path to a BuilderIO/skills checkout")
    parser.add_argument("--replace", action="store_true", help="replace a previous reviewed import")
    return parser.parse_args()


def git_value(source: Path, *args: str) -> str:
    return subprocess.run(
        ["git", *args], cwd=source, check=True, text=True, capture_output=True
    ).stdout.strip()


def display_name(name: str) -> str:
    overrides = {
        "an": "Agent-Native Apps",
        "read-the-damn-docs": "Read The Damn Docs",
        "webmcp": "WebMCP",
    }
    return overrides.get(name, " ".join(word.capitalize() for word in name.split("-")))


def body_after_frontmatter(path: Path) -> str:
    text = path.read_text()
    match = re.match(r"^---\n[\s\S]*?\n---\n([\s\S]*)$", text)
    if not match:
        raise ValueError(f"missing or invalid frontmatter: {path}")
    return match.group(1)


def normalize_skill(path: Path, *, commit: str) -> None:
    name = path.name
    skill_file = path / "SKILL.md"
    body = body_after_frontmatter(skill_file)
    compatibility = COMPATIBILITY.get(
        name,
        "Works in Claude Code, Codex, Cursor, and Agent Skills-compatible harnesses when the required host tools are available.",
    )
    metadata = [
        "  author: Builder.io",
        "  source: BuilderIO/skills",
        f"  source-commit: {commit}",
        "  owner: software-factory",
        f"  risk: {RISK[name]}",
        f"  capabilities: builderio,{CAPABILITY[name]}",
    ]
    if name in FACTORY_SKILLS:
        metadata.append("  installer-group: factory")
    if name in EXPORTED_SKILLS:
        metadata.append("  visibility: exported")
    frontmatter = [
        "---",
        f"name: {name}",
        f"description: {json.dumps(DESCRIPTIONS[name])}",
        "license: MIT",
        f"compatibility: {json.dumps(compatibility)}",
        "metadata:",
        *metadata,
        *(["disable-model-invocation: true"] if name in EXPLICIT_ONLY_SKILLS else []),
        "---",
    ]
    skill_file.write_text("\n".join(frontmatter) + "\n\n" + body.lstrip())

    short = SHORT_DESCRIPTIONS[name]
    if not 25 <= len(short) <= 64:
        raise ValueError(f"short description for {name} must be 25-64 characters: {short!r}")
    agents = path / "agents"
    agents.mkdir(exist_ok=True)
    (agents / "openai.yaml").write_text(
        "interface:\n"
        f"  display_name: {json.dumps(display_name(name))}\n"
        f"  short_description: {json.dumps(short)}\n"
        f"  default_prompt: {json.dumps(f'Use ${name} for this task and return a verified result.')}\n"
        + ("policy:\n  allow_implicit_invocation: false\n" if name in EXPLICIT_ONLY_SKILLS else "")
    )


def replace_text(path: Path, replacements: list[tuple[str, str]]) -> None:
    text = path.read_text()
    for old, new in replacements:
        if old not in text:
            raise ValueError(f"Builder.io integration anchor changed in {path}: {old!r}")
        text = text.replace(old, new)
    path.write_text(text)


def apply_reviewed_adaptations(destination_root: Path) -> None:
    """Keep local work local and make optional scaffold dependencies explicit."""
    remix = destination_root / "remix" / "SKILL.md"
    text = remix.read_text()
    start = text.index("Use **repo mode**")
    end = text.index("## Repo Mode: Run End To End")
    text = text[:start] + """Use **repo mode** for a source-and-change request inside a repository. Finish
with local captures unless the user requests Design or an existing task already
authorizes it. Use **Design mode** when the user asks for a canvas or visual
selection. A private hosted board is still an external write: \"keep it local\"
also excludes that board. Never upload private source pages, captures, or code
to a new destination without authority for that destination.

Use the host's supported browser tools and existing connections. Browser
capabilities do not grant permission to probe sessions, bypass consent, install
connectors, expose localhost through a public tunnel, or change sharing.
Read `visual-edit` before using Design; if it is unavailable, finish locally
and report the missing capability. Do not install a dependency as a side effect.
Delegate independent work when the host and task permit it. When delegation is
unavailable, perform the same steps sequentially and report that limit.

""" + text[end:]
    text = text.replace(
        "When the run finishes without Design (the user said no Design, headless or\njust the code, or Design is unavailable)",
        "When the task uses local repo mode or finishes without Design",
    )
    text = text.replace(
        "read it, and if it is not installed run\n`npx @agent-native/core@latest skills add visual-edit` first (repo mode does\nnot need it). Never start a local Design server.",
        "read the installed skill first. If it is missing, use the local fallback\nor report that dependency for the requested Design route. Never start a local\nDesign server or install a connector without authority for that setup.",
    )
    text = text.replace(
        "If a write is refused\nfor permission, start a new board rather than reusing someone else's project.",
        "If a write is refused for permission, stop that write and report the\nmissing grant. Create a separate board only when the task already authorizes\nthat destination; never use a new board to bypass a denied operation.",
    )
    # Load the long canvas layout only for the optional hosted workflow.
    start = text.index("## Finish On A Remix Board")
    end = text.index("## Finish Without Design")
    board = text[start:end].replace("## Finish On A Remix Board", "# Remix board workflow", 1)
    board = board.replace(
        "# Remix board workflow\n",
        "# Remix board workflow\n\nRead this only for an authorized Design workflow. The local-mode and sharing\nlimits in [SKILL.md](../SKILL.md) still apply.\n\n## Contents\n\n- Launch and permissions\n- Board layout\n- Canvas annotations\n- Explainer frames\n\n## Launch and permissions\n",
        1,
    )
    references = remix.parent / "references"
    references.mkdir(exist_ok=True)
    (references / "board-workflow.md").write_text(board.rstrip() + "\n")
    text = text[:start] + """## Finish On A Remix Board

For an authorized Design workflow, read [the board workflow](references/board-workflow.md)
for launch, permissions, layout, annotations, and explainer frames. Local repo
mode uses the image finish below.

""" + text[end:]
    remix.write_text(text)

    app = destination_root / "turn-into-app" / "SKILL.md"
    replace_text(app, [
        ("Read the generated `AGENTS.md` and any `build-an-app` skill. This skill\noverrides guidance that skips the design record, screenshots, or build; leaves\n`DESIGN.md` unchanged; omits `AUTH_DISABLED` or says not to set it; or stops\nthe dev server. Use another first-party template only if it materially fits.",
         "Read the generated `AGENTS.md` and any `build-an-app` skill. Follow the\nproject's instructions and active host restrictions. Reconcile design records,\nreview evidence, authentication, and process ownership with those rules; this\nskill does not override them. Use another first-party template only if it fits."),
        ("Then save the brief as `docs/brief.md` and run `app-quality-bar`. Choose one or",
         "Then save the brief as `docs/brief.md`. Read the scaffold's installed\n`app-quality-bar` skill when present. If absent, use the bundled\n[visual review fallback](references/visual-review-fallback.md) and the real-path\nchecks below; report the shared gate as unavailable. Choose one or"),
        ("Run the 60-second Playwright walkthrough in `app-quality-bar` and use the\nblind final review gate before marking the app ready.",
         "When available, run the walkthrough in `app-quality-bar` and its blind final\nreview gate before marking the app ready. Otherwise use the bundled fallback\nand report exactly which checks ran. Never claim the absent shared gate passed."),
        ("Deploy only when asked or\nwhen the provider is already configured.",
         "Deploy only when the task authorizes that destination. Existing provider\nconfiguration is a capability, not deployment authorization."),
        ("`.env` before the first screenshot.",
         "`.env` before the first screenshot, only for an isolated loopback run.\nNever use disabled authentication on a shared or public listener."),
    ])
    review = destination_root / "turn-into-app" / "references" / "review-loop.md"
    replace_text(review, [
        ("The skill\nasks for this review explicitly, so it overrides any instruction against\nwriting a browser script for checks.",
         "Follow the host's permitted browser and capture tools. This skill does\nnot override a higher-priority restriction on browser automation."),
        ("capture script and run the separate interactive verification in app-quality-bar.",
         "capture script or permitted host tools and run interactive verification in\n   app-quality-bar when installed, otherwise the bundled fallback."),
        ("Use the `app-quality-bar/visual-review.md` from the scaffold's shared skills.",
         "Use `app-quality-bar/visual-review.md` from the scaffold when installed.\nOtherwise use [the bundled fallback](visual-review-fallback.md). Report which\ncontract was checked and keep the absent shared gate unverified."),
    ])
    shutil.copy2(
        ROOT / "scripts" / "vendor_builderio_resources" / "visual-review-fallback.md",
        review.parent / "visual-review-fallback.md",
    )
    replace_text(destination_root / "turn-into-app" / "references" / "local-run-and-deploy.md", [
        ("A scaffold skill (`build-an-app`) that says not\nto set `AUTH_DISABLED` is about keeping auth on in real use; this skill's\nreview loop is the exception for local runs.",
         "Honor a project rule that requires authentication during local checks.\nUse the normal authorized sign-in flow when authentication cannot be disabled;\nthis review loop does not create an exception to that rule."),
        ("Deploy when the user asked for it or the project already has the provider\nconfigured.",
         "Deploy when the task authorizes that destination. A configured provider\ndoes not by itself authorize deployment."),
        ("- **Builder, for an app built here:** when the person wants this app on\n  Builder, run",
         "- **Builder, for an app built here:** inspect `--dry-run` and verify that\n  the task authorizes the destination before uploading source. When the person\n  wants this app on Builder, run"),
    ])
    for name in ("remix", "visual-edit"):
        path = destination_root / name / "SKILL.md"
        text = path.read_text()
        marker = "### Share The Canvas And Local Preview" if name == "remix" else "## Share The Canvas And Local Preview"
        text = text.replace(marker + "\n", marker + "\n\nShare or expose a live preview only when the task authorizes that destination\nand audience. Private sharing and public tunnels are separate actions.\n", 1)
        path.write_text(text)


def package_shared_resources(source: Path, destination_root: Path) -> None:
    factory_references = destination_root / "factory" / "references"
    factory_references.mkdir(exist_ok=True)
    shutil.copy2(source / "docs" / "factory" / "README.md", factory_references / "factory-guide.md")
    shutil.copy2(
        source / "docs" / "factory" / "configuration.md",
        factory_references / "factory-configuration.md",
    )
    replace_text(
        factory_references / "factory-guide.md",
        [("](configuration.md)", "](factory-configuration.md)")],
    )
    replace_text(
        factory_references / "factory-configuration.md",
        [("](README.md)", "](factory-guide.md)")],
    )

    for name in FACTORY_SKILLS:
        for markdown in (destination_root / name).glob("*.md"):
            text = markdown.read_text()
            text = text.replace(
                "../../docs/factory/README.md",
                "../factory/references/factory-guide.md",
            )
            text = re.sub(
                r"https://github\.com/BuilderIO/skills/blob/main/docs/factory/configuration\.md",
                "../factory/references/factory-configuration.md",
                text,
            )
            text = text.replace(
                "../../docs/factory/configuration.md",
                "../factory/references/factory-configuration.md",
            )
            markdown.write_text(text)

    media = {
        "visual-plan": "visual-plan.png",
        "visual-recap": "visual-recap.gif",
        "turn-into-app": "turn-into-app-before-after.png",
    }
    for name, filename in media.items():
        assets = destination_root / name / "assets"
        assets.mkdir(exist_ok=True)
        shutil.copy2(source / "media" / filename, assets / filename)
        readme = destination_root / name / "README.md"
        replace_text(readme, [(f"../../media/{filename}", f"assets/{filename}")])

def update_mcp_config(source: Path, config_path: Path) -> None:
    upstream = json.loads((source / ".mcp.json").read_text())
    expected = {
        "mcpServers": {
            "agent-native-dispatch": {
                "type": "http",
                "url": "https://dispatch.agent-native.com/mcp",
            }
        }
    }
    if upstream != expected:
        raise ValueError("unexpected Builder.io Dispatch MCP configuration")
    dispatch = expected["mcpServers"]["agent-native-dispatch"]
    current = json.loads(config_path.read_text()) if config_path.exists() else {"mcpServers": {}}
    servers = current.setdefault("mcpServers", {})
    servers["agent-native-dispatch"] = dispatch
    config_path.write_text(json.dumps(current, indent=2) + "\n")


def main() -> int:
    args = parse_args()
    source = args.source.expanduser().resolve()
    source_skills = source / "skills"
    if not source_skills.is_dir() or not (source / "LICENSE").is_file():
        raise SystemExit(f"not a BuilderIO/skills checkout: {source}")
    remote = git_value(source, "remote", "get-url", "origin")
    if "BuilderIO/skills" not in remote:
        raise SystemExit(f"unexpected source remote: {remote}")
    if git_value(source, "status", "--porcelain"):
        raise SystemExit("BuilderIO/skills checkout must be clean")
    commit = git_value(source, "rev-parse", "HEAD")
    if commit != REVISION:
        raise SystemExit(f"expected reviewed upstream {REVISION}, got {commit}")

    source_names = {
        path.name for path in source_skills.iterdir() if (path / "SKILL.md").is_file()
    }
    if source_names != EXPECTED_SKILLS:
        added = sorted(source_names - EXPECTED_SKILLS)
        removed = sorted(EXPECTED_SKILLS - source_names)
        raise SystemExit(f"Builder.io skill inventory changed; added={added}, removed={removed}")

    previous = set()
    if MANIFEST.exists():
        previous = set(json.loads(MANIFEST.read_text()).get("imported", []))
    conflicts = sorted(name for name in EXPECTED_SKILLS if (DESTINATION / name).exists())
    foreign_conflicts = sorted(set(conflicts) - previous)
    if foreign_conflicts:
        raise SystemExit(f"refusing to replace non-Builder skills: {', '.join(foreign_conflicts)}")
    if conflicts and not args.replace:
        raise SystemExit(f"destination skills already exist; rerun with --replace: {', '.join(conflicts)}")

    # Complete every transformation before touching the installed collection.
    with tempfile.TemporaryDirectory(prefix=".builderio-stage-", dir=ROOT) as temporary:
        staged = Path(temporary)
        staged_skills = staged / "skills"
        staged_skills.mkdir()
        staged_mcp = staged / ".mcp.json"
        if MCP_CONFIG.exists():
            shutil.copy2(MCP_CONFIG, staged_mcp)
        for name in sorted(EXPECTED_SKILLS):
            destination = staged_skills / name
            shutil.copytree(source_skills / name, destination)
            shutil.copy2(source / "LICENSE", destination / "LICENSE")
            normalize_skill(destination, commit=commit)
        package_shared_resources(source, staged_skills)
        apply_reviewed_adaptations(staged_skills)
        update_mcp_config(source, staged_mcp)
        for name in sorted(EXPECTED_SKILLS):
            destination = DESTINATION / name
            if destination.exists():
                shutil.rmtree(destination)
            shutil.move(str(staged_skills / name), destination)
        shutil.copy2(staged_mcp, MCP_CONFIG)

    source_files = [path for path in source_skills.rglob("*") if path.is_file()]
    source_files += [source / relative for relative in (
        "LICENSE", ".mcp.json", "docs/factory/README.md", "docs/factory/configuration.md",
        "media/visual-plan.png", "media/visual-recap.gif", "media/turn-into-app-before-after.png",
    )]
    source_hashes = {path.relative_to(source).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
                     for path in sorted(source_files)}

    MANIFEST.parent.mkdir(exist_ok=True)
    MANIFEST.write_text(
        json.dumps(
            {
                "schema": "vendored-agent-skills/v1",
                "upstream": "https://github.com/BuilderIO/skills",
                "commit": commit,
                "reviewed_on": "2026-12-05",
                "source_sha256": source_hashes,
                "license": "MIT",
                "copyright": "Copyright (c) 2026 Builder.io",
                "imported": sorted(EXPECTED_SKILLS),
                "shared_resources": {
                    "factory": "skills/factory/references/",
                    "visual-plan-media": "skills/visual-plan/assets/visual-plan.png",
                    "visual-recap-media": "skills/visual-recap/assets/visual-recap.gif",
                    "turn-into-app-media": "skills/turn-into-app/assets/turn-into-app-before-after.png",
                    "dispatch-mcp": ".mcp.json",
                },
                "integration": [
                    "portable frontmatter and concise activation descriptions",
                    "Codex agents/openai.yaml metadata",
                    "self-contained MIT notices",
                    "installed-tree-safe Factory and media references",
                    "optional Agent-Native Dispatch MCP configuration",
                    "local-first Remix with an optional hosted board reference",
                    "explicit app-quality-bar dependency and bundled visual review fallback",
                    "existing host rules and publication authority retained",
                    "all transformations validated in staging before replacement",
                ],
            },
            indent=2,
        )
        + "\n"
    )
    print(f"Built {len(EXPECTED_SKILLS)} Builder.io skills from {commit[:12]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
