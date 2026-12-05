# Source refresh, December 5, 2026

## Scope and result

All nine source repositories recorded by Skillz were checked against the
revisions below. Eight advanced. Vercel's source is unchanged. The collection
grows from 148 to 152 skills, with package metadata version 2.9.0.

The review covers each source's relevant skill inventory and selected
integration changes. It does not claim an audit of every unrelated Cursor
plugin, excluded helper, external service, or model-driven workflow.
[Source receipts](../vendor/upstream-review.json) record exact commits,
entrypoint hashes, license hashes, and the scope of the review.

| Source | Reviewed revision | Decision |
| --- | --- | --- |
| [Builder.io](https://github.com/BuilderIO/skills) | `d5f5b84927772e670ec500ed0f3210c25b422243` | Refresh 25 existing workflows and add `remix`. |
| [Jstack port](https://github.com/michael-denyer/pstack-claude) | `12c312016126ccb7243fb2e8103580ffbb1e0dde` | Refresh 64 existing skills and add `reframe`, from port 0.9.177. |
| [Addy Osmani](https://github.com/addyosmani/agent-skills) | `57d90c8b288b6d87787e6451f24af6e095ef4488` | Review 26 entries; refresh seven adaptations and add accessibility auditing. |
| [Vercel before-and-after](https://github.com/vercel-labs/before-and-after) | `8306d34f459b6704e08e6adb5829fcddb0dc3557` | Unchanged. Preserve the local formatter correction. |
| [Greptile](https://github.com/greptileai/skills) | `33672c8734fce5b926922647db3b357972c13621` | Skill entrypoints are unchanged. The bundled CLI and plugin changes are outside this distribution. |
| [Cursor pstack](https://github.com/cursor/plugins/tree/main/pstack) | `a19705b938adff9da71d626b13e8c7901370f8ef` | Refresh `unslop`; take `reframe` through Jstack. Defer `no-prose`. |
| [Michael Shimeles rstack](https://github.com/michaelshimeles/rstack) | `cdc284ac12248c451324b801125c2e9121b235a7` | The former skills URL redirects here. Seven source skill bodies are unchanged. |
| [David Ondrej](https://github.com/davidondrej/skills) | `b73cd99980e300e7070c00a7b32280189ffb40cb` | Review 52 active skills after path flattening. Refresh four current receipts and preserve one removed-source adaptation. |
| [Matt Pocock](https://github.com/mattpocock/skills) | `f72828b1963140a33111a18bb3c4c64ebac305bc` | Refresh 39 namespaced workflows and add experimental `mattpocock-perfect-docs`. |

All 303 aggregate source and license hashes, including retained historical
records, match their recorded commits. Imported supporting resources are also
bound to source commits and vendor manifests.

## New workflows

| Skill | What it adds |
| --- | --- |
| [accessibility-engineering](../skills/accessibility-engineering/SKILL.md) | Audit an existing interface, verify findings, apply scoped fixes, and report actual automated and manual coverage. Local references cover reflow, pointer-target exceptions, and evidence. |
| [remix](../skills/remix/SKILL.md) | Recreate a website effect in original code. Repository work defaults to local output; a hosted Design board needs authority for that destination. |
| [reframe](../skills/reframe/SKILL.md) | Revisit a question or problem statement when its framing blocks useful progress. |
| [mattpocock-perfect-docs](../skills/mattpocock-perfect-docs/SKILL.md) | Audit source-backed documentation, examples, reference coverage, links, redirects, and reading order. Upstream marks it experimental. |

The accessibility adaptation works without a sibling skill, upstream persona,
or automatically installed scanner. An independent instruction walkthrough
identified source defects in the upstream checkout fixture while distinguishing
them from untested browser and screen-reader behavior. A 20-pixel target was
left for a spacing/exception check instead of automatically reported as an AA
failure. The failed browser launch was reported as untested.

## Improvements to existing workflows

Jstack's PR watcher handles approval-gated workflows, queued jobs, incomplete
suites, pagination, expected revisions, and cloud REST reads. Updated helpers
improve worktree and transcript checks. Shorter planning and reflection methods
preserve task authority and Mission Control precedence. Skillz does not install
upstream native routing hooks. See [the Jstack review](JSTACK_REVIEW.md).

Builder.io updates app selection, reconnect behavior, Visual Edit launch handling,
preview sharing, and app handoffs. Its shared app-quality-bar dependency is
explicit; prior review criteria remain available as a bundled fallback when
that shared gate is unavailable. Matt's workflows update implementation,
review, handoff, ticket/spec, and wiki guidance. The port preserves superseded
ADR history and corrects documentation-reference assumptions. See
[the Builder/Matt review](BUILDER_MATT_REFRESH_2026-12-05.md).

Curated engineering guidance recognizes slow code pasted inline, follows
matching WAI-ARIA interaction patterns, checks CI action/runner compatibility,
verifies recovery authentication, and clarifies session-secret validation and
connection-time SSRF controls. Existing API, migration, observability, and
database access corrections remain. See [the Addy review](ADDYOSMANI_REVIEW.md).

The unslop body drops from 878 to 381 words while retaining all 28 stable
numbered rules and the local activation metadata.

## Import and provenance fixes

The Jstack generator previously discarded source Codex invocation policies.
It now preserves valid explicit-only settings and rejects unknown policy data.
All 24 principle skills retain their source's explicit-only policy.

Builder and Matt transformations previously modified the installed collection
before all transformations succeeded. Both now finish transformations in a
temporary tree before replacing existing packages. Regression fixtures confirm
that transformation errors preserve the previous collection. This does not
claim transactional recovery from every filesystem failure during replacement.

A collection-level source revision could misidentify a skill retained after
upstream removed it. The catalog now uses the retained skill's actual revision,
rejects malformed retained revisions, and rejects disagreement between skill
metadata and the vendor receipt.

The create-readonly-db-role adaptation remains based on
`8aa01cf45110ae378bdf5c319cd41ac8fdbdf448`. It is absent from current David
upstream, so its source and license receipts stay in a separate retained record.
The other four adaptations use current flattened source paths. The
[David review](DAVIDONDREJ_REVIEW.md) accounts for the current inventory.

The catalog contains 152 entries without failures. Automatic discovery
descriptions use 6,333 bytes within the unchanged 8,000-byte budget. There are
54 explicit-only Codex policies. Catalog entries remain untrusted and not
runtime-qualified by default; source tracking does not confer runtime trust.

## Selection decisions

Keep Jstack's duplicate unslop, optional statechart visualization, and
ketchup-video media workflow excluded. Cursor's new no-prose entry overlaps
existing structural-check guidance and prescribes a multi-model evaluation
process. It remains outside this distribution.

David's new gemini-review adds provider-specific routing and fixed model
choices. Occams-razor overlaps evidence and simplification methods, while state
overlaps status recaps. All three remain excluded. Archived integrations were
not installed. Rstack's new external stageshow recommendation does not add
that dependency to Skillz.

Licenses and notices remain with the imported packages. This refresh changes
the repository; it does not install personal skills or change live services,
schedulers, hooks, deployments, or production roles.

## Validation

The unchanged starting checkout passed all 254 Python tests, including the
recorder suite.

| Regression control | Before | After |
| --- | --- | --- |
| Jstack invocation-policy handling | Five failures and one valid control | Six cases pass |
| Builder/Matt transformation isolation and plain-reference namespacing | Three failures against the original generators | Three cases pass |
| Retained-source provenance and metadata agreement | Six failures and one valid control | Seven cases pass |

Source-group checks passed 331 Bun watcher tests, 101 helper fixture tests,
TypeScript checking, syntax checks, and deterministic regeneration of 253
Jstack package files. Builder/Matt generation reproduced 284 files and all
196 source hashes matched. These are local fixtures and package checks, not
live external-service qualification.

An independent implementation review found no actionable defects and passed
116 focused tests. It verified 276 hashes across the Builder, Matt, Addy, and
David manifests plus the retained historical source and license hashes.

The combined tree passes all 274 Python tests, including the recorder tests.
Compilation, catalog validation, release metadata, local links, and whitespace
checks pass. An isolated copy install contains 152 shared skills, 152 Claude
skills, and four companion agents. A second install skips all current copies.
All nine upstream default heads still match the recorded review revisions.

The bundled skill-creator validator accepts three new skills. It rejects
remix's existing portable compatibility field because its field allowlist does
not include that field. The repository's package checks validate the full
152-skill collection; useful compatibility metadata was retained.

Local browser execution remains unverified: the environment returned HTTP 403
when downloading pinned Chromium. Hosted browser CI and the Greptile outcome
are reported separately in the pull request.

Run the current checks with:

```sh
python3 -m pytest tests -q
python3 -m compileall -q scripts skills myskills
python3 -m myskills validate
python3 scripts/check_release.py v2.9.0
git diff --check
bun test skills/poteto-mode/scripts/watch-pr
```

Run the existing browser suite where its pinned Chromium is available:

```sh
npm ci --prefix scripts/myskills-browser
npx --prefix scripts/myskills-browser playwright install chromium
node tests/myskills-browser.mjs
```
