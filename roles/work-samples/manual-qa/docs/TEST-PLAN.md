# Manual and exploratory QA plan — OrderFlow

**System:** independent local fictional order-management application. Contract: [OrderFlow CONTRACT.md](https://github.com/saSaimon/orderflow-quality-platform/blob/95d1256d3ef45ee3d9cd69887957814257dc9a73/docs/CONTRACT.md). Tested baseline commit: `95d1256d3ef45ee3d9cd69887957814257dc9a73`. No real customer records, production API, company credentials or employer environments.

**Goal:** demonstrate senior manual QA judgment: risk selection, boundary values, negative paths, exploratory timing, independent data verification, defect evidence and a defensible release recommendation. Forty-two designed cases; a bounded subset of 30 actual assistant-assisted browser/API observations. These are distinct from human manual execution and from the full automated OrderFlow suite.

## Risk-driven coverage

| Risk | Example consequence | Priority | Traceability |
|---|---|---|---|
| Tenant/session context isolation | Previous tenant records render under another tenant's identity | P0 | AUTH-02, RES-01 |
| Role authorization | Viewer can mutate orders | P0 | AUTH-03 |
| Order/cancel state integrity | Wrong total; cancellation without confirmation; duplicate audit | P1 | ORDER-01/02/03, CANCEL-01/02 |
| List/filter race or stale page | Wrong order acted on; misleading filtered list | P1 | LIST-01/02, RES-02 |
| Failure recovery | Error cannot be understood or recovered from | P1 | RES-03 |
| Usability and access | Keyboard controls inaccessible; layout unusable | P2 | UX-01/02/03 |
| Rapid duplicate activation | Ambiguous UI behavior if no product requirement | P2 | RES-04 |

## Exploratory charters

| Charter | Timebox suggestion | Mission / evidence |
|---|---:|---|
| C01 — Identity and tenant walls | 15 min | Sign in, switch, reload, attempt foreign ID reads, role-based writes; independently check 401/403/404 and actual records (MQ-001–012) |
| C02 — Transaction boundaries | 20 min | Exercise minimum/maximum, blank/invalid data, normalization, idempotency; reconcile actual API totals and events (MQ-013–023) |
| C03 — Cancellation decisions | 15 min | Dismiss vs confirm, shipped and already-cancelled, missing confirmation; check state and event count (MQ-024–028) |
| C04 — Findability and concurrency | 20 min | Search, empty state, pagination, delayed requests, filter out-of-order responses, account switch with pending loads; screenshots before and after (MQ-029–037) |
| C05 — Usability / access | 15 min | Keyboard, labels, small viewport, live feedback, alternate browsers. Record real accessibility tree and observed scope; no claim of WCAG conformance (MQ-038–042) |

Timeboxes are suggested, not reported hours. Use separate synthetic DB, localhost, documented test accounts. No production mutation or security scanning.

## Triage and release gates

- **PASS:** documented expected behavior directly verified with actual output/evidence.
- **FAIL:** observed behavior conflicts with a defined requirement. Investigate source, record classification and reproduce; no inferred pass.
- **BLOCKED:** evidence unavailable due to a test harness/environment prerequisite; record reason separately and retest.
- **NOT_RUN:** designed but not attempted. Requirement-gap exploratory checks remain unexecuted until independently investigated.
- Impact/severity separate from scheduling priority: P0 privacy/authorization or severe data correctness; P1 core functional/state behavior; P2 usability and lesser issues. An external Android system ANR is environment, not automatically product defect.

Exit requires all critical authorization/session cases pass; no unresolved critical/high defect; core create/cancel evidence; remaining cases completed or explicitly risk-accepted by responsible human owner. This work sample is **NO-GO** on the tested baseline due to two confirmed stale-response defects, one critical tenant-context exposure; 12 designed cases remain unexecuted. No actual release approval or deployment.

## Limitations

Only one controlled local Chromium desktop/small viewport and local API. No real user, UAT, native device, external browser farm, production network or actual customer data. Network timing tests hold real local responses, not fabricated service results; transient-503 test intentionally uses a controlled fixture. API tests demonstrate server enforcement for specified synthetic cases, not global service security. Full browser/accessibility compliance, performance, mobile native behavior and real device coverage are outside this sample.
