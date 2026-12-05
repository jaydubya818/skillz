# Builder.io and Matt Pocock refresh

Reviewed on December 5, 2026. The source snapshots are:

| Source | Reviewed revision | Packaged skills |
| --- | --- | --- |
| [Builder.io](https://github.com/BuilderIO/skills) | `d5f5b84927772e670ec500ed0f3210c25b422243` | 26 |
| [Matt Pocock](https://github.com/mattpocock/skills) | `f72828b1963140a33111a18bb3c4c64ebac305bc` | 40 |

The Builder source has 21 commits since its previous pin. Matt's source has
39. The review covers changes to the canonical skill trees, their resources,
and their licenses. Builder's duplicate `turn-into-app` plugin distribution
is not imported because the canonical skill already contains that workflow.

## New workflows

[`remix`](../skills/remix/SKILL.md) studies a website effect, records its
behavior, and rebuilds it with original code in the destination project.
It compares source and result captures, exposes configurable parameters,
and checks responsive behavior and reduced motion. The Skillz port defaults
to a local result. It uses a hosted Design board only when the task authorizes
that destination. Detailed canvas instructions load from a separate reference.

[`mattpocock-perfect-docs`](../skills/mattpocock-perfect-docs/SKILL.md) reviews
or builds a library's documentation around quick starts, learning material,
task guides, and API reference. It checks examples against code, public API
coverage, links, and redirects. It retains upstream's experimental status.
Its port distinguishes a forward reference from a dependency cycle and checks
configuration entries against configuration definitions, rather than the
public-export list. Shell examples receive appropriate syntax or fixture
checks without running live setup.

## Updated behavior

Builder's Agent-Native app workflow reads the current selection, updates the
existing view, reports partial app-discovery failures, and gives a reconnection
path without reinstalling the plugin. Visual Edit updates launch handling,
signed-out boards, suggestion revisions, and live-preview sharing. Existing
user scope still controls sharing and public tunnels.

App creation now distinguishes Builder handoff modes and preserves the local
user's first browser visit. The source delegates visual quality checks to a
scaffold skill called `app-quality-bar`. Skillz names that dependency and
bundles a fallback based on the prior reviewed rubric. A missing shared gate
remains unverified; the fallback does not claim to have run it. The port also
preserves project authentication rules and requires task authority for a
deployment, even when a provider is configured.

Matt's code review now includes uncommitted and untracked work. Implementation
fetches a ticket's spec and commits the implementation before review, then
commits fixes separately. Handoffs carry a timestamp and tell the next agent
to recheck live state. Chief of Staff uses an existing wiki, keeps dated claims,
and delegates with pointers to source artifacts. Tracker guidance now queries
the actual sub-issue frontier and accounts for bounded contexts.

The port retains superseded ADRs by default instead of deleting decision
history. Cross-skill references keep the `mattpocock-` prefix, including plain
phrases such as "the `mattpocock-pr` skill." All 24 existing explicit-only
policies remain intact. Nine Matt workflows are now marked experimental.

## Refresh reliability

Both generators complete their transformations in a temporary tree before
replacing existing skills. A changed resource anchor or a failed transformation
therefore leaves the existing collection intact. Builder also checks the exact
reviewed commit before writing. The manifests record 78 Builder source hashes
and 118 Matt source hashes, including the applicable license files.

Run the reviewed generators from the repository root:

```sh
python3 scripts/vendor_builderio.py /path/to/BuilderIO-skills --replace
python3 scripts/vendor_mattpocock.py /path/to/mattpocock-skills
```

Use clean source checkouts at the recorded revisions. Review changes before
moving those pins or replacing the recorded source hashes.

## Verification

The original generators reject the new source inventory or revision before
the refresh. Three regression controls fail against the original generator
code and pass after the changes: Builder transformation failure preserves
existing files, Matt transformation failure preserves existing files, and
plain skill references stay namespaced.

The focused package, Matt, and refresh tests pass after the import. Repeating
both generators reproduces all 284 skill and manifest files exactly. All 196
source hashes match the reviewed checkouts. The integration review updates
the aggregate source receipts, catalog, release metadata, and final test count.

These checks verify packaging and refresh behavior. They do not claim live
qualification of hosted Design, Dispatch, Builder deployment, or every
model-driven workflow.
