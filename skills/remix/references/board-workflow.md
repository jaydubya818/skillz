# Remix board workflow

Read this only for an authorized Design workflow. The local-mode and sharing
limits in [SKILL.md](../SKILL.md) still apply.

## Contents

- Launch and permissions
- Board layout
- Canvas annotations
- Explainer frames

## Launch and permissions

Open Design as `/visual-edit` does (same launch targets and links) and lay out
one board, left to right, at the same viewport size.

A board needs no sign-in. Before the first launch, read
`/_agent-native/auth/session` from the Design tab: a session with an
`email` means signed in; a failed or non-OK read is unknown, so retry it
rather than treating it as signed out. Signed in (or through the connector),
launch with `newDesign: true` so the board is a new project the user owns.
Signed out, call the page's `open-visual-edit` with `withoutBridge: true`
and the app's `devServerUrl` (required even without a bridge);
it starts a new board and opens it in the tab. Once the tab shows the board,
the page registers that board's tools (`create-file`, `update-file`,
`update-design`, `rename-screen`, `apply-tweaks`, `list-files`,
`get-design`, `get-design-snapshot`, `migrate-board-objects-to-file`);
discover them again after the navigation. They write only to that board. A
signed-out board shows no localhost screens, so the Original is the captured
static screen and the Remix is an inline screen. Do not ask the user to sign
in to build it. Sign-in is needed only to share the board, save it to an
account, or generate: the board's **Share** control sends the user through
sign-in, and the board then moves into their account. If a write is refused for permission, stop that write and report the
missing grant. Create a separate board only when the task already authorizes
that destination; never use a new board to bypass a denied operation.

1. **Original**: the source screen from "Put Both Sites On The Canvas" (live
   where it frames, else the served capture, else a static snapshot).
2. **Remix**: the destination with the rebuilt effect, as a localhost screen
   when a visual-edit bridge is connected for its dev server, else an inline
   screen of the rebuilt section.
3. **How it works**: a row of 3-5 small inline screens beneath, one stage of
   the technique each (geometry, motion, camera, shading, palette), each a
   live exploded view of the remix screen's layers (see **How It Works
   Frames**) driven by the remix's knobs.

Title screens with `rename-screen` ("Original · stripe.com", "Remix",
"Folded plane"), then size and place them in one `update-design` call:
`screenMetadata.<id>` `{ width, height, heightMode: "fixed" }` and
`canvasFrames.<id>` `{ x, y, width, height }`. Lay out in canvas pixels, every
gap edge to edge (numbers for 1440×900 screens and 600×460 explainers):

- Top row: a 420 px band from y 0 to 420 holds the headers, notes and
  Design's screen labels, so Original and Remix start at y 420. Original x =
  0; Remix x = Original x + Original width + 400 (1840), a 400 px gap.
- How it works: its 600 px band starts 280 px below the top row's bottom
  (420 + 900 + 280 = 1600), so explainers start at y 2200, 160 px apart, the
  row centred under the top row: first x = (3280 − row width) / 2, where 3280
  is the top row's width.
- The board title and technique line sit above y 0.

**Explain board** (`remix explain`): the same board with no Remix group, so
Original then How it works. Keep the same layout, regions, headers, notes,
connectors and explainer frames; leave out the Remix screen, its region and
header, and the Original-to-Remix connector, and draw one connector from
Original down to How it works. Number the sections "01" and "02", drop the
"Only colors, fonts and icons changed" note, and scope each knob to the
explainer screens and, when inline, the Original. Center the explainer row
under Original: first x = Original x + (Original width − row width) / 2.

### Annotate The Canvas

Use the board like a whiteboard, styled as an editorial page: paper,
hairlines and quiet type, not sticky notes or heavy arrows. Canvas annotations
live in the design's board file, `__board__.html`. Call
`migrate-board-objects-to-file` once; it is idempotent and creates the file.
Then find the file's id in `get-design` `files` and write it with
`update-file`. Each annotation is a direct `<body>` child, absolutely
positioned in canvas coordinates (the same space as `canvasFrames`), with
`data-agent-native-node-id`, `data-agent-native-layer-name` and
`data-an-primitive` (`rectangle`, `text`, `ellipse` or `arrow`). That makes
each one an editable layer. Add:

- A paper region behind each group (Original, Remix, How it works): warm
  off-white, a 3 px warm-grey hairline border, 6 px radius, about 100 px past
  the frames. Set `canvasBackground` to a slightly darker warm grey in the
  same `update-design` call. Earlier body children paint below later ones; screens paint above.
- A section header in each region's top band: an Inter title (about 84 px,
  weight 600), a 3 px hairline running right, and a serif-italic index at its
  end ("01", "02", "03"; EB Garamond, else Georgia). Above everything, a board
  title (Inter, about 112 px), a serif-italic one-line technique and a
  full-width hairline.
- Margin notes, not stickies: small grey Inter (about 34 px) under the header
  rule, each line led by a serif-italic note number. Use the source
  URL, "Only colors, fonts and icons changed" and "Each explainer reads
  the remix's own knobs". On an Explain board, which has no Remix, the last
  note says the explainers share one set of knobs, and the Original too
  when it is inline.
- A serif-italic step index ("01"…) on a hairline above each explainer.
  Design's screen label carries the step name, so name screens plainly.
- Thin ink connectors (3 px, dark warm grey, small triangle head): Original to
  Remix, Remix down to How it works, and between explainers. An arrow is an
  `<svg data-an-primitive="arrow" overflow="visible">` with a `<path d="M 0 0
  L 192 0" stroke-width="3" marker-end="url(#id)">` and a triangle
  `<marker id="id">` in its `<defs>`.

Keep each header and its notes inside its band from the layout above. Inside a
`style` attribute, quote font names with single quotes; a double quote ends
the attribute.

Explainer and Remix knobs are the same tweaks: the explainer's speed knob is
the remix's speed tweak, scoped to both screens, and both read its one cssVar.
Turning a knob in any frame updates the remix too. Every frame runs live in
Interact mode; inline frames keep the knob values there, but a localhost or URL
screen loads as itself in Interact and shows its source defaults, so judge its
knobs in Edit.

### How It Works Frames

Explain how the screen works, not the technique in the abstract. The row is a
left-to-right series of steps; each card is an exploded view of the Remix's
real screen at that step, its layers pulled apart in depth so you can see what
each one paints:

- Layers are thin flat planes in the screen's proportions and corner radius,
  stacked in 3D and spread along the depth axis: `preserve-3d` under a
  perspective, each plane at `translateZ(i * gap)`, the stage at about
  `rotateX(55deg) rotateZ(-40deg)` (or the same oblique projection in SVG).
- Each plane holds that layer's real content: the destination page's text and
  buttons, the effect canvas at that step (vertex grid, bent grid, grain in
  greys, palette), the background. Empty, clip and mask layers are dashed
  outlines; content layers are filled. The front plane is the composited
  result. At most a tiny source note ("same as stripe.com") in the margin.
- Label each plane beside it, outside the plane, in tiny uppercase Inter or
  serif italic ("PAGE", "EFFECT CANVAS", "CLIP", "RESULT"), with a hairline
  leader where needed.
- Steps read as one story, for example: the page exploded into text, effect
  canvas and background; the effect canvas exploded into its passes; the
  canvas behind the text and its clip; the result collapsed with its knobs.
- An explode control animates between collapsed (the real screen) and
  exploded. Idle, the stack breathes or turns slightly; dragging tilts it;
  hovering a plane lights it in the accent and dims the others.
- A small config panel in one corner in our paper style, never a dark
  lil-gui: 3-6 rows with the explode toggle, the step's 1-3 real knobs as
  sliders and optionally a layer toggle, updating the planes live.
- Show an in-figure config panel only when `window.__anInteract` exists or the
  frame is running standalone; hide it in Design Edit, where the inspector's
  Tweaks section is the only knob surface. Design adds `window.__anInteract`
  after the design's own scripts, so check for it on `DOMContentLoaded` or
  later. Never animate knob values on their own: every frame follows the shared
  tweaks, and a value changes only when the user changes it.
- At most one handwritten note per card (Caveat or Gochi Hand, else serif
  italic) with a hand-drawn arrow to the key plane ("the shader only paints
  this layer").

Draw on warm paper with a faint grid, thin ink lines and four warm greys, with
exactly one accent; colors the step is about (a palette, the final hero) appear
as content, and a dark destination stays dark on its planes. No building-block
or hardware metaphors and no flowchart of labelled boxes.

- A 600×460 card: number (serif italic) and title at the top, a short
  interaction hint and the live readout at the bottom. No labels inside a
  plane; its own headline and buttons are content.
- Calm and live: idle motion pauses on hover or focus, E toggles explode, S
  slows, and `prefers-reduced-motion` holds it still.
- One model of true values drives motion and readout: read the shared tweak
  CSS variables from `:root` every frame, with the spec's real parameter names
  and formulas.
- Parts are layers. Wrap each plane, and each on-figure control, in its own
  absolutely positioned HTML element with `data-agent-native-node-id` and
  `data-agent-native-layer-name`, present in the static HTML and moved by the
  script, so a click in Edit selects that part. Scope each knob to the Remix's
  node and to the planes that embody it: selecting a plane shows only its
  knobs, selecting the frame shows them all. In Interact, dragging a panel
  slider or on-figure control sets its CSS variable inline on the frame's
  `:root` (`document.documentElement.style`) and does nothing else:
  Interact knobs are local to that frame, never save, and reset on reload.
  Only the inspector's Tweaks section saves a tweak for every screen. When it
  changes a tweak, Design drops the frame's inline override of that variable
  and fires `agent-native:tweak-values` on `window`; resync the panel's
  rows from `:root` then.
- Small and self-contained: framework-free JS, CSS 3D and inline SVG, at most
  two webfonts, never embedded images or base64 fonts; a design has a size
  limit.
