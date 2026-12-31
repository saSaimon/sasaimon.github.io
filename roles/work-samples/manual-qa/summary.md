# Independent manual QA evidence summary

Baseline commit: `95d1256d3ef45ee3d9cd69887957814257dc9a73`. Actual observation timestamp: 2026-12-31T23:36:48.549317+00:00.

**42 designed / 30 attempted / 28 passed / 2 failed / 0 blocked / 12 not run.**

Actual outcomes are assistant-assisted browser/API observations, not human manual test executions or prior employer work. Initial run preserved: 27 PASS, 2 FAIL, 1 BLOCKED, 12 NOT_RUN. Final fresh run corrected an observation locator only and reproduced both genuine defects.

## Release gate: NO-GO on tested baseline

- MQ-BUG-001: critical stale prior-tenant response exposes synthetic alpha rows under beta identity; stop release until fixed and retested.
- MQ-BUG-002: major stale filter response displays processing records while shipped is selected.
- 12 designed cases remain NOT_RUN. No actual release decision or production finding.

## Traceability by risk family

| Area | Designed | Pass | Fail | Blocked | Not run |
|---|---:|---:|---:|---:|---:|
| Accessibility | 3 | 3 | 0 | 0 | 0 |
| Cancellation | 5 | 3 | 0 | 0 | 2 |
| Compatibility | 1 | 0 | 0 | 0 | 1 |
| Create | 3 | 3 | 0 | 0 | 0 |
| Idempotency | 2 | 0 | 0 | 0 | 2 |
| Pagination | 2 | 1 | 0 | 0 | 1 |
| Resilience | 4 | 1 | 2 | 0 | 1 |
| Responsive | 1 | 1 | 0 | 0 | 0 |
| Roles | 7 | 7 | 0 | 0 | 0 |
| Search | 3 | 2 | 0 | 0 | 1 |
| Session | 5 | 4 | 0 | 0 | 1 |
| Validation | 6 | 3 | 0 | 0 | 3 |

## Evidence navigation

- [Manual test plan + charters](docs/TEST-PLAN.md)
- [Detailed confirmed defect reports](docs/DEFECT-REPORTS.md)
- [Case inventory and actual results CSV](test-cases.csv)
- [Requirement traceability CSV](traceability.csv)
- [Final raw observations JSON](evidence/observations.json)
- [Initial raw observations JSON](evidence/initial-attempt/observations.json)
