# Sadiqul Alam Saimon — portfolio

Public site: https://sasaimon.github.io/

- Home: professional projects, 32 independently linkable case studies, experience and skills.
- Research: four distinct published papers with DOI/publisher links, Scholar and ResearchGate profiles, academic background and teaching.
- Certifications: twelve supplied certificates and awards; public images are full-page redacted previews, not original documents.

Build the static pages from the reviewed project and academic data:

```sh
python3.15 scripts/build_portfolio.py
```

Design direction: warm ivory, espresso, and amber inspired by [the supplied Behance reference](https://www.behance.net/gallery/250727421/Personal-Portfolio-Website-UIUX-Design-Figma). Original implementation; no reference imagery or template code reproduced. Professional evidence and independent synthetic demos remain distinct.

Technical portfolio: https://sasaimon.github.io/engineering/ — independently executed AI labs, professional AI QA methods, and selected older public automation repositories. The AI Reliability Lab includes a separately generated interactive test report snapshot; the original source and machine-readable execution records remain in its public repository. Certificate gallery previews display full pages at up to 1400 px, with sensitive IDs/signatures redacted.

Full-stack automation portfolio: https://sasaimon.github.io/automation/ — nine live-executed independent framework projects against the public OrderFlow synthetic web/API/native target, with real Playwright HTML reports and verified hosted Grid/browser CI. Local native device results and hosted reruns are identified separately.

Role-specific portfolios: [Hiring overview](https://sasaimon.github.io/roles/) provides seven concise role summaries, each with three labelled public proof links and a single-page print option. [Project Management & Scrum](https://sasaimon.github.io/project-management/), [Product Management & Ownership](https://sasaimon.github.io/product-management/), and [Technical Support Engineering](https://sasaimon.github.io/technical-support/). Source-grounded career summaries are separate from illustrative downloadable work samples.

SEO: canonical pages, unique metadata, Person/ProfilePage structured data, Open Graph previews, robots.txt, sitemap.xml and direct professional-profile links. Ranking, indexing and hiring are not guaranteed. Validate the generated site with `python3 scripts/audit_seo.py`. The local [browser smoke audit](docs/browser-audit.json) verifies 327 actual Chromium checks at 320, 390 and 1440px, including scroll navigation, role-jump keyboard navigation, print-state isolation and certificate previews (`python scripts/check_browser.py` with Playwright and Chrome installed).

Expanded automation: the nine framework suites contain 216–278 logical cases each; direct interactive reports distinguish actual local execution, hosted CI, successful corrected full native campaigns and preserved historical failures. Shared scenarios are not additive as globally unique business risks.

Independent case studies and evidence dashboards: [Document Intelligence QA](https://sasaimon.github.io/projects/document-intelligence-qa.html), [Locator Recovery QA](https://sasaimon.github.io/projects/locator-recovery-qa.html), and [SupportOps Quality Lab](https://sasaimon.github.io/projects/support-ops-quality-lab.html). The document release gate remains blocked despite a measured extraction improvement; support and locator recovery are deterministic, not model-inference claims.

[Execution evidence directory](https://sasaimon.github.io/evidence/) gives a compact view of actual tests, full current native coverage and release gates for 23 independent evidence scopes.

[Frozen model holdout](https://sasaimon.github.io/engineering/lab-evidence/model-holdout/) compares two genuine local models without tuning; both remain below quality expectations. [Meeting Notes Quality Lab](https://sasaimon.github.io/projects/meeting-notes-quality-lab.html) adds 293 deterministic content/lifecycle checks and a separate 3-case actual local model experiment.

[First full native aggregate](https://sasaimon.github.io/automation/reports/native-full-initial/) retains all 438 hosted case IDs: Appium 219/219 passed; Walker 110 passed, 54 source fail and 55 not run, with emulator infrastructure diagnosis and targeted retest pending.

Role work samples now include [Stock Signal delivery planning](https://sasaimon.github.io/roles/work-samples/delivery-planning/output/) (capacity, dependency and change-impact simulation) and [FleetDesk product discovery](https://sasaimon.github.io/roles/work-samples/product-discovery/) (synthetic funnel, RICE prioritization, PRD and unexecuted experiment plan). Both passed hosted reproducibility checks. [Defensive Security QA](https://sasaimon.github.io/projects/secure-saas-quality-gate.html) is an independent synthetic learning lab, not a professional security credential.

[QA leadership profile](https://sasaimon.github.io/qa-leadership/) presents personally confirmed team scope (up to 10) and quality-gate work sample; it does not present independent synthetic demo results as employer achievements.

[Measured mobile Lighthouse lab audit](docs/lighthouse-audit.json): seven latest live routes scored 100 in performance, accessibility, best practices and technical SEO after a real contrast correction (homepage accessibility 96→100). This does not establish real-user Core Web Vitals, search ranking or accessibility certification. [Public GitHub proof link audit](docs/github-link-audit.json): verified public GitHub links at the audited snapshot.

[Case-count reconciliation audit](docs/execution-count-audit.json) validates each directory logical-case count against copied execution evidence, without treating repeated browser/mutation runs as new unique cases. [Search Console handoff](docs/SEARCH-CONSOLE.md) documents the remaining owner-verification step; no index or ranking claim.

[Walker targeted retest reconciliation](https://sasaimon.github.io/automation/reports/walker-retest/): 109/109 selected AOSP retests passed, exact disjoint IDs matching the initial 54 FAIL and 55 NOT_RUN. With the original 110 passes, all 219 unique IDs have a recorded pass across two environments/runs; not a single complete clean matrix. Source verdicts remain preserved.

[Microservice Quality Lab](https://sasaimon.github.io/projects/microservice-quality-lab.html): 225/225 standalone integration cases on both Python versions and actual hosted Docker Compose smoke 6/6. Separate disposable Kubernetes smoke also passed 6/6; this is an independent learning project, not past Kubernetes employment.

[Manual QA and exploratory profile](https://sasaimon.github.io/manual-qa/) includes 42 designed cases, 30 actual assistant-assisted observations (28 pass, two genuine synthetic UI race failures, 12 not run), original raw evidence, and test plan/defect reports. These are not employer records or human-authored execution claims. The independent microservice lab now also has a successful separate disposable kind smoke (6/6 with 10 actual HTTP steps); no prior work or full Kubernetes matrix claim.

[Actual before/after race regression](https://sasaimon.github.io/automation/reports/race-regression/): the two independent stale-response UI defects were reproduced before repair; 11/11 focused tests then passed, with 242/242 TypeScript and 231/231 full local Chromium regressions. Corrected hosted browser regression passed 968/968 TypeScript and 924/924 Python executions, with Selenium 502/502; separate current full native AOSP campaigns verified 219/219 Appium, 219/219 Walker and 198/198 Maestro cases (plus 18 separate web/API cases).

[Recruiter print audit](docs/recruiter-print-audit.json) verified seven actual one-page PDF outputs and 21 proof links accessible without JavaScript. Run `python scripts/check_recruiter_print.py` with Playwright and Chrome. Generated PDFs are private review artifacts; the live print action generates the selected summary without downloading private CVs.

[Professional case sample provenance audit](docs/professional-samples-audit.json) reconciles 252 publicly reconstructed design examples across 17 case studies to their immutable source commit and exact CSV digests. All are explicitly NOT RUN, separate from 22 related independent proof placements. Turing has no invented client-specific examples. Reproduce using `python scripts/import_case_samples.py ../qa-career-evidence` followed by `python scripts/audit_professional_samples.py ../qa-career-evidence`; the checkout must be the specified public source commit. These examples are not counted in the 23 automated evidence scopes.

[Exact case explorer](https://sasaimon.github.io/case-explorer/) exposes individually searchable case IDs, source-linked expected results, recorded observations and original verdicts across 26 scopes; 78 live local-browser deep-link checks passed. The 23 primary independent scopes contain 211–293 logical cases per scope, not globally unique additive counts. Scriptless (Attensys) and Acceler8 have dedicated professional case studies with separately labelled reconstructed NOT RUN designs. Independent FlowStudio (211 core tests and 5 browser tests) and Training Marketplace (229 API tests and 20 browser tests) have actual local and hosted CI evidence; these are synthetic demonstrations, not historical employer results.
