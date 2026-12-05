# Visual review fallback

Use this fallback only when the scaffold has no `app-quality-bar` skill. It
preserves the review criteria from Builder.io's MIT-licensed
[November 2 source](https://github.com/BuilderIO/skills/blob/f4f10b8d513476c24bd995ceac5294bcdd6ee15c/skills/turn-into-app/references/review-loop.md).
It is a local review contract, not evidence that the unavailable shared gate ran.

## Capture and score

Capture the populated domain landing page at desktop and 390px widths, in
light and dark themes, then exercise the primary agent action. Use the host's
permitted tools. Wait for fonts and layout to settle before comparing captures.
Keep screenshots and measured output beside the review report.

Score each row from 1 to 5. A 5 meets the stated target, a 3 is usable with a
named gap, and a 1 is absent or broken. Require a mean of at least 4, no row
below 3, and no automatic failure. Explain any row that does not apply.

| Criterion | Target |
| --- | --- |
| First viewport | Populated domain objects and a clear primary action. |
| Domain fit | Layout follows the user's objects and work. |
| Hierarchy | Primary, secondary, and supporting content are distinct. |
| Chrome | No duplicate titles or text that repeats visible data. |
| Sample data | Varied, plausible records, edge cases, and consistent numbers. |
| Typography | Clear scale, readable line length, tabular numbers where useful. |
| Color | Design tokens, readable states, and a consistent accent. |
| Polish | Clear hover, press, and focus states, with usable controls. |
| Agent interaction | Busy, success, retry, and failure states stay on the object. |
| Mobile | A usable 390px layout with readable detail and touch targets. |
| Dark mode | Text, status, charts, and images remain legible. |
| Accessibility | Semantics, keyboard access, visible focus, contrast, and non-color cues. |

Automatic failures include an unexpected sign-in screen, the wrong landing
route, an empty or form-only home where a populated object view is required,
scaffold placeholders, clipped controls, horizontal page overflow, raw
Markdown in rendered prose, and new browser console or page errors. Honor a
product requirement for a wizard or form; do not reject that requirement merely
because this collection normally prefers object views.

## Exercise the real path

Walk through the landing page, create or edit an example object, run its
primary action, and read the persisted result back after a reload. Check
keyboard use, error recovery, cancellation where offered, and a narrow viewport.
Use isolated sample data and mock or sandbox side effects where needed.

With a configured AI provider, verify that the result lands and persists.
Without one, verify the connection path and that the object leaves its busy
state; record the provider-backed result as untested. A screenshot of a button
does not prove its callback, model request, or persistence worked.

## Review and stop

Fix related findings in one batch and recapture. Use two passes by default;
use a third only for a concrete remaining issue within the task's time budget.
Do not mark unresolved failures as passed when the budget ends.

When an independent reviewer is available, give it the brief, rubric, and raw
captures without the implementation narrative or expected score. Keep the
lower score for disputed rows until evidence resolves them. If a required
independent review is unavailable, report that gate as pending and finish the
other permitted work.

Report the captures, scores, exercised actions, observed results, remaining
gaps, and exact version tested. Separate local execution, local verification,
build readiness, deployment, and verification of the live deployment.
