"""Generate the static portfolio from the reviewed project index."""
from pathlib import Path
import html,json
ROOT=Path(__file__).resolve().parents[1]
projects=json.loads((ROOT/"assets/project-index.json").read_text())
def e(x):return html.escape(str(x),quote=True)
def project(p):
    tags=" / ".join(e(x) for x in p["tags"])
    links=[]
    if p.get("link"):links.append((p["label"],p["link"]))
    links+=p.get("more",[])
    external="".join(f'<a href="{e(link)}" target="_blank" rel="noopener noreferrer">{e(label)}</a>' for label,link in links)
    duties="".join(f'<li>{e(x)}</li>' for x in p["work"])
    evidence_root="https://github.com/saSaimon/qa-career-evidence/tree/main/case-studies/"+p["id"]
    ev=f'<a href="{e(evidence_root)}" target="_blank" rel="noopener noreferrer">Evidence brief</a>'
    if p["id"] not in ("turing","agentic-lab"):
        tc=f"https://github.com/saSaimon/qa-career-evidence/blob/main/case-studies/{p['id']}/test-cases.csv"
        ev+=f'<a href="{e(tc)}" target="_blank" rel="noopener noreferrer">Sample test cases</a>'
    if p["id"] in ("otoride","skootel","orchestrator"):
        ev+='<a href="https://github.com/saSaimon/qa-career-evidence/tree/main/mobility-orchestrator" target="_blank" rel="noopener noreferrer">Independent mobility automation</a>'
    if p["id"]=="agentic-lab":
        ev+='<a href="https://github.com/saSaimon/agentic-qa-lab/tree/main/evidence" target="_blank" rel="noopener noreferrer">Executed test reports</a>'
    return f'''<article class="project-card" id="{e(p["id"])}" data-tags="{e('|'.join(p["tags"]))}">
      <div class="project-name"><h3>{e(p["name"])}</h3><p class="project-domain">{e(p["domain"])}</p><p class="project-kind">{e(p["kind"])}</p></div>
      <div class="project-content"><p class="project-summary">{e(p["summary"])}</p><p class="project-tags">{tags}</p><div class="evidence-links"><span>QA evidence:</span>{ev}</div>
      <details class="case"><summary>Case study <span aria-hidden="true"></span></summary><div class="case-content">
       <h4>Role</h4><p>{e(p["role"])}</p>
       <h4>What I worked on</h4><ul>{duties}</ul>
       <h4>Context and evidence</h4><p>{e(p["challenge"])}</p><p>{e(p["evidence"])}</p>
      </div></details></div>
      <div class="project-links">{external or '<span class="private-label">Confidential work</span>'}</div></article>'''
groups=[
 ("client-work","Client &amp; product projects",projects[:9]),
 ("engineering-work","Engineering case studies",projects[9:16]),
 ("independent-work","Independent work",projects[16:]),
]
group_html="".join(f'<div class="project-group" id="{gid}"><h3 class="group-title">{title}</h3><div class="projects">{"".join(project(p) for p in rows)}</div></div>' for gid,title,rows in groups)
doc="""<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="Sadiqul Alam Saimon, QA engineer and technical team lead. Selected professional projects, engineering case studies and open portfolio work.">
<title>Sadiqul Alam Saimon | Portfolio</title><link rel="canonical" href="https://sasaimon.github.io/">
<meta property="og:title" content="Sadiqul Alam Saimon | Portfolio"><meta property="og:description" content="QA engineering, AI quality and technical delivery. Selected professional projects and independent work."><meta property="og:type" content="website"><meta property="og:url" content="https://sasaimon.github.io/">
<link rel="stylesheet" href="style.css"><script src="app.js" defer></script></head>
<body><a class="skip" href="#work">Skip to projects</a>
<header><div class="wrap header"><a class="site-name" href="#top">Sadiqul Alam Saimon</a><nav aria-label="Main navigation"><a href="#work">Projects</a><a href="#experience">Experience</a><a href="#skills">Skills</a><a href="#contact">Contact</a></nav></div></header>
<main id="top" class="wrap">
<section class="intro" aria-label="Introduction">
<div class="intro-main"><p class="role">SQA Lead / Quality Engineer</p><h1>Sadiqul Alam Saimon</h1><p class="intro-text">QA engineer and team lead with 8+ years of experience testing mobile, web, API, AI and connected-device products. I design test strategies, build automation, investigate defects and coordinate quality across engineering and product teams.</p><p class="intro-detail">My work spans shared mobility, healthcare, energy, consumer audio and enterprise software. I have led QA teams of up to 10 people and also have technical support and project delivery experience.</p><div class="intro-links"><a href="#work">View my work</a><a href="https://github.com/saSaimon" target="_blank" rel="noopener noreferrer">GitHub</a><a href="https://www.linkedin.com/in/sadiqulalamsaimon" target="_blank" rel="noopener noreferrer">LinkedIn</a></div></div>
<aside class="intro-aside"><div class="aside-block"><span class="aside-label">Location</span><p>Chattogram, Bangladesh</p></div><div class="aside-block"><span class="aside-label">Current work</span><p>QA Harbor</p><p class="small">Quality engineering &amp; leadership</p></div><div class="aside-block"><span class="aside-label">Contact</span><p><a href="mailto:asadiqulsaimon2@gmail.com">asadiqulsaimon2@gmail.com</a></p><p><a href="tel:+8801858990938">+880 1858 990 938</a></p><p><a href="https://wa.me/8801858990938" target="_blank" rel="noopener noreferrer">WhatsApp</a></p></div></aside></section>
<section id="work" class="section work"><div class="section-head"><div><h2>Selected projects</h2><p>Products I have tested, client work and independent technical projects. Each entry includes a source-grounded evidence brief and, where appropriate, reconstructed sample test cases.</p></div><div class="work-meta"><span id="result-status" class="status" aria-live="polite">17 projects</span><a href="https://github.com/saSaimon/qa-career-evidence" target="_blank" rel="noopener noreferrer">All QA evidence</a></div></div>
<div class="toolbar"><label for="filter">Filter by area</label><select id="filter"><option value="All">All areas</option><option>Mobile &amp; IoT</option><option>API &amp; Web</option><option>AI quality</option><option>Automation</option><option>QA leadership</option><option>Delivery</option></select><label class="sr-only" for="search">Search projects</label><input id="search" type="search" placeholder="Search projects" autocomplete="off"></div>
<div id="project-list">__GROUPS__</div><p id="no-results" hidden>No matching projects. Try another search or area.</p>
<p class="note">Project descriptions are limited to my own contributions and public product information. Confidential source code, customer data and internal reports are not included. Reconstructed test cases are marked NOT RUN and are not historical execution records. Public independent demos have their own executed test reports. Client product references do not imply direct employment with each company.</p></section>
<section id="experience" class="section"><div class="section-head"><div><h2>Experience</h2><p>A mix of hands-on quality work, team leadership and technical delivery.</p></div></div>
<div class="experience-list"><article><div><h3>QA Harbor</h3><span>Current · Rejoined October 2026</span></div><p>QA leadership, hands-on testing, automation, AI quality and technical delivery responsibilities. Led a QA team of up to 10.</p></article><article><div><h3>Ekopii</h3><span>QA and delivery leadership</span></div><p>Coordinated QA and cross-functional work, leading a team of around seven to eight.</p></article><article><div><h3>TulipTech</h3><span>Team lead and client QA</span></div><p>Led a team of four and contributed to international client products including Canvas8 and WTVGlobal.</p></article><article><div><h3>Careerist</h3><span>Technical support</span></div><p>Remote technical support experience in education technology.</p></article><article><div><h3>IIUC</h3><span>Education · 2021</span></div><p>B.Sc. in Electrical and Electronic Engineering, International Islamic University Chittagong.</p></article></div>
<p class="note">See <a href="https://www.linkedin.com/in/sadiqulalamsaimon" target="_blank" rel="noopener noreferrer">LinkedIn</a> for more professional background.</p></section>
<section id="skills" class="section"><div class="section-head"><div><h2>Skills &amp; responsibilities</h2><p>Areas I work across, with different emphases depending on the role.</p></div></div>
<dl class="skills"><div><dt>Manual &amp; functional QA</dt><dd>Exploratory testing, functional and regression testing, UAT, risk-based test design, defect investigation and release evidence.</dd></div><div><dt>Automation &amp; API testing</dt><dd>Playwright, TypeScript, Python, Selenium, Appium, ADB, Postman, API validation, integration tests and k6 performance testing.</dd></div><div><dt>AI quality</dt><dd>OCR and LLM output evaluation, agentic QA orchestration, tool-result validation, knowledge bases and model quality reporting.</dd></div><div><dt>Mobile &amp; hardware</dt><dd>Android, iOS, physical devices, Bluetooth and Wi-Fi, firmware, data integrity and cross-device workflows.</dd></div><div><dt>Team leadership</dt><dd>QA strategy, estimates, mentoring, task coordination, defect prioritization, stakeholder reporting and release decisions.</dd></div><div><dt>Technical support &amp; delivery</dt><dd>Issue reproduction, diagnostics, escalation, knowledge sharing, requirements, acceptance criteria, sprint coordination and competitor analysis.</dd></div></dl></section>
<section id="demo" class="section"><div class="section-head"><div><h2>Public technical work</h2><p>Runnable, independently developed projects that demonstrate my testing approach.</p></div></div><div class="demo"><a class="demo-image" href="https://github.com/saSaimon/agentic-qa-lab" target="_blank" rel="noopener noreferrer"><img src="assets/qa-dashboard.png" alt="Actual local Agentic QA Lab dashboard showing 24 LLM cases, 10 passed, 14 failed and release blocked." loading="lazy"></a><div><h3>Agentic QA Lab</h3><p>Runnable Python project with a local HTTP and SQLite service, LLM evaluation, policy guard and interactive evidence dashboard. The test records and fixtures are synthetic, not client results.</p><p class="demo-stats"><strong>27/27</strong> framework tests passed on Python 3.14 and 3.15; <strong>24/24</strong> clean local API scenarios passed; <strong>14/24</strong> raw LLM failures exposed and triaged.</p><p class="demo-links"><a href="https://github.com/saSaimon/agentic-qa-lab" target="_blank" rel="noopener noreferrer">Source code</a><a href="https://github.com/saSaimon/agentic-qa-lab/actions/runs/52969431788" target="_blank" rel="noopener noreferrer">CI results</a><a href="https://github.com/saSaimon/agentic-qa-lab/blob/main/docs/QA_LEAD_RELEASE_REVIEW.md" target="_blank" rel="noopener noreferrer">Release review</a></p></div></div></section>
<section id="mobility-demo" class="mobility-demo"><h3>Mobility QA Orchestrator</h3><p>Independent, fictional mobility service with ticket-based planning, an actual local HTTP and SQLite backend, authorization, ride-state and simulated billing assertions. It demonstrates the general QA orchestration workflow without reproducing employer code or data.</p><p class="demo-stats"><strong>16/16</strong> clean synthetic cases passed; <strong>7</strong> failures detected in a deliberately defective build; local Ollama plan accepted and all 16 cases passed.</p><p class="demo-links"><a href="https://github.com/saSaimon/qa-career-evidence/tree/main/mobility-orchestrator" target="_blank" rel="noopener noreferrer">Runnable source</a><a href="https://github.com/saSaimon/qa-career-evidence/tree/main/mobility-orchestrator/evidence" target="_blank" rel="noopener noreferrer">Actual synthetic reports</a><a href="https://github.com/saSaimon/qa-career-evidence/tree/main/case-studies/otoride" target="_blank" rel="noopener noreferrer">Related OTORide evidence brief</a></p></section>
<section id="contact" class="section contact"><div class="section-head"><div><h2>Contact</h2><p>Available for remote opportunities in quality engineering, technical support and technical delivery.</p></div></div>
<dl class="contact-list"><div><dt>Email</dt><dd><a href="mailto:asadiqulsaimon2@gmail.com">asadiqulsaimon2@gmail.com</a></dd></div><div><dt>Mobile / WhatsApp</dt><dd><a href="tel:+8801858990938">+880 1858 990 938</a> <span class="separator">·</span> <a href="https://wa.me/8801858990938" target="_blank" rel="noopener noreferrer">Message on WhatsApp</a></dd></div><div><dt>LinkedIn</dt><dd><a href="https://www.linkedin.com/in/sadiqulalamsaimon" target="_blank" rel="noopener noreferrer">linkedin.com/in/sadiqulalamsaimon</a></dd></div><div><dt>GitHub</dt><dd><a href="https://github.com/saSaimon" target="_blank" rel="noopener noreferrer">github.com/saSaimon</a></dd></div></dl>
<button id="print" type="button" class="text-button">Print portfolio</button></section>
</main><footer><div class="wrap footer"><span>© 2026 Sadiqul Alam Saimon</span><a href="#top">Back to top</a></div></footer></body></html>"""
(ROOT/"index.html").write_text(doc.replace("__GROUPS__",group_html),encoding="utf-8")
