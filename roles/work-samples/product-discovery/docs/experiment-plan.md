# Experiment plan | activation after guided import

**Planned, not run.** Simulated baseline is not proof of treatment effect or a forecast of production traffic.

## Hypothesis and design

Compared with existing fictional import flow (control), guided mapping and idempotent recovery (treatment) will improve first-exception resolution within seven days of workspace creation. Assign eligible newly created workspaces 1:1 using a stable workspace-level assignment, stratified by size segment. Keep teammates in same assignment; exclude existing workspaces and internal test tenants before randomization, not based on subsequent behavior.

Primary intention-to-treat: number of assigned eligible workspaces resolving at least one exception within seven days / all assigned eligible workspaces with matured seven-day windows. Include non-importing users and failed imports. No exclusion for unsuccessful treatment exposure. Report enrollment, matured cohort, missing instrumentation and denominators separately. If material telemetry is missing, pause the decision rather than treating missingness as measured failure.

Secondary outcome: unique workspace with durable import success within seven days / same eligible denominator. Additional diagnostic outcomes: import validation failures per attempted import, first successful import time (among successes, report selection), support contact rate per assigned workspace, conversion from imported to activation (descriptive, post-treatment conditional).

## Power assumptions and duration

Baseline = 89/206 = 43.20%, from the fictional created-workspace cohort, **not** signup denominator 240. Planned absolute MDE +10 percentage points (43.2% to 53.2%); two-sided α=0.05; power=0.80; equal allocation; normal approximation for two independent proportions. See reproducible formula in `analyze.py` and actual computed sample size in `evidence/analysis.json`. Enrollment target divides required per-arm mature sample by 0.90 for a 10% buffer, then rounds up. The buffer is an operational planning margin, not permission to discard missing or unsuccessful outcomes. Recalculate in real rollout using representative actual baseline, clustering if needed and traffic; no fixed completion date. Under the purely hypothetical sample volume of 206 created workspaces per month, expect several months plus seven-day maturation.

No interim significance peeking; stop early only for safety or broken instrumentation, clearly record reason. At fixed mature sample report both arms' numerators, denominators, rates, absolute risk difference with 95% confidence interval and two-sided proportion-test p-value. A statistically significant positive estimate below the 10-point MDE is not automatically a product win. If data integrity or allocation mismatch is unresolved, do not interpret efficacy. Segment effects exploratory only.

## Guardrails and event instrumentation

| Metric | Denominator | Proposed decision threshold |
|---|---|---|
| Cross-tenant exposure | All validated imports and access attempts | Any confirmed incident blocks/pause and requires review |
| Duplicate durable records attributable to retry | All committed retry operations | Zero; any confirmed duplicate blocks/pause |
| Import commit failure | All valid import commit attempts, deduped by operation | Treatment no more than control +2 pp; investigate absolute counts |
| Support contact | Assigned matured workspaces | Treatment no more than control +5 pp; confidence/volume reviewed |
| Event integrity | Expected events reconciled with commit/assignment records | At least 99% match before decision; no PII in event payload |

Canonical events: experiment_assigned, workspace_created, import_previewed, import_validation_failed, import_retry_completed, import_succeeded, import_access_denied, help_opened, first_exception_resolved. Keys: pseudonymous workspace ID, stable assignment, event timestamp, event type, synthetic operation ID; no source CSV values. Success event linked to durable state, not button click.

## Decision protocol

Proceed to staged rollout only if primary effect is positive and statistically significant, point improvement meets the business threshold of +10 pp, guardrails pass and Data/PM/Security review approves. If direction positive but uncertain or below threshold, iterate/plan a fresh pre-registered test (do not selectively extend current trial). Stop/rollback if guardrail breach, meaningful negative effect, or integrity defect. Retain analysis, decision log and debrief.

**Observed uplift: none. No experiment, launch, production performance or customer success claim.**
