# Discovery brief | FleetDesk

**Independent, synthetic portfolio sample.** FleetDesk is a fictional B2B mobility operations SaaS for small to large dispatch teams. Nothing here represents an employer, live telemetry, research interview, approved product plan, or measured commercial result.

## Problem framing

A dispatcher must create a workspace, import fleet/dispatch data, and resolve the first operational exception. Our fictional discovery hypothesis: teams struggle to map their CSV columns and recover from a validation failure, so onboarding fails before users experience value. The job to be done is *“When onboarding a fleet, get my existing records into the system safely so my team can act on exceptions the same day.”*

Personas: fleet administrator (sets up workspace, imports data); dispatcher (resolves queue exceptions); operations lead (monitors outcomes); support agent (helps recover blocked imports). Stakeholder interests: admins want quick and trustworthy setup, operations wants reliable records, engineering/security wants integrity and isolation, support wants actionable diagnostics, product wants activation.

## Evidence

The deterministic generator creates 240 fictional signup workspaces, each with a mature 14-day observation window and events in the first seven days. One workspace is the unit, not unique people or sessions.

| Stage | Count | Conversion from preceding stage | Dropped |
|---|---:|---:|---:|
| Signup | 240 | n/a | n/a |
| Workspace created | 206 | 206/240 = 85.8% | 34 |
| Import succeeded | 122 | 122/206 = 59.2% | 84 |
| First exception resolved | 89 | 89/122 = 73.0% | 33 |

Overall seven-day activation: 89/240 = 37.1%. For created-workspace eligible experiment: 89/206 = 43.2%.

Feedback is intentionally stratified: 48 import dropouts, 28 activated, 16 imported but not activated, 4 not created; 96 distinct synthetic workspaces. Among the 48 dropout feedback records, 26 mapping confusion and 14 retry lost progress = 40/48 (83.3%). This is a deliberately constructed case, **not** a statistically representative survey or causal result. No actual customer quotes were collected.

Large workspaces import 16/34 = 47.1% versus small 60/96 = 62.5%; n is small and composition differs. This suggests segment exploration, not evidence of a causal segment effect. Instrument failure reason and usability in a real environment before claiming either.

## Prioritization and assumptions

Five candidate opportunities are recorded in `data/opportunities.csv`. RICE reach is a one-cohort accessible opportunity, not a revenue forecast. Impact (0.25 minimal / 0.5 low / 1 medium / 2 high / 3 massive), confidence (0–1), effort (person-months) are illustrative assumptions. Selected O1 reaches 84 fictional created-but-not-imported workspaces: 84 × 2 × 0.8 ÷ 2 = 67.2. Compare reach across opportunities as a prioritization guide, not proof of value; O4/O5 reach is an upper bound. Stress all scores with confidence minus 20 percentage points and effort +50%; O1 remains ahead, but different assumptions may change rankings.

## Proposed next discovery steps (not performed)

1. Confirm event taxonomy and validate duplicates/late arrival; analyze imported-but-not-activated cohorts by input type.
2. Interview five invited fleet admins with real authorization: two small, two mid, one large. Observe attempts with representative synthetic CSV and ask what caused friction. Existing feedback themes guide questions, not conclusions.
3. Compare one preview prototype and current flow on time-to-map, ability to recover and perception of control; include keyboard and accessible error navigation.
4. Re-estimate engineering effort and security/data review constraints. Revisit scores if friction is not mapping/retry or downstream blockers dominate.

These are proposed activities only; no outside people have been contacted.
