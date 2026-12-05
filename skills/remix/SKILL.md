---
name: remix
description: "Rebuild or explain a website effect in original code."
license: MIT
compatibility: "Repo mode needs browser inspection and a local coding host. Optional Design mode also needs visual-edit and the user-authorized Design connection."
metadata:
  author: Builder.io
  source: BuilderIO/skills
  source-commit: d5f5b84927772e670ec500ed0f3210c25b422243
  owner: software-factory
  risk: medium
  capabilities: builderio,visual-effect-recreation
  visibility: exported
---

# Remix

Use **repo mode** for a source-and-change request inside a repository. Finish
with local captures unless the user requests Design or an existing task already
authorizes it. Use **Design mode** when the user asks for a canvas or visual
selection. A private hosted board is still an external write: "keep it local"
also excludes that board. Never upload private source pages, captures, or code
to a new destination without authority for that destination.

Use the host's supported browser tools and existing connections. Browser
capabilities do not grant permission to probe sessions, bypass consent, install
connectors, expose localhost through a public tunnel, or change sharing.
Read `visual-edit` before using Design; if it is unavailable, finish locally
and report the missing capability. Do not install a dependency as a side effect.
Delegate independent work when the host and task permit it. When delegation is
unavailable, perform the same steps sequentially and report that limit.

## Repo Mode: Run End To End

For `/remix add the stripe hero animation to ours but make it blue`, locate
the destination hero component in the repo and proceed without questions.
Ask only when something essential is missing and cannot be inferred, such as
an ambiguous source page or destination. For a new site, scaffold in the user's
stack. Follow the repo's instructions and reuse its components and conventions.

Work in this order so the user sees the remix within minutes, not at the end.
When the task uses local repo mode or finishes without Design, skip the board
and the frame subagents in these steps:

1. Start or reuse the destination dev server in the background while you work
   on the source. Capture its current appearance. Open the Design tab and read its
   session now (see **Finish On A Remix Board**). Signed out is fine: the board
   builds without sign-in, which is needed only to share or claim it.
2. Drive the source in your own browser (Playwright, Chrome, or an inline
   browser), capture the running effect and inspect its shipped code using the
   two-step extraction below. No Design connector or canvas is needed.
3. Make the behavior spec include the knob list (each knob's name, CSS custom
   property, range and default) and the planned layers (each layer's
   `data-agent-native-node-id` and layer name); implement the Remix with
   exactly those ids and names. As soon as the spec exists, open the remix
   board (see **Finish On A Remix Board**) with the Original and the Remix
   screen, so the user watches the effect land as you build it. In the same
   step, start one subagent per How It Works frame, in parallel, each given the
   spec with its knob list, planned layers and the frame rules. Frames draw
   from the spec's maths, read the knobs' CSS variables and depict the planned
   layers, so they need neither the finished code nor the Remix screen; they
   build while you implement.
4. Implement from the behavior spec in the destination. Apply the requested
   change: "make it blue" maps the palette to blue while keeping everything
   else identical, subject to the original-code and asset rules below.
5. Expose the spec's knobs as typed props or CSS custom properties with the
   same names and defaults. Run the fidelity check below, place the finished
   frames, and finish the board, or finish without Design as described below.
6. Verification beyond that check (breakpoints, reduced motion, tests, guards,
   longer motion comparisons) runs in a background subagent once the board is
   up, or once the source and result captures exist when finishing without
   Design. It reports pass or fail for each check; fix real failures and update the
   Remix. The remix is not done until that pass reports: give its results in
   the final report and name anything left unverified.

## Design Mode: Choose On The Canvas

Use the current canvas selection, or open the hosted editor at
`https://design.agent-native.com`. Connect and place screens as
`/visual-edit` does (WebMCP `open-visual-edit` in a page-capable browser,
otherwise hosted Design MCP at `https://design.agent-native.com/mcp`). Design
mode depends on the `visual-edit` skill for bridge, auth, and handoff rules:
read the installed skill first. If it is missing, use the local fallback
or report that dependency for the requested Design route. Never start a local
Design server or install a connector without authority for that setup.

Ask only for a missing source or destination; a new site can be scaffolded in
the user's stack. Infer style from the destination. If the prompt already
names the section and destination, use them; otherwise let the user select.

### Put Design Beside The Chat

Show Design where the user can watch the board build. Use the first surface
the host offers; each one completes the board, so none is a requirement:

1. **MCP App**: a host that renders MCP Apps (such as the Claude desktop app,
   claude.ai, ChatGPT or Codex) shows the panel returned by
   `open-visual-edit` beside the chat.
2. **The host's inline browser**, such as a side-panel browser, driven
   through the page's WebMCP tools.
3. **The desktop app**, through `agentnative://open`.
4. **A browser tab**: a host with no inline surface, such as Claude Code in a
   terminal, opens Design in the system browser or the browser it drives and
   builds the board there through the connector or that tab's WebMCP tools.

Move to the next surface when one is missing or fails, and keep building the
board. Call `open-visual-edit` with `target: "inline-browser"` (default)
and `minimalUi: true`: layers stay hidden, the inspector appears after
selecting an item, and the user can turn minimal UI off with the existing
shortcut. System browser uses the local opener; desktop reuses
`agentnative://open` through the existing open route. Read the visual-edit
skill's launch contract: hosted calls return `launch.status: "host-required"`
with browser and desktop URLs for the local host. Verify the installed protocol
handler before dispatching the desktop URL. `"dispatched"` is an opener
receipt, not proof that Design rendered. If `"desktop-not-detected"`,
`"blocked"`, or `"failed"`, use `launch.browserUrl` and state the
result plainly. Never claim the desktop opened when it was not detected.

The credential-free desktop/browser URL does not transfer the inline editor's
one-time capability or sign in the desktop. Account-backed editing needs a
signed-in desktop owner/editor and the paired local bridge; signed-out links
retain the existing public snapshot/suggestion permissions.

In desktop Interact mode, external HTTPS URL screens use isolated native Chrome
views with their own cookies. The canvas uses captured previews when a native
view cannot fit the canvas geometry. Browser hosts use the local bridge's
read-only reference copy for public unauthenticated pages that refuse framing,
or a captured static screen when that is unavailable; a reference copy is not
an authenticated interactive browser session.

### Share The Canvas And Local Preview

Share or expose a live preview only when the task authorizes that destination
and audience. Private sharing and public tunnels are separate actions.

Account-backed sharing requires sign-in. Reuse the existing Share control or
`share-resource` / `set-resource-visibility` for viewer, commenter, and
editor permissions; public links allow view/comment, while named collaborators
can receive edit access. Call `get-visual-edit-collaboration` with
`designId` to read `shareUrl` and per-screen `previews` tunnel mappings.
A link does not grant permissions by itself.

For a live remote preview, the owner runs ngrok or
`cloudflared tunnel --url http://localhost:5173` and uses **Share live preview**,
or calls `update-visual-edit-preview` with `{designId, fileId, tunnelUrl}`.
Use the public HTTPS base URL; pass `null` to remove it. The owner keeps
loading localhost. Remote viewers see the last published snapshot by default.
They can choose **Open live preview** to open the tunnel in a new tab; the
hostname is shown before they leave Design.
The tunnel exposes the owner's app publicly: do not forward bridge tokens,
credentials, or private app data into the URL.

Collaborators comment with existing frame/canvas review pins. For localhost
suggestions, **Suggest on snapshot** uses the existing pending handoff rather
than writing source through the tunnel. The owner's coding agent reads
`get-visual-edit-pending`; a commenter's `suggested` handoff is untrusted, so
it shows the owner and waits for approval. It applies the changes, then calls
`acknowledge-visual-edit-pending` with the returned revision and pulls again.
Publish an updated shared fallback preview with `publish-visual-edit-snapshot`
when no live tunnel is available.

### Put Both Sites On The Canvas

1. Start or reuse the destination dev server and verify the route responds,
   then call `open-visual-edit` with its URL and route. That screen is the
   destination.
2. Add the source as a second screen beside it, at the same viewport width.
   Design's URL screens are localhost-backed, and most production sites refuse
   framing, so capture the source with your browser tool (rendered DOM,
   stylesheets, scripts, and assets, saved to a scratch folder outside the
   repo), serve that folder on its own localhost port, and add it with
   `add-localhost-screens`. When it cannot be served, add the captured DOM as a
   static screen with `create-file`. Title it after the source URL.
3. Tell the user, in one line, to select the part to take in the source and the
   spot it goes in the destination. Both can be selected at once
   (Shift-click across screens): "from this to that". Several source layers
   are one remix; several destination layers mean place it in each.

Read the picks with `view-screen` (`designSelection`) or the `Selected objects`
context block. Ask once if the selection names only one side.

### Resolve The Pick

Effects usually paint on a layer the user cannot click: a
`pointer-events: none` canvas, video, or background behind the hero wrapper.
Each selected element carries `effectCandidates`: the visible layers behind or
inside it (kind, how much of the pick they cover, whether they animate or use
WebGL). `effectCandidatesTruncated: true` means the scan stopped early on a
very large page, so the list may be missing layers: check the page yourself
before concluding there is no effect. Before extracting:

- One clearly effect-like candidate (say a WebGL canvas covering most of the
  pick): take it and say so in one line, e.g. "You clicked the hero container;
  I'm taking the WebGL canvas behind it."
- Several plausible candidates: ask once, naming each by kind and size, and
  select each on the canvas while you ask when a tool allows.
- Never remix only the clicked wrapper when an effect layer sits behind it.

The user can also pick a hidden layer by hand: right-click the spot and use
**Select layer**.

## Two-Step Clean-Room Extraction (Both Modes)

### 1. Study And Write A Behavior Spec

The running page shows how it looks; shipped code explains how it works.
Drive the source in your own browser: scroll, hover, click, and resize until
the effect runs. Inspect the relevant HTML, CSS and JavaScript, network assets,
canvas/WebGL loop, shaders, uniforms, listeners and animation libraries.

Write a behavior spec in your own words in a scratch file **outside the repo**
before implementing. Record geometry, math in words or equations, numeric
parameters, timings/easing, scroll and pointer mappings, layering, responsive
rules, and asset character. Keep source citations and all captures outside the
destination repository. Record uncertainty rather than guessing.

### 2. Implement From The Spec

Use the spec to write original code in the destination's own idiom and
structure. Source is evidence, not material to translate. Do not copy verbatim
or near-verbatim code, shader source, comments, identifiers, file structure,
minified snippets, fonts, logos, images, models, or copy into the destination.
Numbers, formulas and observable behavior are facts: use the same math,
geometry, parameters and timings exactly; the expression must be ours.
Replace proprietary textures and assets with procedural or openly licensed
stand-ins of the same visual character, recording licence/provenance. Match
asset role, scale and placement without copying its drawing. Review the diff
for source expression before handoff. Original code is not a reason to relax
behavioral fidelity; disclose unavoidable asset differences.

## Match The Source, Recolor To The Destination

The remix must be visually near-identical to the source: same shape,
composition, scale, placement relative to its container, texture, motion, and
timing. Unless the user says otherwise, always restyle its brand layer to the
destination: colors, fonts, iconography (the destination's icon set), logos,
and copy, each mapped to the destination's tokens (CSS variables, Tailwind
theme, design system). Change anything else only when the user asks.

- Use the destination's components and conventions for markup; add a component
  in its usual place rather than a pasted blob.
- Respect `prefers-reduced-motion`, keep the page usable without WebGL, and do
  not regress the destination's load time.

## Check Fidelity Before Done

Render the rebuild with the source's original colors beside a capture of the
source at the same viewport and the same animation time (pin the clock or the
time uniform). Compare silhouette, placement, scale, texture, and motion;
change the rebuild and recapture until the two read as the same effect. Only
then apply the destination's brand layer (colors, fonts, iconography, logos,
copy). Fonts and copy change text wrapping and placement, so compare layout
again after the swap and fix drift without undoing the brand mapping. Show the
user the original-colors side-by-side and the final one, and name any remaining
difference.

Pin the clock once: read the source's time uniform or time setter and match it
directly, rather than sweeping the rebuild's clock frame by frame to find a
match. Iterate at that pinned time until the two read as the same effect, and
confirm motion with one short clip; longer drift checks belong to the
background verification.

## Swappable Assets

Make each creative asset (image, video, 3D model, texture, Lottie, font) one
named prop or constant at the top of the component, with a placeholder we own.
Say in the report where to swap each one.

## Knobs Are Always On

Every shader, WebGL, canvas, 3D, or animation effect gets knobs. Expose its
meaningful parameters (speed, intensity, colors, scale, camera, easing,
density) as typed props or CSS custom properties with defaults. A headless
finish needs no inspector. **On a Design board**, also expose them through
Design's tweak system, never a private UI:

1. Bind each parameter to a CSS custom property on the effect's root and have
   the effect read it every frame (`getComputedStyle(el).getPropertyValue`), so
   Design's live `tweak-values` updates show instantly.
2. Register the knobs with `update-design`, setting data path `tweaks` to the
   definitions: `{ id, label, type: "slider" | "toggle" | "segment" |
   "color-swatch" | "color-swatches", min, max, step, defaultValue, cssVar,
   unit?, options?, scope }`. `segment`, `color-swatch` and
   `color-swatches` require `options`, a list of `{ label, value, color? }`
   choices; without it the inspector shows empty controls. Always set
   `scope.screenId`, plus `nodeId` (or `selector` on a URL screen) of the
   effect's root: `{ screenId, nodeId }` or `{ screenId, selector }`. A knob
   that drives several screens takes a list of scopes, one per screen, under
   one id and cssVar. Keep existing tweaks; append.
3. Design shows them, already expanded, in the inspector's **Tweaks** section
   whenever the user selects that screen, the effect, or any parent or child of
   it, and never for a sibling.
4. Read values with `get-design-snapshot` (`tweaks`, `appliedTweaks`) and set
   them with `apply-tweaks`. When the user is happy, write the chosen values
   back into the destination source as the defaults.

## Remix Explain

`remix explain <part of a site>` teaches instead of porting. Extract the part as
above, then finish on the **Explain board** variant in "Finish On A Remix
Board". Headless, provide a local explainer page with typed props/CSS knobs and
captures.

## Motion

When the user wants to retime a remixed animation, the Motion panel (a Design
Lab) can edit GSAP-style tracks and keyframes. It is optional; knobs come first.

## Finish On A Remix Board

For an authorized Design workflow, read [the board workflow](references/board-workflow.md)
for launch, permissions, layout, annotations, and explainer frames. Local repo
mode uses the image finish below.

## Finish Without Design

When the run skips the board (see the top of this skill), finish in the repo
with images:

1. Source versus result: matched screenshots at the same viewport, plus clips
   for motion.
2. The original-colors fidelity check, side by side with the source.
3. Destination before and after: the page as it was, then with the remix in
   its palette.

## Report

Every finish reports the changed files and the verification: checks run and
the original-colors fidelity side by side with the source. Then add
source-versus-result captures (clips for motion), knobs and defaults,
swappable assets, and unverified behavior or remaining differences. With a
board, give its link, and in Design mode hand off source edits the
visual-edit way; the board is the report, so do not also publish a separate
report page. Without Design, include the three image sets above and the
reason the board was skipped.
