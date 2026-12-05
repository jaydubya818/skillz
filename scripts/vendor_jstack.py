#!/usr/bin/env python3
"""Build the Jstack distribution from the upstream pstack Agent Skills tree."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile


REPO_ROOT = Path(__file__).resolve().parent.parent
DESTINATION = REPO_ROOT / "skills"
AGENTS_DESTINATION = REPO_ROOT / "agents"
MANIFEST = REPO_ROOT / "vendor" / "jstack.json"
HARNESS_TOOLS_TEMPLATE = REPO_ROOT / "vendor" / "harness-tools.md"
EXCLUDED = {
    "unslop": "the collection keeps its existing enhanced definition",
    "statechart": "deferred: optional TLA+ visualization toolchain needs separate qualification",
    "ketchup-video": "deferred: video recap depends on host media and presentation tooling",
}
LOCAL_NAME_BY_SOURCE = {"setup-pstack": "setup-jstack"}

JSTACK_BRANDING_REPLACEMENTS = (
    ("setup-pstack", "setup-jstack"),
    ("pstack-models", "jstack-models"),
    ("pstack:poteto-agent", "software-factory-skills:poteto-agent"),
    ("pstack:comment-sicko", "software-factory-skills:comment-sicko"),
    ("pstack:thermo-nuclear-", "software-factory-skills:thermo-nuclear-"),
    ("codex-tools.md", "harness-tools.md"),
    (
        "On Codex, read the [platform mapping]",
        "On Codex, Cursor, or another non-Claude runtime, read the [runtime mapping]",
    ),
    ("Configure which models pstack uses", "Configure which models Jstack uses"),
    ("configure pstack models", "configure Jstack models"),
    ("with the pstack workflow", "with the Jstack workflow"),
    ("for pstack workflows", "for Jstack workflows"),
    ("pstack workflows", "Jstack workflows"),
    ("pstack skills", "Jstack skills"),
    ("pstack skill", "Jstack skill"),
    ("pstack SKILL.md", "Jstack SKILL.md"),
    ("pstack's model choices", "Jstack's model choices"),
    ("pstack poteto-mode tooling", "Jstack poteto-mode tooling"),
    ("Codex tool mapping for pstack", "Runtime tool mapping for Jstack"),
    ("pstack / Claude action", "Jstack / Claude action"),
    ("skills pstack references", "Jstack references"),
    ("named in pstack", "named in Jstack"),
    ("# Setup pstack", "# Setup Jstack"),
    ("# pstack model configuration", "# Jstack model configuration"),
    ("fix(pstack):", "fix(jstack):"),
    ("such as `pstack`", "such as `jstack`"),
    (
        "Role defaults, stamped from `plugins/pstack/models.json` (edit there, rerun `tools/generate.mjs`).",
        "Role defaults originate from the upstream `plugins/pstack/models.json`. Refresh them through `scripts/vendor_jstack.py` after reviewing the upstream change.",
    ),
    (
        "Stamped from `plugins/pstack/models.json` (edit there, rerun `tools/generate.mjs`).",
        "Defaults originate from the upstream `plugins/pstack/models.json`. Refresh them through `scripts/vendor_jstack.py` after reviewing the upstream change.",
    ),
)

SHORT_DESCRIPTIONS = {
    "benchmark-checklist": "Check that benchmark results measure real work",
    "correct": "Prevent repeated repository mistakes",
    "create-formal-verification-skill": "Create a scoped formal verification skill",
    "in-your-own-words": "Restate the user's goal and problem",
    "ketchup": "Catch up on progress and pending decisions",
    "maintain-formal-verification-skill": "Refresh formal verification against code",
    "poteto-help": "Explain the available Jstack workflows",
    "sharpen": "Clarify a task's goal and approach",
    "thermo-nuclear-review": "Audit a diff for security and correctness",
    "thermos": "Combine correctness and maintainability reviews",
    "architect": "Design types and module boundaries before coding",
    "arena": "Compare parallel solutions and synthesize the best",
    "automate-me": "Turn recurring work preferences into a personal skill",
    "babysit": "Shepherd an authorized pull request to a ready state",
    "blast-radius": "Find and prove hidden downstream change risks",
    "bro": "Restate a technical answer in plain human language",
    "create-verification-skill": "Create a project-specific real-behavior verifier",
    "deslop": "Remove unnecessary AI-generated code complexity",
    "figure-it-out": "Design an auditable workflow for unusual work",
    "fix-ci": "Diagnose and fix failing pull-request checks",
    "fix-merge-conflicts": "Resolve merge conflicts and verify the result",
    "get-pr-comments": "Fetch and summarize actionable pull-request feedback",
    "how": "Explain how a subsystem works and where it belongs",
    "interrogate": "Run an adversarial multi-model implementation review",
    "maintain-verification-skill": "Audit and refresh a project's verification skill",
    "make-pr-easy-to-review": "Improve pull-request clarity without behavior changes",
    "no-comments": "Review comments and encode accepted constraints",
    "poteto-mode": "Route nontrivial work through rigorous workflows",
    "recall": "Reconstruct recent project context from scoped records",
    "reflect": "Turn approved session learnings into durable improvements",
    "reframe": "Find precise terms for a problem from checked sources",
    "setup-jstack": "Configure per-role model choices for Jstack workflows",
    "show-me-your-work": "Keep an auditable decision log for long-running work",
    "swarm": "Coordinate parallel workers and return one checked result",
    "tdd": "Reproduce a bug with a focused test before fixing it",
    "teach": "Explain what a system is, how it works, and why",
    "technical-writing": "Write clear technical prose for tired engineers",
    "thermo-nuclear-code-quality-review": "Run a strict maintainability and structure review",
    "typescript-best-practices": "Apply disciplined type modeling to TypeScript code",
    "what-did-i-get-done": "Summarize authored work for a concrete time period",
    "why": "Investigate and cite why a system was designed this way",
}

MEDIUM_RISK = {
    "correct",
    "create-formal-verification-skill",
    "maintain-formal-verification-skill",
    "architect",
    "arena",
    "automate-me",
    "babysit",
    "create-verification-skill",
    "deslop",
    "figure-it-out",
    "fix-ci",
    "make-pr-easy-to-review",
    "maintain-verification-skill",
    "no-comments",
    "reflect",
    "setup-jstack",
    "swarm",
    "tdd",
}
HIGH_RISK = {"fix-merge-conflicts", "poteto-mode"}
ACTIVATION_RE = re.compile(
    r"\b(use (?:this skill )?(?:when|for)|invoke when|apply when|trigger|activates? when)\b",
    re.IGNORECASE,
)

DESCRIPTION_OVERRIDES = {
    "benchmark-checklist": "Use when checking measured benchmark claims.",
    "correct": "Use for /correct or requested fixes to repeated agent mistakes.",
    "create-formal-verification-skill": "Use when creating a project-local formal verifier.",
    "in-your-own-words": "Use when asked to restate the user's goal.",
    "ketchup": "Use for /ketchup or a chat progress catch-up.",
    "maintain-formal-verification-skill": "Use when refreshing a project's formal verification.",
    "poteto-help": "Use for help choosing or using Jstack workflows.",
    "principle-explain-the-number": "Apply when a measured result needs its limits explained.",
    "sharpen": "Use for /sharpen to clarify a task before work.",
    "thermo-nuclear-review": "Use for a deep security and correctness diff review.",
    "thermos": "Use for combined correctness and code-quality reviews.",
    "architect": "Use when a non-trivial change needs types and module boundaries designed before code.",
    "arena": "Use when an important artifact needs independent solutions compared and synthesized.",
    "automate-me": "Use when the user wants working preferences captured in a reusable mode skill.",
    "babysit": "Use when an authorized pull request needs ongoing CI and review follow-through.",
    "blast-radius": "Use when a change needs downstream risks traced and its key safety assumption proved.",
    "bro": "Use when the previous technical answer needs a direct, jargon-free restatement.",
    "create-verification-skill": "Use for a repeatable UI, CLI, or service verification driver.",
    "deslop": "Use when code needs generated clutter removed and structure simplified without behavior changes.",
    "figure-it-out": "Use when novel or multi-phase work needs an auditable workflow and no narrower playbook fits.",
    "fix-ci": "Use when failing pull-request checks need a root-cause fix and a verified rerun.",
    "fix-merge-conflicts": "Use when a branch needs conflicts resolved and the merged result verified.",
    "get-pr-comments": "Use when pull-request feedback needs to be fetched and summarized for action.",
    "how": "Use for runtime, ownership, layering, code-walkthrough, and placement questions.",
    "interrogate": "Use when a change's assumptions, evidence, or design need adversarial review.",
    "maintain-verification-skill": "Use when a project's verification driver or feature map may be stale.",
    "make-pr-easy-to-review": "Use for clearer history and review guidance on a correct PR.",
    "no-comments": "Use for code-comment review and constraint encoding.",
    "poteto-mode": "Use when non-trivial work should follow the smallest rigorous Jstack workflow.",
    "principle-attack-the-premise": "Apply when repeated fixes fail and a shared assumption may be wrong.",
    "principle-boundary-discipline": "Apply when validation or adapters leak from external boundaries into core logic.",
    "principle-build-the-lever": "Apply when a rerunnable script, codemod, generator, or check makes work auditable.",
    "principle-encode-lessons-in-structure": "Apply when recurring rules need enforceable checks.",
    "principle-exhaust-the-design-space": "Apply when novel designs need alternatives compared.",
    "principle-experience-first": "Apply when scope threatens a polished, clear, and trustworthy user experience.",
    "principle-fix-root-causes": "Apply when a workaround would hide a defect that can be reproduced and traced.",
    "principle-foundational-thinking": "Apply when core types, data structures, or shared-state boundaries will shape the system.",
    "principle-guard-the-context-window": "Apply when large files, logs, or broad exploration threaten reasoning focus.",
    "principle-laziness-protocol": "Apply when a refactor is adding wrappers or abstractions instead of simplifying.",
    "principle-make-operations-idempotent": "Apply when an operation must tolerate retries after partial completion.",
    "principle-migrate-callers-then-delete-legacy-apis": "Apply when replacing an internal API without leaving ambiguous dual paths.",
    "principle-minimize-reader-load": "Apply when layers, wrappers, or hidden state make simple behavior hard to follow.",
    "principle-model-the-domain": "Apply when repeated state conditionals reveal a missing domain model.",
    "principle-never-block-on-the-human": "Apply when safe reversible implementation details can proceed inside scope.",
    "principle-outcome-oriented-execution": "Apply when a bounded rewrite should converge without throwaway compatibility layers.",
    "principle-prove-it-works": "Apply when the actual candidate and observable result still need verification.",
    "principle-redesign-from-first-principles": "Apply when a requirement breaks a foundational assumption and needs coherent redesign.",
    "principle-separate-before-serializing-shared-state": "Apply when concurrent actors share mutable files, branches, keys, or objects.",
    "principle-sequence-verifiable-units": "Apply when multi-step work must end each ordered unit in a verified state.",
    "principle-subtract-before-you-add": "Apply when new work would otherwise build on dead or redundant structure.",
    "principle-test-behavior-not-implementation": "Apply when tests mirror internals instead of asserting observable outcomes.",
    "principle-type-system-discipline": "Apply when typed APIs or schemas should make invalid states unrepresentable.",
    "recall": "Use when resuming work or reconstructing project context from workspace-scoped history.",
    "reflect": "Use when approved session lessons should become durable workflow improvements.",
    "reframe": "Use for /reframe to clarify a problem with verified technical terms and examples.",
    "setup-jstack": "Use when the user wants to configure Jstack's per-role Claude models.",
    "show-me-your-work": "Use when long-running work needs an auditable decision and evidence log.",
    "swarm": "Use when authorized independent workers can run without shared mutable state.",
    "tdd": "Use when TDD is requested or a bug has a cheap, direct regression target.",
    "teach": "Use when runtime behavior and design rationale should become one clear mental model.",
    "technical-writing": "Use when docs, RFCs, READMEs, PRs, or commits need structured and direct prose.",
    "thermo-nuclear-code-quality-review": "Use when the user requests an intentionally strict maintainability review.",
    "typescript-best-practices": "Use when TypeScript needs focused type-safety, API, or error-handling guidance.",
    "what-did-i-get-done": "Use when authored work needs a concise summary for a concrete time window.",
    "why": "Use when design rationale must be recovered from source history and available records.",
}

HARDENINGS = {
    "poteto-help": [
        (
            "| Catch up like `/ketchup`, in a short subtitled video of slides, with the waiting calls as text under it | [`/ketchup-video`](../ketchup-video/SKILL.md) |",
            "| Optional upstream video recap, not bundled in Skillz | [`/ketchup-video`](https://github.com/michael-denyer/pstack-claude/tree/main/plugins/pstack/skills/ketchup-video) |",
        ),
        (
            "| Show a PM or designer what the user sees as a chart checked by a TLA+ model, with the shortest path to each state that breaks a rule | [`/statechart`](../statechart/SKILL.md) |",
            "| Optional upstream TLA+ visualization, not bundled in Skillz | [`/statechart`](https://github.com/michael-denyer/pstack-claude/tree/main/plugins/pstack/skills/statechart) |",
        ),
        (
            "The local links point into the installed plugin, so give the user the file's public copy: `https://github.com/michael-denyer/pstack-claude/blob/main/plugins/pstack/` followed by its path relative to the plugin root.",
            "The local links point into this installed collection. Cite the file you actually read, or its public copy under `https://github.com/jaydubya818/skillz/blob/main/skills/`. For installation, use this collection's [README](https://github.com/jaydubya818/skillz#choose-an-installation). This distribution installs skills and companion agents only. It installs no native routing hooks or extensions. Native pstack install and routing instructions below apply only to a separately installed upstream plugin, never to Skillz.",
        ),
    ],
    "benchmark-checklist": [
        ("core count with `nproc`", "core count with `getconf _NPROCESSORS_ONLN`"),
    ],
    "correct": [
        (
            "# Correct\n\n",
            "# Correct\n\nRun this workflow when requested. A correction within another task does not authorize a repository-wide rewrite. Keep enforcement changes inside the agreed scope and propose unrelated mistake classes separately.\n\n",
        ),
    ],
    "create-formal-verification-skill": [
        (
            "If the check is a TLA+ model, tell the next agent to read every result with the pstack [`/statechart`](../statechart/SKILL.md) skill. It shows each invariant violation the checker finds as its shortest path in plain words. When the check passes, `/statechart` draws a chart of how the system moves between states. Refer to `/statechart` by name. Its commands, options, and file paths change between releases and machines, so copy none of them into the generated skill or its scripts.",
            "For a TLA+ model, preserve the checker verdict and counterexample with the verification evidence. The optional upstream [statechart workflow](https://github.com/michael-denyer/pstack-claude/tree/main/plugins/pstack/skills/statechart) is not bundled or required by this distribution. Use it only if separately installed and appropriate for the task.",
        ),
        (
            "On Claude Code it lives at `.claude/skills/<area>/SKILL.md`.",
            "Use `.claude/skills/<area>/SKILL.md` for Claude-only projects or `.agents/skills/<area>/SKILL.md` for shared Codex and Cursor discovery.",
        ),
    ],
    "thermos": [
        (
            "Run the two thermo review passes as async background subagents in parallel, then synthesize their results.",
            "Run the two thermo review passes with authorized native workers, then synthesize their results. For a Claude plugin, use the namespaced companion agents below; for a direct install, use their bare names under `.claude/agents/`. On other runtimes, use the runtime mapping and read their bundled definitions under `../poteto-mode/references/agents/`. If delegation is unavailable or not authorized, perform both passes sequentially and report that limitation.",
        ),
    ],
    "poteto-mode": [
        (
            "These skills use Claude Code tool names (the `Skill` tool, the `Agent` tool, `AskUserQuestion`) and the Claude model names the `Agent` tool accepts, as each Models section lists them. On Claude Code they work as written. On Codex, read [`references/harness-tools.md`](references/harness-tools.md) for the Codex equivalent of a Claude tool, model, or skill named by these workflows. On Pi, read [`references/pi-tools.md`](references/pi-tools.md) instead. On GitHub Copilot, read [`references/copilot-tools.md`](references/copilot-tools.md) instead. On Muse, read [`references/muse-tools.md`](references/muse-tools.md) instead. On MiniMax Code, read [`references/minimax-tools.md`](references/minimax-tools.md) instead. On Antigravity, read [`references/agy-tools.md`](references/agy-tools.md) instead. On OMP, read [`references/omp-tools.md`](references/omp-tools.md) instead. On Kimi Code CLI, read [`references/kimi-tools.md`](references/kimi-tools.md) instead. On Grok Build, read [`references/grok.md`](references/grok.md) instead. On DeepSeek Harness, read [`references/dsh-tools.md`](references/dsh-tools.md) instead. On OpenCode 2, read [`references/opencode-tools.md`](references/opencode-tools.md) instead. On Vibe, read [`references/vibe-tools.md`](references/vibe-tools.md) instead. Other runtimes can discover the same Agent Skills tree, but they must use their own tool, model, and configuration equivalents. No one of these mappings is a cross-runtime map.\n\n",
            "These skills use Claude Code tool names and Claude model slugs because that is the language of the upstream workflows. On Claude Code they work as written. On Codex, Cursor, or another runtime, read [`references/harness-tools.md`](references/harness-tools.md) and use the native equivalent for each tool, model, driver, transcript path, and companion agent.\n\n"
            "**Governance precedence.** When Mission Control governs the task, read and follow "
            "the **mission-control-delivery** skill first. Its execution contract controls authority, "
            "lineage, evidence, and state transitions. System, user, and repository instructions "
            "also take precedence. Poteto mode selects methods; it never broadens the authorized "
            "scope or grants permission to publish, message, merge, deploy, delete, or spend.\n\n",
        ),
        (
            "**Just do it.** Use any MCP tool. Reversible work and external actions (team chat, ticket updates, kicking off evals) proceed without asking.\n\n"
            "**Always pause** for irreversible writes: force-push to shared branches, deploys, data deletion, customer messages.",
            "**Proceed inside the contract.** Use available tools for read-only investigation and low-risk, reversible implementation work already authorized by the task.\n\n"
            "**Pause at authority boundaries.** Team chat, ticket updates, eval launches, publishing, merges, deploys, destructive cleanup, customer messages, spending, and writes outside the authorized repository scope require explicit task authority. Product and preference decisions remain with the user even when an experiment can inform the choice.",
        ),
        (
            "- A defect found mid-task → severity decides its artifact, not where it turned up. A correctness or data gap gets a tracked issue even when it surfaces while writing a closure doc; a cosmetic margin can stay in the doc.",
            "- A defect found mid-task → record the evidence and severity. Implement a fix or create a tracker issue only when the task authorizes that scope and destination. Otherwise return it as a concrete follow-up without stalling the authorized work.",
        ),
        (
            "**Use `subagent_type: \"software-factory-skills:poteto-agent\"` for any subagent you spawn directly inside a playbook step.** Plugin agents register under the plugin namespace. The bare name `poteto-agent` errors.",
            "**Use `subagent_type: \"software-factory-skills:poteto-agent\"` for any subagent you spawn directly inside a playbook step when this collection is loaded as a plugin.** For a direct install, use the bare `poteto-agent` name installed under `.claude/agents/`.",
        ),
    ],
    "no-comments": [
        (
            "1. Spawn `Agent` with `subagent_type: \"software-factory-skills:comment-sicko\"`. Pass the scope.",
            "1. Spawn `Agent` with `subagent_type: \"software-factory-skills:comment-sicko\"` when this collection is loaded as a plugin. For a direct install, use the bare `comment-sicko` name installed under `.claude/agents/`. Pass the scope.",
        ),
    ],
    "principle-never-block-on-the-human": [
        (
            "The human supervises asynchronously. Agents must stay unblocked. Make reasonable decisions, proceed, and let the human course-correct after the fact. Since code changes are reversible and reviewable, a wrong decision usually costs less than blocking.",
            "The human can supervise implementation asynchronously. Make reasonable low-risk decisions inside the authorized scope, then present the result for review.",
        ),
        (
            "- Proceed, then present. Do the work, show the result. Don't ask \"should I do X?\" Do X, explain why.",
            "- **Proceed, then present.** Handle reversible implementation details that do not change product intent, authority, cost, or external state. Show the result and explain why.",
        ),
        (
            "- Irreversible actions (force-push, delete production data, send external messages) still require confirmation.\n"
            "- Reversible actions (write code, edit notes, split tasks) should proceed without blocking.\n"
            "- Product direction comes from the human. Execution should not block.",
            "- **Approval policy wins.** Mission Control contracts plus system, user, and repository instructions define what the agent may do.\n"
            "- **External writes need authority.** Messages, tickets, pull-request mutations, eval launches, publishing, merges, deploys, spending, and destructive cleanup do not become authorized merely because they are reversible.\n"
            "- **Product direction stays with the human.** Experiments can inform a decision; they do not make the decision.\n"
            "- **In-scope implementation should not stall.** Write code, edit local notes, and split internal tasks when those actions stay within the accepted outcome and scope.",
        ),
    ],
    "reflect": [
        (
            "Present Accepted (problem, proposal, skill), Rejected (reason) and Backlog, and wait for approval before editing any skill.",
            "Present Accepted (problem, proposal, skill), Rejected (reason) and Backlog. Apply edits already authorized by the user's request. Ask only for a scope or destination that the existing authorization does not cover. File backlog entries only when the task authorizes writes to that tracker; otherwise return proposed entries.",
        ),
        (
            "Never edit a skill under `plugins/cache/`. Before approval, show its destination, `.claude/skills/<skill>/` or `${CLAUDE_CONFIG_DIR:-$HOME/.claude}/skills/<skill>/`. For a Jstack skill, also say that the copy becomes a separate skill named `<skill>`, beside the plugin's own copy (`pstack:<skill>` on Claude Code). pstack's routing can keep invoking the plugin's copy, so the edit is certain to apply only when the copy is invoked by its own name. After approval, copy the skill folder there and edit the copy. Never open a PR or push.",
            "Never edit a cached plugin under `plugins/cache/`. For a requested source-repository update, edit its canonical checkout and follow its publication workflow. For a personal installation, use the runtime's skill-management workflow, preserve the original plugin, and explain how to invoke a separate copy. Publication follows the user's existing task authority and repository instructions.",
        ),
        (
            "For an existing project or personal skill, show its current path before approval and edit it there instead of copying it.",
            "For an existing project or personal skill, identify its current path and edit it there when already authorized instead of making an extra copy.",
        ),
    ],
    "automate-me": [
        (
            "A guided flow for turning the user's working conventions into a skill agents will follow.",
            "A guided flow for turning the user's working conventions into a skill agents will follow. Creating or editing a user-scoped skill requires the user's explicit choice of user scope; otherwise keep the output project-local.",
        ),
    ],
    "setup-jstack": [
        (
            "# Setup Jstack\n\n",
            "# Setup Jstack\n\nThis Skillz distribution installs skills and companion agents only. It installs no native routing hooks or extensions. Skip the hook-configuration steps below for Skillz and do not promise automatic routing. Load an authorized `jstack-models.md` sheet through the runtime's instructions instead. A separately installed native pstack plugin keeps its own configuration and original sheet names; use that plugin's unmodified setup workflow for its hooks.\n\n",
        ),
    ],
    "create-verification-skill": [
        (
            "This skill generates that as a project-local skill (`.claude/skills/verify/`) tailored to the repo. Name it `verify`.",
            "This skill generates that as a project-local skill tailored to the repo. Use `.claude/skills/verify/` for a Claude-only project or `.agents/skills/verify/` for Codex, Cursor, and shared Agent Skills discovery. When several runtimes need one canonical definition, place it under `.agents/skills/verify/` and add a conflict-checked relative link from `.claude/skills/verify`. Name it `verify`.",
        ),
        (
            "Write `.claude/skills/verify/SKILL.md` with YAML frontmatter",
            "Write the selected project-local `verify/SKILL.md` with YAML frontmatter",
        ),
        (
            "Create `.claude/skills/verify/features/README.md` plus one file per user-facing feature",
            "Create `features/README.md` under the selected `verify` skill plus one file per user-facing feature",
        ),
    ],
    "maintain-verification-skill": [
        (
            "the project-local skill whose body has launch/drive sections and a feature map (`.claude/skills/verify/`, or `.claude/skills/verify-*/` from an older generator)",
            "the project-local skill whose body has launch/drive sections and a feature map (`.agents/skills/verify/`, `.claude/skills/verify/`, or `.claude/skills/verify-*/` from an older generator)",
        ),
    ],
    "recall": [
        (
            "# Recall\n\n",
            "# Recall\n\nOn Codex or another harness, use its current-task history APIs or documented workspace-scoped transcript location. Do not assume Claude Code's transcript path exists, and never cross workspace boundaries.\n\n",
        ),
    ],
    "show-me-your-work": [
        (
            "At the end of the run, before handing back, check the log told the truth. Read this run's transcript under Claude Code's per-project transcripts directory at `${CLAUDE_CONFIG_DIR:-$HOME/.claude}/projects/<encoded-cwd>/`, which `node <plugin>/skills/reflect/scripts/claude-project-dir.mjs` prints.",
            "At the end of the run, before handing back, check the log told the truth. On Claude Code, use `node <plugin>/skills/reflect/scripts/claude-project-dir.mjs` for this run's transcript directory. On Codex or another harness, use its current-task history API or documented workspace-scoped transcript location.",
        ),
    ],
    "poteto-mode/playbooks/opening-a-pr.md": [
        (
            "Work from a git worktree off trunk, and keep unrelated work out of it.",
            "Commit, push, or open a pull request only when the user's request or Mission Control execution contract authorizes that publication step. Otherwise return a verified local handoff.\n\nWork from a git worktree off trunk, and keep unrelated work out of it. Give each writing agent its own branch and worktree; never reset a shared or dirty checkout to coordinate agents.",
        ),
    ],
    "poteto-mode/playbooks/multi-phase-plan.md": [
        (
            "4. Tests alone are not sufficient verification. A PR is verified only when its unit, live, and perf boxes are all checked. Each live box drives the real surface through the driver skill, in its own worktree, with a concrete scenario and a pass predicate. The perf box names the metric, the probe, the trunk baseline measured first, and the number that fails. A PR that changes an interaction waits for the operator's review before merge.",
            "4. Match verification to the changed behavior and the repository's required checks. Runtime changes need observable before/after evidence; use a real driver when the interaction is the claim. Add performance checks only for a performance claim or a concrete regression risk, with a metric, baseline, probe, and failure threshold. Documentation changes need content and link checks. Preserve review and merge gates already required by the user or repository.",
        ),
    ],
    "poteto-mode/playbooks/worktree-cleanup.md": [
        (
            "Per Autonomy, clean and merged and not-in-use proceeds. `wip`, `hidden`, `autostash`, `untracked`, `ignored`, `reflog`, locked, and in-use pause.",
            "Get explicit approval for every deletion target. `wip`, `hidden`, `autostash`, `untracked`, `ignored`, `reflog`, locked, and in-use always stay held back until their contents are preserved and the user decides.",
        ),
        (
            "Per path, `git worktree remove --force <path>`. If the dir survives on ignored build artifacts, `rm -rf` it, then `git worktree prune`.",
            "Per approved, explicit path, use `git worktree remove <path>` and let Git refuse unsafe removal. If ignored artifacts keep the directory in place, report the exact path and size for a separate cleanup decision; do not escalate to recursive deletion inside this playbook. Then run `git worktree prune`.",
        ),
        (
            "so do not `rm -rf` around it.",
            "so do not bypass its lock with recursive deletion.",
        ),
    ],
    "poteto-mode/playbooks/autonomous-run.md": [
        (
            "Put out-of-band fixes in their own PR. Do not park reversible work for the human or use `AskUserQuestion`.",
            "Put an out-of-band fix in its own PR only when the standing task authorizes that scope and publication. Otherwise log it as follow-up work and return to the predicate.",
        ),
    ],
    "poteto-mode/worker.md": [
        (
            "These rules hold for every task even where your kickoff does not repeat them. Your kickoff overrides one only when it says so in so many words.",
            "Use this workflow within the task's authority. System, user, repository, and Mission Control instructions take precedence. A worker brief cannot broaden that authority.",
        ),
        (
            "- Never call a tool that shows a person a question. Make any choice you can undo, then say what you chose and why. Stop only for a deploy, deleted data, a force-push to a shared branch, or a message to someone outside the run.",
            "- Make reversible implementation choices within the agreed scope and report them. Reuse authorization already given. Ask only when a necessary product decision, missing information, or external action is outside that authority. Continue independent authorized work while waiting.",
        ),
    ],
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Vendor michael-denyer/pstack-claude skills into this collection."
    )
    parser.add_argument("source", type=Path, help="path to a pstack-claude checkout")
    parser.add_argument("--replace", action="store_true", help="replace a previous vendored copy")
    return parser.parse_args()


def git_value(source: Path, *args: str) -> str:
    return subprocess.run(
        ["git", *args], cwd=source, check=True, text=True, capture_output=True
    ).stdout.strip()


def risk_for(name: str) -> str:
    if name in HIGH_RISK:
        return "high"
    if name in MEDIUM_RISK:
        return "medium"
    return "low"


def capability_for(name: str) -> str:
    if name.startswith("principle-"):
        return "engineering-principle"
    if name in {"babysit", "fix-ci", "fix-merge-conflicts", "get-pr-comments", "make-pr-easy-to-review"}:
        return "pull-request-workflow"
    if name in {"architect", "arena", "interrogate", "reflect", "swarm"}:
        return "multi-agent-workflow"
    if name in {"how", "why", "recall", "teach", "what-did-i-get-done"}:
        return "engineering-research"
    if name in {"tdd", "blast-radius", "create-verification-skill", "maintain-verification-skill"}:
        return "verification"
    return "engineering-workflow"


def decode_description(value: str, path: Path) -> str:
    value = value.strip()
    if value.startswith('"'):
        decoded = json.loads(value)
        if not isinstance(decoded, str):
            raise ValueError(f"description is not a string: {path}")
        return decoded
    if value.startswith("'") and value.endswith("'"):
        return value[1:-1].replace("''", "'")
    return value


def apply_jstack_branding(path: Path) -> None:
    """Rename local product identifiers without rewriting upstream provenance."""
    for target in path.rglob("*"):
        if not target.is_file() or "licenses" in target.parts:
            continue
        try:
            text = target.read_text()
        except UnicodeDecodeError:
            continue
        branded = text
        for old, new in JSTACK_BRANDING_REPLACEMENTS:
            branded = branded.replace(old, new)
        if branded != text:
            target.write_text(branded)

    if path.name in {"poteto-mode", "setup-jstack"}:
        references = path / "references"
        mappings = [*references.glob("*-tools.md")]
        mappings += [references / name for name in ("grok.md", "runtimes.md")]
        for mapping in mappings:
            if not mapping.exists() or mapping.name == "harness-tools.md":
                continue
            title, body = mapping.read_text().split("\n", 1)
            mapping.write_text(
                title + "\n\n"
                "Skillz packages skills and companion agents, not the native pstack "
                "plugin described in this reference. Hooks, extensions, automatic "
                "routing, and native plugin namespaces below apply only to a "
                "separately installed upstream integration. Use the skill and "
                "agent names the active runtime advertises. Keep Skillz's "
                "authority and model-selection rules from its runtime mapping.\n"
                + body
            )


def normalize_skill(path: Path, *, version: str, commit: str) -> None:
    source_ui = path / "agents" / "openai.yaml"
    invocation_policy = ""
    if source_ui.exists():
        policy = re.fullmatch(
            r"policy:\s*\n  allow_implicit_invocation: (true|false)\s*",
            source_ui.read_text(),
        )
        if policy is None:
            raise ValueError(f"unreviewed Codex metadata in {source_ui}")
        invocation_policy = f"policy:\n  allow_implicit_invocation: {policy[1]}\n"

    skill_file = path / "SKILL.md"
    text = skill_file.read_text()
    for old, new in HARDENINGS.get(path.name, []):
        if old not in text:
            raise ValueError(f"Jstack hardening anchor changed in {skill_file}: {old[:80]!r}")
        text = text.replace(old, new, 1)
    for relative_path, replacements in HARDENINGS.items():
        if "/" not in relative_path or not relative_path.startswith(f"{path.name}/"):
            continue
        target = path / relative_path.removeprefix(f"{path.name}/")
        target_text = target.read_text()
        for old, new in replacements:
            if old not in target_text:
                raise ValueError(f"Jstack hardening anchor changed in {target}: {old[:80]!r}")
            target_text = target_text.replace(old, new, 1)
        target.write_text(target_text)
    lines = text.splitlines()
    if not lines or lines[0] != "---":
        raise ValueError(f"missing frontmatter: {skill_file}")
    try:
        close = lines.index("---", 1)
    except ValueError as error:
        raise ValueError(f"unterminated frontmatter: {skill_file}") from error

    frontmatter = lines[1:close]
    name_line = next((line for line in frontmatter if line.startswith("name:")), None)
    description_line = next((line for line in frontmatter if line.startswith("description:")), None)
    if name_line is None or description_line is None:
        raise ValueError(f"missing name or description: {skill_file}")
    name = name_line.split(":", 1)[1].strip()
    if name != path.name:
        raise ValueError(f"frontmatter name {name!r} does not match {path.name!r}")
    if any(line.startswith("metadata:") for line in frontmatter):
        raise ValueError(f"source already has metadata; review the upstream schema before updating: {skill_file}")

    description = DESCRIPTION_OVERRIDES.get(
        name, decode_description(description_line.split(":", 1)[1], skill_file)
    )
    if not ACTIVATION_RE.search(description):
        readable = name.replace("-", " ")
        description = description.rstrip()
        if description[-1] not in ".!?":
            description += "."
        description += f" Use when the user asks for {readable} or the task clearly matches this workflow."
    preserved = [
        line
        for line in frontmatter
        if not line.startswith(("name:", "description:", "paths:"))
    ]
    new_frontmatter = [
        f"name: {name}",
        f"description: {json.dumps(description)}",
        "license: MIT",
        "metadata:",
        "  author: jstack-maintainers",
        "  source: michael-denyer/pstack-claude",
        f'  source-version: "{version}"',
        f"  source-commit: {commit}",
        "  owner: software-factory",
        f"  risk: {risk_for(name)}",
        f"  capabilities: jstack,{capability_for(name)}",
        *preserved,
    ]
    skill_file.write_text("\n".join(["---", *new_frontmatter, "---", *lines[close + 1 :]]) + "\n")

    display_name = " ".join(word.capitalize() for word in name.split("-"))
    if name.startswith("principle-"):
        short = f"Apply {name.removeprefix('principle-').replace('-', ' ')} with discipline"
        default = f"Use ${name} to apply this engineering principle to the current decision."
    else:
        short = SHORT_DESCRIPTIONS[name]
        default = f"Use ${name} to handle this task with the Jstack workflow and return a verified result."
    if not 25 <= len(short) <= 64:
        raise ValueError(f"short description for {name} must be 25-64 characters: {short!r}")
    agents = path / "agents"
    agents.mkdir(exist_ok=True)
    (agents / "openai.yaml").write_text(
        "interface:\n"
        f"  display_name: {json.dumps(display_name)}\n"
        f"  short_description: {json.dumps(short)}\n"
        f"  default_prompt: {json.dumps(default)}\n"
        + invocation_policy
    )


def main() -> int:
    args = parse_args()
    source = args.source.expanduser().resolve()
    source_skills = source / "plugins" / "pstack" / "skills"
    source_agents = source / "plugins" / "pstack" / "agents"
    if not source_skills.is_dir():
        raise SystemExit(f"not a pstack-claude checkout: {source}")
    if not source_agents.is_dir():
        raise SystemExit(f"pstack-claude agent definitions not found: {source_agents}")
    version = (source / "VERSION").read_text().strip()
    commit = git_value(source, "rev-parse", "HEAD")
    remote = git_value(source, "remote", "get-url", "origin")
    if "michael-denyer/pstack-claude" not in remote:
        raise SystemExit(f"unexpected source remote: {remote}")
    if git_value(source, "status", "--porcelain"):
        raise SystemExit("pstack-claude checkout must be clean")

    source_names = sorted(path.name for path in source_skills.iterdir() if (path / "SKILL.md").is_file())
    imported_sources = [name for name in source_names if name not in EXCLUDED]
    imported = [LOCAL_NAME_BY_SOURCE.get(name, name) for name in imported_sources]
    expected = set(DESCRIPTION_OVERRIDES) - set(LOCAL_NAME_BY_SOURCE.values()) | set(LOCAL_NAME_BY_SOURCE)
    if set(imported_sources) != expected:
        raise SystemExit("Jstack skill inventory changed; review additions and removals before importing")
    conflicts = [name for name in imported if (DESTINATION / name).exists()]
    legacy_destinations = [
        DESTINATION / source_name
        for source_name, local_name in LOCAL_NAME_BY_SOURCE.items()
        if source_name != local_name and (DESTINATION / source_name).exists()
    ]
    if conflicts and not args.replace:
        raise SystemExit(f"destination skills already exist; rerun with --replace: {', '.join(conflicts)}")
    if legacy_destinations and not args.replace:
        names = ", ".join(path.name for path in legacy_destinations)
        raise SystemExit(f"legacy skill names still exist; rerun with --replace: {names}")
    if AGENTS_DESTINATION.exists() and not args.replace:
        raise SystemExit("companion agents already exist; rerun with --replace")

    with tempfile.TemporaryDirectory(prefix="skillz-jstack-") as stage_name:
        stage = Path(stage_name)
        staged_agents = stage / "agents"
        shutil.copytree(source_agents, staged_agents)
        apply_jstack_branding(staged_agents)
        for source_name, local_name in zip(imported_sources, imported, strict=True):
            staged = stage / "skills" / local_name
            shutil.copytree(source_skills / source_name, staged)
            apply_jstack_branding(staged)
            if local_name == "poteto-mode":
                legacy_mapping = staged / "references" / "codex-tools.md"
                if legacy_mapping.exists():
                    legacy_mapping.unlink()
                shutil.copy2(HARNESS_TOOLS_TEMPLATE, staged / "references" / "harness-tools.md")
            normalize_skill(staged, version=version, commit=commit)

        portable_agents = stage / "skills" / "poteto-mode" / "references" / "agents"
        portable_agents.mkdir(exist_ok=True)
        for definition in staged_agents.glob("*.md"):
            shutil.copy2(definition, portable_agents / definition.name)

        for legacy in legacy_destinations:
            shutil.rmtree(legacy)
        if AGENTS_DESTINATION.exists():
            shutil.rmtree(AGENTS_DESTINATION)
        shutil.copytree(staged_agents, AGENTS_DESTINATION)
        for name in imported:
            destination = DESTINATION / name
            if destination.exists():
                shutil.rmtree(destination)
            shutil.copytree(stage / "skills" / name, destination)

    MANIFEST.parent.mkdir(exist_ok=True)
    MANIFEST.write_text(
        json.dumps(
            {
                "schema": "vendored-agent-skills/v1",
                "upstream": "https://github.com/michael-denyer/pstack-claude",
                "commit": commit,
                "version": version,
                "imported": imported,
                "excluded": EXCLUDED,
            },
            indent=2,
        )
        + "\n"
    )
    print(f"Built {len(imported)} Jstack skills from upstream {version} ({commit[:12]})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
