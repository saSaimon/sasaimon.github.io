# Stock Signal — delivery planning lab

An independent, synthetic Project Manager / Scrum Master work sample for
a fictional low-inventory alert feature. It demonstrates a reproducible
delivery forecast and decision governance, not ownership of a real rollout.
All dates, allocations, estimates and example decisions are fictional.
There is no invented Jira history, actual throughput, work completion or
release authorization.

**[Open the interactive recruiter dashboard](output/index.html)** ·
[Forecast JSON](output/forecast.json) · [Change impact CSV](output/change-impact.csv) ·
[Dashboard smoke evidence](output/dashboard-ui-smoke.json)

![Baseline dashboard preview](output/dashboard-baseline-preview.png)

## Scenario

A retailer wants alerts when product stock crosses a configured threshold.
The release covers event ingestion and deduplication, alert preferences,
history, accessibility, privacy/tenant controls, test automation, staging,
rollback and support handoff. An excluded enhancement is multi-channel
notification expansion; that would be managed as separate scope.

The three planned ten-business-day sprints have explicit goals:

| Sprint | Calendar (weekday-only example) | Goal | Role capacity / targeted work |
| --- | --- | --- | --- |
| S1 | Feb 1–12, 2027 | Outcome, contracts, design, test strategy, foundation | 65 / 21 person-days |
| S2 | Feb 15–26, 2027 | Implement and integrate end-to-end alerts | 64 / 31 person-days |
| S3 | Mar 1–12, 2027 | Validate, prepare candidate and facilitate go/no-go | 64 / 25 person-days |

Capacity is available role slots, not estimated velocity. Only this narrowly
scoped release is committed in the model; aggregate spare slots are not
interchangeable across specialties or claims of team utilization. Daily
availability constraints (planned reserves) make the scheduling calculation
reproducible. No story-point-to-day conversion or invented burn-down is used.

### Scrum / delivery operating rhythm (proposed)

- **Sprint planning:** confirm goal and prioritized ready items, dependency
  owner and acceptance, and role capacity; make committed scope explicit.
- **Daily Scrum:** inspect progress against the sprint goal and identify
  blockers; the Delivery Lead tracks cross-team dependencies without making
  the event a status report to management.
- **Backlog refinement:** before each sprint boundary, clarify acceptance,
  split uncertain work, update estimates/capacity and reforecast.
- **Review:** demonstrate completed work only if observed and capture feedback.
- **Retrospective:** note actual process evidence, select one owner-backed
  improvement for the next sprint; no fictional retrospective results.
- **Definition of Done:** agreed acceptance and automated/manual evidence,
  privacy/accessibility risks addressed, code/build and environment review,
  known defects triaged, handoff documentation usable. Release approval
  remains separate.

## Calculated forecast

| Metric | Baseline planned | CR-01 what-if (not approved) |
| --- | ---: | ---: |
| Backlog items | 28 | 32 |
| Estimated effort | 77 person-days | 88 person-days |
| Dependency-only CPM finish | Mar 12 | Mar 18 |
| Resource-levelled go/no-go forecast | Mar 12 | Mar 24 |
| Variance versus target | 0 business days | +8 business days |

CR-01 models an additional retention/deletion requirement raised by a
hypothetical privacy review, introducing four linked tasks and 11 extra
person-days. The planning model detects **S2 Backend demand of 12 days
against 8 available** and **S3 QA demand of 9 days against 8 available**;
role-specific capacity and downstream dependencies cause spillover rather
than implausible concurrent work. The modeled overflow requires 10 scheduled
person-days beyond the original target. This is a scenario, not a claim of
actual availability, approval or delay. Recommendation: rebaseline if approved
and protect mandatory privacy/regression gates.

## How the model works

- `data/plan.json`: goals, role calendars, tasks, owner roles, person-day
  estimates, target sprints, dependency IDs and acceptance evidence.
- `planner.py`: validates unique IDs and known dependencies, rejects cycles,
  computes dependency-only CPM with sprint start floors, then applies a
  deterministic earliest-feasible, role-capacity-aware scheduling heuristic.
  One task uses one slot per allocated working day, can pause around stated
  unavailability, and cannot start before all dependencies finish or its
  target sprint begins. No resource optimization or probabilistic prediction
  is claimed.
- CPM reports one tight path and all zero-float tasks, plus float versus the
  specified deadline. Resource-levelled dates are independently calculated;
  they are not same as CPM dates when staffing/availability constrains planning.
- Capacity rows reconcile targeted effort, scheduled person-days, inbound
  spillover, out-of-window demand and overage by role/sprint. Forecasts beyond
  S3 assume normal weekday capacity and need a real replan.
- `dashboard.py` produces a standalone interactive HTML report from the same
  calculated JSON; switching baseline/change updates milestone forecasts,
  capacity, critical-chain and backlog, and filters/search aid review.
- `data/raid.csv`, `data/readiness.csv`, `data/decisions.csv` document role
  ownership, triggers, response, evidence needs and hypothetical governance.
- `templates/` contains reusable CSV and Markdown starting points for
  actual planning, change control, RAID and go/no-go.

## Run / verify

Python 3.10+; the scheduler and model tests have no third-party dependencies.

```sh
python3 planner.py
python3 -m unittest discover -s tests -v
# Open output/index.html directly in any modern browser.
# Optional real-browser smoke on Chromium / installed Chrome:
npm ci
npx playwright install chromium
npm run test:dashboard
```

The 13 model validation tests check input integrity, dependency ordering,
capacity and spillover reconciliation, milestone dates, deterministic output,
scenario impact and refusal to invent actual completion. The dashboard smoke
contains eight actual browser checks: baseline rendering, change toggling,
capacity filters, search, download links, release readiness labeling,
deterministic return to baseline and narrow-screen layout.

[Model validation evidence](output/model-validation.txt) ·
[Real browser smoke JSON](output/dashboard-ui-smoke.json) ·
[Change scenario preview](output/dashboard-change-preview.png) ·
[Mobile preview](output/dashboard-mobile-preview.png).

## Release decision

**Not authorized.** Every readiness gate in this work sample is NOT VERIFIED.
The schedule shows forecast opportunities to obtain evidence, not evidence
that UAT, security checks, CI, regression, rollback or support handoff occurred.
A real delivery decision requires the authorized owner and actual executed
evidence, with any exception explicitly accepted by the appropriate role.
