# Findings from actual local meeting-note evaluation

All inputs were fictional. The deterministic harness is verified 293/293 on both Python versions, but the separate held-out local model gate is blocked.

| Evidence | Observed problem | Impact / next step |
|---|---|---|
| HELD-01 | Response grouped actions inside summary; no actions property. It also invented a due date 2027-02-05 for a restriction statement. | Structured contract and unsupported commitments fail; block publishing and request human review. |
| HELD-02 | Duplicate fact ID F3. Action A1 assigned to Milo although source owner Iris committed to the reset retest; action phrase replaced by a restriction. | False task ownership/routing; require source-linked exact owner and action. |
| HELD-03 | Missing source decision and shifted fact IDs; first action cites risk timestamp 00:57 instead of commitment 01:43. Second action owner is Ola rather than Vera. | Incomplete summary and false attribution/time grounding; validate exact coverage and source citations. |

The injected service variants independently demonstrated cross-owner leakage, deleted-note visibility, duplicate jobs, stale revision and false success risks. All 9 were detected by independent HTTP/SQLite oracles. Mutant failures are diagnostic controls, not defects in a production system.

No release authorized. Follow-up qualification should add independent transcripts with speaker confusion, silence, uncertain assignment, negation, colloquial dates, multiple languages and human agreement on acceptable paraphrases; test actual ASR/audio/hardware only with authorized synthetic recordings and real devices.
