# FleetDesk — Product discovery lab

A standalone, independent **synthetic Product Manager / Product Owner work sample**, not a QA framework or actual customer case study. It demonstrates framing an onboarding problem, quantitative and qualitative triangulation, RICE tradeoffs, PRD, stories, delivery ownership and experiment design. No employer code, private data, actual survey/interviews, commercial outcome or launch claim.

## Review

Open [index.html](index.html) for the complete responsive offline report. See [discovery brief](docs/discovery-brief.md), [PRD](docs/PRD.md), and [experiment plan](docs/experiment-plan.md). Artifacts:
- `data/workspaces.csv`, `events.csv`, `feedback.csv`: deterministic synthetic cohort and feedback. Seed 20270101; generator `generate_data.py`.
- `data/opportunities.csv`: transparent hypothetical RICE inputs. Calculated results: `evidence/rice-results.csv`.
- `data/stories.csv`, `roadmap.csv`, `decisions.csv`: requirements traceability, cross-functional plan and decisions.
- `evidence/analysis.json` and `validation.txt`: exact calculated results, dataset SHA-256, checks and gate.

## Reproduce

Python 3.14+ recommended, standard library only, no installs, API or network.

```bash
python3.15 -B generate_data.py
python3.15 -B analyze.py
open index.html            # macOS
```

The generator replaces only the three synthetic source CSVs. The analysis replaces only its calculated evidence and index.html; exits nonzero on failed validations. All source data and assumptions are reviewable. Validation passes do not demonstrate product success or security, and the experiment is planned, not executed.

Actual checked analysis: 240 unique workspaces, 657 nested canonical funnel events, 96 synthetic feedback rows, 89/240 seven-day activation and 89/206 eligible activation. 84-workspace drop before import success. The preferred opportunity is O1 guided mapping/retry, RICE 67.2. The roadmap, requirements and experiment are proposed, not shipped or approved.
