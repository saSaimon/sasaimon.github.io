"""Build static evidence navigation and traceability from actual observation JSON."""
import csv
import json
import html
from pathlib import Path
from collections import Counter
from cases import CASES
HERE=Path(__file__).resolve().parent
data=json.loads((HERE/"evidence/observations.json").read_text());observed={r["id"]:r for r in data["cases"]}
assert len(CASES)==len(observed)==data["designed"] and {c["id"] for c in CASES}==set(observed)
assert Counter(r["verdict"] for r in observed.values())==Counter({"PASS":data["passed"],"FAIL":data["failed"],"NOT_RUN":data["not_run"]}) if data["blocked"]==0 else True
columns=list(CASES[0])+["verdict","observation_method","actual","evidence"]
with (HERE/"test-cases.csv").open("w",encoding="utf-8-sig",newline="") as f:
    w=csv.DictWriter(f,fieldnames=columns);w.writeheader()
    for c in CASES:
        r=observed[c["id"]];w.writerow(c|{"verdict":r["verdict"],"observation_method":r["method"],"actual":json.dumps(r["actual"],ensure_ascii=False),"evidence":"; ".join("evidence/"+x for x in r["evidence"])})
with (HERE/"traceability.csv").open("w",encoding="utf-8-sig",newline="") as f:
    w=csv.writer(f);w.writerow(["requirement","case_id","priority","case_title","verdict","evidence"])
    for c in CASES:w.writerow([c["requirement"],c["id"],c["priority"],c["title"],observed[c["id"]]["verdict"],"; ".join("evidence/"+x for x in observed[c["id"]]["evidence"])])
lines=["# Independent manual QA evidence summary","",f"Baseline commit: `{data['source_commit']}`. Actual observation timestamp: {data['timestamp_utc']}.","",
 f"**{data['designed']} designed / {data['attempted']} attempted / {data['passed']} passed / {data['failed']} failed / {data['blocked']} blocked / {data['not_run']} not run.**",
 "", "Actual outcomes are assistant-assisted browser/API observations, not human manual test executions or prior employer work. Initial run preserved: 27 PASS, 2 FAIL, 1 BLOCKED, 12 NOT_RUN. Final fresh run corrected an observation locator only and reproduced both genuine defects.", "",
 "## Release gate: NO-GO on tested baseline","", "- MQ-BUG-001: critical stale prior-tenant response exposes synthetic alpha rows under beta identity; stop release until fixed and retested.",
 "- MQ-BUG-002: major stale filter response displays processing records while shipped is selected.", "- 12 designed cases remain NOT_RUN. No actual release decision or production finding.","",
 "## Traceability by risk family","", "| Area | Designed | Pass | Fail | Blocked | Not run |","|---|---:|---:|---:|---:|---:|"]
for area in sorted({c["area"] for c in CASES}):
    counts=Counter(observed[c["id"]]["verdict"] for c in CASES if c["area"]==area)
    lines.append(f"| {area} | {sum(counts.values())} | {counts['PASS']} | {counts['FAIL']} | {counts['BLOCKED']} | {counts['NOT_RUN']} |")
lines.extend(["","## Evidence navigation","","- [Manual test plan + charters](docs/TEST-PLAN.md)","- [Detailed confirmed defect reports](docs/DEFECT-REPORTS.md)","- [Case inventory and actual results CSV](test-cases.csv)","- [Requirement traceability CSV](traceability.csv)","- [Final raw observations JSON](evidence/observations.json)","- [Initial raw observations JSON](evidence/initial-attempt/observations.json)"])
(HERE/"summary.md").write_text("\n".join(lines)+"\n")
e=html.escape
body="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Manual QA work sample</title><style>
body{font:16px/1.6 system-ui,sans-serif;background:#f6f5f0;color:#202627;margin:0}main{max-width:1120px;margin:auto;padding:32px 18px}header{border-bottom:3px solid #245a63;margin-bottom:20px}h1{font-size:clamp(26px,4vw,40px);margin:6px 0}h2{margin-top:34px}small{color:#4c5960}.metrics{display:flex;gap:12px;flex-wrap:wrap}.metrics span{background:#fff;border:1px solid #d6dfdd;padding:12px 16px}.finding{background:white;border-left:4px solid #a84232;padding:14px;margin:12px 0}a{color:#1b5863}.scroll{overflow:auto}table{border-collapse:collapse;background:white;width:100%;min-width:680px;font-size:14px}th,td{padding:8px;border-bottom:1px solid #e0e5e4;text-align:left}th{background:#e5eeeb}.pass{color:#195b3e}.fail{color:#9f3024}.not_run{color:#63686a}.blocked{color:#9f5e15}footer{margin-top:34px;color:#526063}
</style><main><header><small>SYNTHETIC WORK SAMPLE · ASSISTANT-ASSISTED OBSERVATIONS</small><h1>Manual &amp; exploratory QA</h1><p>Risk-based test design, controlled race-condition exploration, API reconciliation and defensible release-gate reasoning.</p></header>"""
body+=f'<section class="metrics"><span><b>{data["designed"]}</b> designed cases</span><span><b>{data["attempted"]}</b> attempted</span><span><b>{data["passed"]}</b> pass</span><span><b>{data["failed"]}</b> fail</span><span><b>{data["not_run"]}</b> not run</span></section>'
body+='<h2>Confirmed baseline findings</h2><div class="finding"><strong>P0 · MQ-BUG-001 — stale tenant data after account switch</strong><p>Actual delayed local alpha list response rendered beneath beta identity; independent beta API read of alpha record returned 404.</p><a href="evidence/MQ-034-before-release.png">Before</a> · <a href="evidence/MQ-034-after-release.png">After</a></div><div class="finding"><strong>P1 · MQ-BUG-002 — stale filter response overrides shipped results</strong><p>Processing rows rendered with the shipped filter still selected.</p><a href="evidence/MQ-035-before-release.png">Before</a> · <a href="evidence/MQ-035-after-release.png">After</a></div><p><b>NO-GO recommendation on tested baseline.</b> Synthetic app only; no company/customer data or production assertion.</p>'
body+='<h2>Work artifacts</h2><p><a href="docs/TEST-PLAN.md">Risk plan and charters</a> · <a href="docs/DEFECT-REPORTS.md">Defect reports</a> · <a href="test-cases.csv">Detailed cases CSV</a> · <a href="traceability.csv">Traceability CSV</a> · <a href="summary.md">Test summary</a> · <a href="evidence/observations.json">Raw observations</a></p>'
body+='<h2>All 42 designed cases</h2><div class="scroll"><table><thead><tr><th>ID</th><th>Risk</th><th>Area</th><th>Case</th><th>Observed verdict</th><th>Evidence</th></tr></thead><tbody>'
for c in CASES:
    r=observed[c["id"]];links=" · ".join(f'<a href="evidence/{e(x)}">evidence {i+1}</a>' for i,x in enumerate(r["evidence"])) or "Raw JSON"
    body+="<tr>"+"".join(f"<td>{e(c[k])}</td>" for k in ("id","priority","area","title"))+f'<td class="{r["verdict"].lower()}">{r["verdict"]}</td><td>{links}</td></tr>'
body+='</tbody></table></div><footer>Exploratory observations performed by the assistant against an isolated public synthetic app. No human manual execution, employer evidence, production vulnerability or release sign-off is claimed.</footer></main></html>'
(HERE/"index.html").write_text(body)
print("Built 42-case traceability, detailed CSV, Markdown summary and static index.")
