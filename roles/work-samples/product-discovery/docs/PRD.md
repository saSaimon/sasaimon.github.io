# Product requirements | Guided data import

**Portfolio planning artifact for fictional FleetDesk.** Status: Proposed / unapproved. Owner: Product. Development, release and experiment have not occurred.

## Outcome and scope

Enable a created workspace to import a valid dispatch CSV safely and activate through its first exception. Increase seven-day activation among created workspaces. In the illustrative baseline, 89/206 (43.2%) achieved activation; experiment planning assumes a minimum detectable improvement of +10 absolute percentage points. This is a hypothesis, not a promised or observed uplift.

In scope: default mapping suggestions with manual correction; sample rows and required-field validation; import preview; row-specific error feedback; correction and retry preserving mappings; idempotent durable commit status; access restrictions; tracking canonical events and support guidance.

Out of scope: dashboard customization; weekly reports; first-exception walkthrough (later O2); live third-party integrations; automatic irreversible destructive edits; AI inference; payment; migrations of historical records.

## User journeys

**Admin** creates workspace → uploads synthetic CSV → previews mapped columns → corrects required fields → validates → commits → sees durable import status → lands on queue. If rows fail, show actionable row reasons; allow correction and retry using the same import identity. Keep previously confirmed mappings but make overwritten values explicit.

**Non-admin** sees role restriction and authorized support path. No raw payload from another tenant or administrative record access.

**Support** sees documented failure categories and non-sensitive import reference so users can recover.

## Contract and acceptance criteria

Full story-level traceability in [stories.csv](../data/stories.csv). All ownership assignments are illustrative.

- Required columns: fictional vehicle reference, operational zone, last-seen timestamp. Preview exposes missing/duplicate mapping and cannot commit invalid required fields. An unknown optional column is ignored only with visible confirmation.
- Validation categorizes CSV shape, missing value, malformed timestamp, unknown zone, and duplicate reference. Every row outcome is accounted for: accepted + rejected = total input rows. No silent discard.
- A successful commit persists accepted rows atomically with an import operation record. On failure, no success message or activation event; state is recoverable. A corrected retry cannot duplicate a prior successfully committed workspace-scoped reference. Same key/different payload results in explicit conflict.
- Authorization derives workspace and role from verified context, not uploaded CSV. Viewer/non-admin cannot mutate. The system denies attempts across tenants without leaking records.
- Show committed import status on page reload. Provide clear progress/retry and keyboard-operable mapping; error messages associate with fields and are not color-only.
- Unique durable success event is generated after confirmed commit, not UI click; deduplicate idempotent retry. If an unknown error occurs, give safe reference ID rather than payload.
- No personal identifiers in analytics. Illustrative scaling goal: bounded 5,000-row CSV processing; exact handling and latency need technical feasibility review. No measured performance claims.

## Dependencies, risks and gates

| Gate | Required decision and evidence |
|---|---|
| G0 Discovery and design | PM/Data reconcile funnel; Design validates preview usability and accessibility; Engineering confirms scope and estimates. |
| G1 Build/readiness | Engineering and QA verify validation, role/tenant denial, retries, rollback and durable state. Zero unresolved critical defects, duplicate commits or cross-tenant data exposure. |
| G2 Instrumentation and support | Data verifies stable assignment, seven-day maturation and event completeness; support documentation and rollback procedure reviewed. |
| G3 Experiment/rollout | Sufficient mature randomized sample, declared analysis, guardrail review and PM approval; if absent, hold. |

Risk: partial retry creates duplicates (idempotency and database uniqueness); analytics overcounts retries (dedupe canonical event); cross-tenant import exposure (access checks and security review); segment traffic imbalance (stratified randomization and prespecified exploratory reporting); friction caused by downstream queue rather than import (measure activation, not import alone); rollout support surge (contact guardrail and staged exposure).

## Delivery sign-off

Product owns outcome decisions and acceptance; Engineering owns implementation/rollback; Design owns usability/accessibility; Data owns event quality and analysis; QA verifies contract and release evidence; Security approves privacy/access boundaries; Support owns recovery guidance.

No named stakeholder approvals or delivery evidence are claimed. See roadmap, decision register and experiment plan.
