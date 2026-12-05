# Jstack integration review

The current import is 0.9.177 at
`12c312016126ccb7243fb2e8103580ffbb1e0dde`, reviewed on December 5, 2026.
It contains 65 skills. The initial integration below is historical.

## December 5 refresh

The refresh adds `reframe`, which helps name a problem precisely, checks each
example against its source, and rewrites the user's description using the
verified terms. It also updates all 64 existing Jstack skills and their
supporting files.

The main changes are:

- The PR watcher distinguishes approval-gated runs, queued first jobs, and
  incomplete suites from a repository with no CI. It checks the expected head
  and can use REST reads when a supported cloud session refuses GraphQL.
- The watcher installs its pinned runtime dependency in a user cache, so it can
  run from a read-only skill installation. Its fixture and transport tests cover
  query failures, pagination, changing heads, and retry budgets.
- Architecture, explanation, rationale, and reflection workflows load less
  boilerplate. Removed source prompts and the obsolete orchestration playbook
  are removed from this distribution too.
- All 24 principle skills retain the upstream Codex explicit-invocation policy.
  `poteto-mode` reads a relevant principle by path. The generator now rejects
  unreviewed Codex metadata instead of silently discarding it.
- Worktree checks account for hidden tracked edits and autostashes, as well as
  work that is behind or diverged from the exact remote trunk reference.
- Runtime guidance distinguishes an active wait from a scheduler that can wake
  the agent after the turn ends. The portable mapping checks the exposed agent
  schema, worker lifecycle, current transcript, and checkpoint write result.

Local adaptations still preserve task authority, Mission Control precedence,
separate writing worktrees, project-local verification, direct-install agent
names, and existing approval decisions. The new worker instructions preserve
those same boundaries. Multi-phase verification remains proportional to the
change. Reflection follows an already authorized source-repository update.

Native upstream hooks and extensions remain outside this distribution.
Runtime references and `setup-jstack` make that distinction explicit. The
optional `statechart` and `ketchup-video` skills remain deferred, and `unslop`
keeps its separately maintained definition.

The previous generator refused the new source inventory before writing files.
A focused regression reproduced the loss of Codex invocation metadata; the
updated generator preserves both boolean values, keeps normal discovery when
no policy is supplied, and rejects unknown source metadata.

Local validation passed 35 package, installer, and generator checks, plus 331
Bun watcher tests and TypeScript checking. Another 101 upstream fixture tests
ran against the imported transcript, resume, playbook, and worktree-audit
helpers. Rebuilding from the same source reproduced all 253 Jstack package
files byte for byte. These checks use fixtures and do not claim a live review,
merge, or scheduled wake-up on any host.

## Decision

Vendor the 53 unique skills from
[`michael-denyer/pstack-claude`](https://github.com/michael-denyer/pstack-claude)
v0.9.30 at commit `45f768349a6d7d7e71509fee3f5bccfad54b3bad`.
Keep this collection's `unslop` definition because the upstream tree contains
the same skill name and Mission Control rejects ambiguous definitions.

The imported work originates in
[Cursor's pstack plugin](https://github.com/cursor/plugins/tree/main/pstack),
created by Lauren Tan and released under the MIT license. Jstack is the name of
this repository's integration, not a claim of original authorship.

The imported tree includes 30 user-facing workflows and 23 internal
`principle-*` references. Its source files, scripts, and relative references
stay intact. `scripts/vendor_jstack.py` applies the integration layer and
`vendor/jstack.json` records the exact input.

## What the integration adds

- MIT license declarations and source provenance on every imported skill
- Mission Control `owner`, `risk`, and capability values under portable
  `metadata`
- `agents/openai.yaml` for Codex display and explicit invocation
- the upstream `poteto-agent` and `comment-sicko` definitions for packaged
  plugins and direct Claude installations
- concise trigger descriptions, with a package-wide budget test that keeps the
  full collection discoverable without loading skill bodies up front
- one canonical skill tree for Claude Code, Codex, Cursor, custom runtimes,
  and Mission Control

## Safety and compatibility changes

Jstack's core methods are strong: design before implementation, test observable
behavior, inspect blast radius, keep work reviewable, and use evidence. Several
defaults were too broad for a governed software factory. The vendor tool makes
these changes every time the source is refreshed:

- `mission-control-delivery`, system instructions, user instructions, and
  repository rules take precedence over `poteto-mode`.
- Reversible work can proceed only inside the authorized contract. External
  writes do not become authorized because they can be undone.
- Team messages, ticket changes, eval launches, publication, merge, deployment,
  spending, and destructive cleanup require explicit task authority.
- Product and preference decisions remain with the Product Owner. Experiments
  inform those decisions; they do not replace them.
- Pull-request playbooks can hand off verified local work when commit, push, or
  PR publication was not requested.
- Worktree cleanup no longer treats untracked files as disposable or escalates
  automatically to recursive deletion.
- Transcript workflows use the active harness's workspace-scoped history and
  never search unrelated project histories.
- Project verification skills can use `.claude/skills/` for Claude-only work
  or `.agents/skills/` for Codex, Cursor, and shared project discovery.

## Recommended operating model

Use `mission-control-delivery` first for non-trivial Mission Control work. It
binds the Attempt to scope, authority, evidence, and handoff. Then use
`poteto-mode` to select a workflow and load only the applicable public skills
or principles.

Do not preload the full collection. That wastes context and increases instruction
collisions. The descriptions are the routing layer; the selected `SKILL.md`
files are the execution layer.

Good default routes:

| Work | Skills |
| --- | --- |
| Feature or fix | `mission-control-delivery`, `poteto-mode`, `new-feature`, then `architect` or `tdd` as applicable |
| Architecture review | `how`, `why`, `blast-radius`, `architect` |
| High-risk review | `interrogate`, `thermo-nuclear-code-quality-review` |
| UI verification | `evidence-driven-testing`, `before-and-after` |
| Pull-request follow-through | `babysit`; add `greploop` only when Greptile is the requested reviewer |
| Documentation | `technical-writing`, then `unslop` |
| Long unattended run | `show-me-your-work` plus the selected bounded playbook |

## What not to make automatic

- Do not port the upstream Claude Code `SessionStart` hook into this collection.
  Codex has no equivalent hook, and unconditional injection would bypass
  project-specific routing and consume context on trivial tasks.
- Do not auto-enable multi-agent fan-out. Use it only when a selected workflow
  requires independent parallel work and the harness allows it.
- Do not auto-publish imported skills to the Mission Control Registry. Review,
  version, evaluate, and publish them through the normal governed path.
- Do not silently replace existing user-level skill directories. Run the
  installer with `--dry-run`; use `--replace` only after reviewing the named
  backups.

## Updating the vendor

Clone or fetch the upstream repository, inspect its release notes, then run:

```bash
python3 scripts/vendor_jstack.py /path/to/pstack-claude --replace
python3 -m pytest tests/ -q
git diff --check
```

Review changes to `vendor/jstack.json`, every reported hardening anchor, the
cross-runtime map, and the upstream notices before accepting the refresh. The
tool stops if upstream changes a hardening anchor or introduces its own
`metadata` schema, so those changes cannot silently erase the integration
policy.
