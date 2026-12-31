# Manual QA Work Sample — OrderFlow

Independent fictional order management QA case study. Shows risk-based test design, exploratory charters, role and tenant checks, boundary cases, actual defect investigation with before/after evidence, requirement traceability, and release-gate reasoning. Not a former employer's code, customer data, human manual test execution, or production vulnerability.

**Start here:** [Evidence index](index.html) · [Test plan](docs/TEST-PLAN.md) · [Detailed defect reports](docs/DEFECT-REPORTS.md) · [42 test cases CSV](test-cases.csv) · [Traceability](traceability.csv) · [Test summary](summary.md).

Baseline commit `95d1256d3ef45ee3d9cd69887957814257dc9a73`. Final actual assistant-assisted run: **42 designed, 30 attempted, 28 PASS, 2 FAIL, 0 BLOCKED, 12 NOT_RUN**. The two genuine findings involve delayed responses overwriting the latest tenant/session and filter UI context. Initial observation run and locator blocker were retained separately. Controlled delayed responses were real successful local backend responses held at the browser layer, not fabricated results.

## Reproduce independently

The observation runner uses a fresh local database, a random available loopback port, dedicated Chromium browser contexts and the public synthetic OrderFlow source. It stops its own server and browser. It does not modify the tested repository. For baseline reproduction use a separate checkout at the source commit above; later source changes may resolve these defects. Never point this runner at a real service.

```bash
# In separate sibling folders, with the public baseline OrderFlow checkout available:
cd manual-qa-work-sample
python3 -m venv .venv
source .venv/bin/activate
pip install playwright==1.66.1
# Chromium may be your installed desktop browser; supply its path.
python observe.py --source ../orderflow-quality-platform --output /tmp/manual-qa-new-run --chrome "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
# For Linux hosted users, supply /usr/bin/google-chrome or corresponding installed path.
python3 build_report.py  # regenerates navigation from retained baseline evidence/observations.json
```

Use a new output path for every retest so original failure evidence stays intact. The observation script is assistant-assisted reproducibility tooling, not 30 human manual tests. Read the actual [raw JSON](evidence/observations.json) and [initial raw JSON](evidence/initial-attempt/observations.json). The manual CSV includes preconditions, steps, expected, observed verdict, actual data and evidence. Designed cases without evidence remain NOT_RUN. Read [limitations and release policy](docs/TEST-PLAN.md) for honest scope.

## Subsequent independent fix verification

Source revision `8b6097be0d6e610398f6bae7385c098f73fb1aa1` in the public fictional OrderFlow repository independently reproduces both original failures before patching and records their repair. [Actual before/after regression evidence](https://github.com/saSaimon/orderflow-quality-platform/tree/main/suites/playwright-typescript/evidence/race-regression) shows 11/11 focused race checks passed after the fix, plus 242/242 TypeScript and 231/231 Python full local Chromium regressions. This original manual work sample remains a historical 28 PASS / 2 FAIL / 12 NOT_RUN baseline, not retroactively reclassified. No real employer issue or production security assessment is claimed.
