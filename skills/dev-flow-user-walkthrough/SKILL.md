---
name: dev-flow-user-walkthrough
version: "3.2.0"
description: "Use after implementation, before release, or when users report a feature is hard to use, to validate a web app from real user roles rather than developer assumptions. Runs role-based browser walkthroughs, journey closure checks, button coverage, UX heuristic review, screenshots/console/network evidence, and produces a remediation plan. Project-specific URLs, roles, auth, data setup, and cleanup rules must come from `.dev-flow/config.md` or explicit user context."
---

# Dev-Flow User Walkthrough

Run a user-perspective validation pass. The goal is to find workflow breaks and usability issues that ordinary E2E assertions can miss.

## Required Inputs

Load `.dev-flow/config.md` first. Use these fields when present:

- `e2e.frontend_url` or `walkthrough.frontend_url`
- `test_accounts` or `walkthrough.roles`
- `walkthrough.report_dir`
- `walkthrough.screenshot_dir`
- `walkthrough.test_data_prefix`

If roles, auth, or frontend URL are missing, ask the user for them or mark the role coverage as blocked. Do not invent credentials.

## Guardrails

- Use real browser interaction tools when available. Prefer click/fill/wait/navigation primitives over script injection.
- Validate with non-admin roles when permissions matter. Admin-only walkthroughs may hide authorization defects.
- Do not write production data. For non-production data creation, use the configured test prefix and record every created artifact.
- Do not auto-create roles, permissions, or database rows unless the project config or a project-specific skill explicitly authorizes it.
- Do not clean up test data without user approval of the exact scope.

## Workflow

1. Environment check.
   - Confirm frontend is reachable.
   - Confirm required browser tool is available.
   - Confirm role credentials and auth flow.

2. Feature topology.
   - Identify entry points, pages, dialogs, primary actions, and role-specific access.
   - Build a role x page/action coverage matrix.

3. Persona journeys.
   - For each role, write a first-person journey using `templates/persona-journey.md.tmpl`.
   - Include the user's goal, expected next step, and what evidence will prove success.

4. Role walkthrough.
   - Start each role in a fresh browser session.
   - Follow the journey with real clicks and form fills.
   - Capture screenshots for every blocker and representative successful paths.
   - Record console and network errors when tooling supports it.

5. Button and control coverage.
   - Cover visible primary buttons, row actions, bulk actions, filters, disabled states, and destructive confirmations.
   - For each control, record expected behavior, actual behavior, and severity.

6. UX heuristic review.
   - Read `references/ux-heuristics.md`.
   - Score entry reachability, exit continuity, reference reachability, efficiency, and error messaging.

7. Report and remediation plan.
   - Write the report using `templates/walkthrough-report.md.tmpl`.
   - Write the remediation plan using `templates/remediation-plan.md.tmpl`.
   - Route P0 blockers into `/dev-flow:full` or an equivalent full repair flow.

## Severity Labels

| Label | Meaning |
| --- | --- |
| P0 Blocker | The user cannot complete the workflow, hits an error, or cannot find a required entry point. |
| P1 Usability | The workflow completes but is confusing, inefficient, poorly messaged, or likely to cause mistakes. |
| OK | The interaction is clear, reachable, and gives timely feedback. |

## Output

Provide:

- Overall P0/P1/OK counts.
- Role coverage matrix.
- Journey results with evidence paths.
- Button coverage table.
- UX heuristic table.
- Test data list and cleanup recommendation.
- Remediation plan path.

## References

- Role walkthrough patterns: `references/role-walkthrough-patterns.md`
- UX heuristics: `references/ux-heuristics.md`
- Persona journey template: `templates/persona-journey.md.tmpl`
- Walkthrough report template: `templates/walkthrough-report.md.tmpl`
- Remediation plan template: `templates/remediation-plan.md.tmpl`
