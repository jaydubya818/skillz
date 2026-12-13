# Licensing and attribution

This repository is a collection of independently sourced skills. It does not
apply one blanket license to every directory.

- Jstack-derived skills originate in
  [Cursor's pstack plugin](https://github.com/cursor/plugins/tree/main/pstack),
  copyright 2026 Lauren Tan, and are used under the MIT license. This
  repository imports the cross-harness port from
  [`michael-denyer/pstack-claude`](https://github.com/michael-denyer/pstack-claude).
  The complete license and upstream notices are in
  [`skills/poteto-mode/references/licenses/`](skills/poteto-mode/references/licenses/).
  This also includes the Cursor team-kit notice and the MIT notice for
  `thermos`, its review skills, and their companion agents. The bundled
  `NOTICE.md` identifies each original source.
- `before-and-after` carries its PolyForm Shield 1.0.0 license in
  [`skills/before-and-after/LICENSE`](skills/before-and-after/LICENSE).
- `greploop` and `greploop-apps` carry the MIT license in their skill
  directories.
- `unslop` carries its MIT license in
  [`skills/unslop/LICENSE`](skills/unslop/LICENSE).
- The 26 skills recorded in
  [`vendor/builderio.json`](vendor/builderio.json) originate in
  [`BuilderIO/skills`](https://github.com/BuilderIO/skills), copyright 2026
  Builder.io, and are used under the MIT license. Each imported skill directory
  includes the complete upstream `LICENSE` notice so standalone installs retain
  the required attribution.
- The eight adaptations recorded in
  [`vendor/addyosmani.json`](vendor/addyosmani.json) derive from
  [`addyosmani/agent-skills`](https://github.com/addyosmani/agent-skills), copyright
  2025 Addy Osmani, under the MIT license. Skillz contributors rewrote and
  extended the workflows as documented in
  [`docs/ADDYOSMANI_REVIEW.md`](docs/ADDYOSMANI_REVIEW.md). Each adapted directory
  retains the complete upstream MIT notice, including supporting references.
- The five adaptations recorded in
  [`vendor/davidondrej.json`](vendor/davidondrej.json) derive from
  [`davidondrej/skills`](https://github.com/davidondrej/skills), copyright 2026
  David Ondrej, under the MIT license. Skillz contributors adapted the workflows
  as documented in [`docs/DAVIDONDREJ_REVIEW.md`](docs/DAVIDONDREJ_REVIEW.md).
  Each directory retains the complete upstream MIT notice.
- The 40 namespaced workflows recorded in
  [`vendor/mattpocock.json`](vendor/mattpocock.json) derive from
  [`mattpocock/skills`](https://github.com/mattpocock/skills), copyright 2026
  Matt Pocock, under the MIT license. Each directory retains the
  complete upstream MIT notice. Integration changes are documented in the
  [December 5 review](docs/BUILDER_MATT_REFRESH_2026-12-05.md).
- Skills originating in
  [`michaelshimeles/skills`](https://github.com/michaelshimeles/skills) retain
  their source history and any license included with the source skill.
- The skills listed in
  [`vendor/external-skills.json`](vendor/external-skills.json) are not part of
  this repository. The linker clones them from their upstream repositories
  under each upstream's own terms, which the manifest records.
  `tommyjepsen/awesome-ux-skills` and `hursh-shah/codex-design-skill` ship no
  license file, so do not redistribute their content.

Files without an explicit license notice remain subject to their respective
copyright holders' rights. Consult the named source and bundled license before
redistributing an individual skill outside this collection.

The integration metadata, installer, vendor tooling, and Mission Control
compatibility changes do not replace or broaden an upstream license.
