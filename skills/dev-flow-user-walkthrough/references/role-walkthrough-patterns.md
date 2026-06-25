# Role Walkthrough Patterns

## Role Matrix

Build a matrix before using the browser:

| Role | User goal | Entry points | Allowed actions | Expected handoff |
| --- | --- | --- | --- | --- |

Use only roles supplied by project config or the user. If a role is missing, record the gap instead of substituting an administrator.

## Fresh Session Rule

Use a fresh browser session per role when possible:

1. Close or reset the browser context.
2. Navigate to the login page.
3. Sign in as the role.
4. Confirm the landing page and user identity.
5. Take a login/landing screenshot.

This prevents stale sessions from hiding authorization or data visibility bugs.

## Journey Writing

Write journeys in first person:

- Good: "I submitted the request and expected to see where it went next."
- Avoid: "The POST endpoint returned 200."

Every journey should include:

- Role identity and daily goal.
- Entry point.
- Main path.
- Branch or exception path when relevant.
- Handoff to the next role or status.
- Evidence needed to prove completion.

## Control Coverage

For each relevant page, cover:

- Primary commands.
- Row actions.
- Bulk actions.
- Filters/search/sort.
- Disabled states and permission-denied states.
- Import/export/template actions.
- Destructive confirmations.

Record expected behavior, actual behavior, and severity.

## Test Data Discipline

If a walkthrough creates data:

- Use `walkthrough.test_data_prefix` when configured.
- Record identifier, role, action, and cleanup recommendation immediately.
- Prefer reversible, low-impact data.
- Do not delete or cascade-clean data without user approval.

## Evidence

Capture:

- P0: screenshot plus exact step and observed error.
- P1: at least one screenshot or reproducible step sequence.
- OK: representative screenshots for key pages.
- Console/network errors when available, marked as existing or newly observed when that can be determined.
