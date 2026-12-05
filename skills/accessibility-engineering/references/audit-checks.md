# Audit checks

Choose checks for the actual interface and agreed target. Record the observed
result and the method used. A source-only observation does not establish runtime
behavior.

| Area | Check |
| --- | --- |
| Structure | Page language, title, landmarks, headings, reading order, and meaningful link text describe the content. |
| Controls | Native controls have accessible names; visible labels match the names users encounter. State and value changes are exposed. |
| Keyboard | Controls are reachable and operable, focus is visible and unobscured, and traps exist only for intentional modal behavior with an exit. |
| Composite widgets | Tabs, menus, comboboxes, and listboxes follow their matching APG keyboard and focus pattern. Ordinary links and lists keep native behavior. |
| Dialogs | Opening moves focus appropriately, the background cannot receive interaction while modal, closing works, and focus returns sensibly. |
| Forms | Labels, instructions, required states, errors, and recovery actions are associated with their controls. User input survives recoverable failures. |
| Updates | Loading, success, and failure feedback reaches assistive technology without excessive announcements or unintended focus moves. |
| Images and media | Informative images have useful alternatives; decorative images are ignored. Applicable captions and other media alternatives exist. |
| Visual states | Check text and non-text contrast using the applicable criterion and exceptions. Color alone does not carry information. Inspect actual rendered states. |
| Motion and input | Reduced motion retains essential feedback. Pointer gestures and drag operations have the required alternatives. |

## Text resizing and reflow

Check 200% text resizing where applicable. Separately test reflow at a width
of 320 CSS pixels for vertically scrolling content, commonly equivalent to a
1280-pixel viewport at 400% zoom. Content must retain information and function
without requiring scrolling in two dimensions, except parts whose meaning or
use requires that layout. A data table's exception does not exempt the whole
page. For horizontally scrolling content, check the corresponding 256 CSS-pixel
height condition. See [W3C's reflow guidance](https://www.w3.org/WAI/WCAG22/Understanding/reflow.html).

## Pointer targets

For WCAG 2.2 AA target size, check 24 by 24 CSS pixels or the criterion's spacing,
equivalent-control, inline, user-agent-control, or essential exception. Evaluate
the stated exception, not only the target's rectangle. Larger targets can improve
usability, but 44 by 44 is the enhanced AAA target rather than a universal AA
requirement. See [W3C's target-size guidance](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html).

## Evidence record

Use the project's report format. Otherwise, record one row per finding:

| Location and state | Barrier and criterion | Reproduction and evidence | Status | Fix or remaining check |
| --- | --- | --- | --- | --- |
| Actual element, route, or source location | Verified impact or an explicitly uncertain observation | Named tool, browser/input conditions, and observed result | Open, fixed and verified, or untested | Scoped correction or exact manual step |

Retain valid findings regardless of a scanner's severity label. An unavailable
screen reader, failed browser launch, or empty report is not a pass. Do not
invent screenshots, speech output, or keyboard results.
