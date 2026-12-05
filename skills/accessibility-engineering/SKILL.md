---
name: accessibility-engineering
description: "Audit existing interfaces and fix verified keyboard, screen-reader, and WCAG barriers."
license: MIT
metadata:
  author: Addy Osmani and Skillz contributors
  source: addyosmani/agent-skills
  source-commit: 57d90c8b288b6d87787e6451f24af6e095ef4488
  adaptation: curated-rewrite
  owner: software-factory
  risk: medium
  capabilities: addyosmani,accessibility-engineering
---

# Accessibility engineering

Audit an existing interface against the project's accessibility target. Inspect
real controls, states, and user journeys before changing them. For a project
without a target, use WCAG 2.2 AA as a proposed baseline and record that
assumption. A request to audit permits inspection; apply fixes when the task
includes remediation. Preserve the current design system and framework.

## Define the audit

Record the page or component, revision or deployment, relevant user roles,
journeys, states, browsers, viewports, and input methods. Include validation
errors, loading, empty results, dialogs, and dynamic updates where present.
Use representative fixtures within the existing task's access scope.

Read [the audit checks](references/audit-checks.md) for the relevant interaction.
Use the project's existing accessibility test integration and browser tools.
Do not install a framework or another browser runtime just for the audit.
Use supplied reports when execution is unavailable, but distinguish report
analysis and source inspection from tests you actually ran.

## Run checks and verify findings

1. Run the available automated audit on the chosen routes and states. Preserve
   the command, tool version, target revision, and full report. Interpret the
   tool's exit status according to its documentation. A runner error, missing
   report, or incomplete scan is an untested check, never a clean result.
2. Inspect each reported element in its actual context. Record its selector
   or source location, affected users, relevant criterion, reproduction steps,
   and evidence. Separate verified issues from uncertain findings. Do not
   treat tool severity as a complete conformance decision or ignore a verified
   violation because the tool calls it minor.
3. Exercise keyboard behavior with the control's intended pattern. Check
   logical tab order, visible focus, activation, modal entry and exit, and
   return focus. Use native semantics first. Enter activates links; native
   buttons support Enter and Space. Arrow-key behavior depends on the widget,
   not on every element arranged as a list.
4. Check names, roles, state changes, field errors, and announcements with an
   available screen reader. Record the actual browser and assistive-technology
   pair. A DOM or accessibility-tree inspection can identify likely issues,
   but does not prove screen-reader speech or navigation. Mark unavailable
   checks untested and give the exact remaining steps.
5. Inspect text resizing, narrow reflow, contrast, focus visibility, reduced
   motion, pointer targets, and alternatives to dragging. Test meaningful
   content and error states rather than a blank page or only the happy path.

Automated scans cover only part of the audit. A zero-violation report is not
proof of complete WCAG conformance. Avoid legal or certification claims.

## Fix and verify within scope

Prefer native controls, explicit labels, and existing accessible components.
Repair the cause before adding ARIA. Match composite widgets to the applicable
[WAI-ARIA authoring pattern](https://www.w3.org/WAI/ARIA/apg/patterns/), including
keyboard behavior and focus management. Do not add roles that promise behavior
the component does not provide.

Capture the failing case before the fix when possible. Make the smallest change
that restores the journey. Repeat the failed check and nearby interactions,
then run relevant project checks. Verify that visual changes preserve contrast
and focus in hover, error, expanded, and disabled states as applicable.
Do not suppress a valid finding just to obtain a green report.

## Deliver the result

Report the exact audit scope, revision, tools, browser conditions, and findings.
For each finding, give its status, evidence, impact, and fix or remaining action.
Include before-and-after evidence when available. Separate automated results,
manual results, source-only observations, and untested conditions. State the
remaining barriers without calling an incomplete audit a pass.

Reference: [WCAG 2.2](https://www.w3.org/TR/WCAG22/).
