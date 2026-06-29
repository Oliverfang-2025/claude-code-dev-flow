# UX Heuristics

Score each role/page with `P0 Blocker`, `P1 Usability`, or `OK`.

## Entry Reachability

| Check | OK | P1 Usability | P0 Blocker |
| --- | --- | --- | --- |
| Can the user reach the feature from a natural landing page? | One or two obvious steps | Hidden in a secondary menu | Not findable |
| Does the label use user language? | Clear business wording | Slightly technical | Internal code or unclear abbreviation |
| Are important pending items visible? | Badge, count, or clear list | Text-only hint | No visible signal |

## Exit Continuity

| Check | OK | P1 Usability | P0 Blocker |
| --- | --- | --- | --- |
| After an action, is the next step clear? | Toast, redirect, or next action | Ambiguous success message | No feedback |
| Is the new/changed record visible? | Auto-refresh or highlighted | Manual refresh needed | User must leave and re-enter |
| Can validation errors be fixed in place? | Field-level message, data preserved | Generic message | Data lost or blocked |

## Reference Reachability

| Check | OK | P1 Usability | P0 Blocker |
| --- | --- | --- | --- |
| Can related entities be searched in place? | Search/select dialog | Limited dropdown | User must type opaque IDs |
| Are references named clearly? | Business name plus context | Name only | Raw IDs only |
| Can users inspect linked records? | Link or detail drawer | Link opens awkwardly | No way to inspect |

## Efficiency Baseline

| Check | OK | P1 Usability | P0 Blocker |
| --- | --- | --- | --- |
| Repeated work has bulk actions | Bulk action exists | Only partial bulk support | Repeated manual loop required |
| Common filters are available | Saved/quick filters | Advanced filters only | No usable filtering |
| Imports guide users | Template and row-level errors | Template only | Fails without actionable errors |

## Error Messaging

| Check | OK | P1 Usability | P0 Blocker |
| --- | --- | --- | --- |
| Message is user-readable | Explains what happened and what to do | Generic failure | Raw stack trace or code |
| Auth errors guide action | Says missing permission or session expired | Shows 401/403 only | Redirect or blank state with no explanation |
| Destructive actions confirm the object | Names the affected object | Generic confirm | No confirmation |

## Overall Rating

- Any P0 on a role/page makes that role/page P0.
- Any P1 and no P0 makes that role/page P1.
- All OK makes that role/page OK.
- The feature is P0 if any required role journey is P0.
