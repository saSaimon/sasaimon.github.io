"""Generate compact project cards and individually linkable case studies."""
from pathlib import Path
import html, json
ROOT=Path(__file__).resolve().parents[1]
projects=json.loads((ROOT/"assets/project-index.json").read_text())
engineering=json.loads((ROOT/"assets/engineering.json").read_text())
def e(x): return html.escape(str(x),quote=True)
def link(label,url,cls=""):
    return f'<a class="{e(cls)}" href="{e(url)}" target="_blank" rel="noopener noreferrer">{e(label)}<span aria-hidden="true"> ↗</span></a>'
GH="https://github.com/saSaimon"
EVID=GH+"/qa-career-evidence"
SHORT={
"scriptless":("No-code QA","AI-powered web automation workflow quality and test authoring."),
"acceler8":("EdTech","Playwright/TypeScript UI, integration and regression framework."),
"otoride":("Mobility","Rider & operator apps, fleet dashboard, IoT and backend."),
"skootel":("Mobility","White-label scooter platform QA."),
"raycon-notes":("AI & mobile","AI notes, recording, transcription and connected hardware."),
"raycon-tunes":("Consumer audio","Mobile companion apps, Bluetooth and firmware."),
"powerley":("Energy & IoT","AI energy app and physical PowerBridge testing."),
"qvin":("Healthcare","Android, iOS, iPad and clinical dashboard testing."),
"canvas8":("Research","Web QA for a consumer-insights platform."),
"wtvglobal":("Virtual events","End-to-end QA for web meetings and events."),
"turing":("Technology","Project engagements involving Alibaba and Meta via Turing."),
"orchestrator":("Agentic AI","Ticket-to-test automation, verification and reporting."),
"ocr":("AI evaluation","Character-level OCR model comparison and quality measurement."),
"ai-reports":("Generative AI","Quality planning for grounded PDF and slide outputs."),
"vlm":("Multimodal AI","Risk-based test planning for AI chat, skills and workflows."),
"enterprise":("Enterprise SaaS","Web, API and automation for multi-tenant workflows."),
"performance":("Performance","Load, stress, soak and volume testing."),
"case-management":("Business systems","Configuration, forms, calculations and document QA."),
"agentic-lab":("Public demo","Runnable Python API, LLM evaluation and QA dashboard.")
}
by_id={p["id"]:p for p in projects}
groups=[("client-work","Client & product work",[by_id[k] for k in ("scriptless","acceler8","otoride","raycon-notes","qvin","powerley","raycon-tunes","canvas8","wtvglobal","skootel","turing")]),("engineering-work","Technical case studies",[by_id[k] for k in ("orchestrator","ocr","ai-reports","vlm","enterprise","performance","case-management")]),("independent-work","Independent projects",[by_id["agentic-lab"]])]
def proof(p):
    items=[("Professional scope brief (GitHub)",EVID+"/tree/main/case-studies/"+p["id"])]
    if p["id"] not in ("turing","agentic-lab"): items.append(("Download reconstructed CSV (not run)",EVID+"/blob/main/case-studies/"+p["id"]+"/test-cases.csv"))
    if p["id"] in ("otoride","skootel","orchestrator"): items.append(("Independent mobility demo",EVID+"/tree/main/mobility-orchestrator"))
    if p["id"]=="agentic-lab":items.append(("Executed test reports",GH+"/agentic-qa-lab/tree/main/evidence"))
    return items
def card(p):
    domain,summary=SHORT[p["id"]]
    tags="".join(f"<span>{e(t)}</span>" for t in p["tags"][:2])
    search=" ".join([p["name"],p["domain"],p["summary"],p["role"],*p["work"],*p["tags"]])
    return f"""<article class="project-card" id="{e(p['id'])}" data-tags="{e('|'.join(p['tags']))}" data-search="{e(search)}">
    <div class="card-top"><span class="category">{e(domain)}</span></div>
    <h3><a href="projects/{e(p['id'])}.html">{e(p['name'])}</a></h3>
    <p class="card-summary">{e(summary)}</p><div class="tags">{tags}</div>
    <div class="card-actions"><a class="case-link" href="projects/{e(p['id'])}.html">View case study <span aria-hidden="true">→</span></a>{f'<a class="proof-link" href="projects/{e(p["id"])}.html#test-design">Test designs →</a>' if p["id"] not in ("agentic-lab","turing") else link("Source brief",proof(p)[0][1],"proof-link")}</div>
    </article>"""
SITE="https://sasaimon.github.io/"
PERSON={
    "@type":"Person","@id":SITE+"#person","name":"Sadiqul Alam Saimon","alternateName":["Saimon","saSaimon","Md. Sadiqul Alam Saimon"],
    "url":SITE,"jobTitle":"AI QA Engineer and SQA Lead",
    "description":"Quality engineering, test automation, technical delivery and AI evaluation; 8+ years of software QA experience.",
    "address":{"@type":"PostalAddress","addressLocality":"Chattogram","addressCountry":"BD"},
    "alumniOf":{"@type":"CollegeOrUniversity","name":"International Islamic University Chittagong"},
    "worksFor":{"@type":"Organization","name":"QA Harbor"},
    "knowsAbout":["AI quality assurance","LLM evaluation","RAG evaluation","Software testing","Manual QA","Playwright","Selenium","Appium","REST API testing","k6 performance testing","Project management","Product management","Technical support"],
    "sameAs":["https://github.com/saSaimon","https://www.linkedin.com/in/sadiqulalamsaimon","https://scholar.google.com/citations?user=MR_MpscAAAAJ&hl=en","https://www.researchgate.net/profile/Sadiqul-Saimon"]
}
def head(title,description,base="",canonical=""):
    if canonical.startswith("projects/") and " | " in title and "QA " not in title.split(" | ")[0]:title=title.replace(" | "," QA Case Study | ",1)
    url=SITE+canonical
    site={"@type":"WebSite","@id":SITE+"#website","url":SITE,"name":"Sadiqul Alam Saimon | QA Portfolio","publisher":{"@id":SITE+"#person"}}
    page={"@type":"ProfilePage" if not canonical else "WebPage","@id":url+"#page","url":url,"name":title,"description":description,"isPartOf":{"@id":SITE+"#website"}}
    if not canonical:page["mainEntity"]={"@id":SITE+"#person"}
    else:page["about"]={"@id":SITE+"#person"}
    ld=json.dumps({"@context":"https://schema.org","@graph":[PERSON,site,page]},ensure_ascii=False,separators=(",",":")).replace("<","\u003c")
    social=SITE+"assets/social-preview.png"
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="{e(description)}"><meta name="robots" content="index,follow,max-image-preview:large"><meta name="author" content="Sadiqul Alam Saimon"><title>{e(title)}</title><link rel="canonical" href="{e(url)}"><link rel="icon" href="{base}assets/favicon.svg" type="image/svg+xml"><meta property="og:site_name" content="Sadiqul Alam Saimon | Portfolio"><meta property="og:type" content="{'profile' if not canonical else 'website'}"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(description)}"><meta property="og:url" content="{e(url)}"><meta property="og:image" content="{social}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="Sadiqul Alam Saimon – AI QA Engineer and SQA Lead portfolio"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{e(title)}"><meta name="twitter:description" content="{e(description)}"><meta name="twitter:image" content="{social}"><script type="application/ld+json">{ld}</script><link rel="stylesheet" href="{base}style.css?v=15"><script src="{base}app.js?v=12" defer></script></head>"""
def header(base="",active=""):
    nav=[("Projects",base+"#work","projects"),("Experience",base+"#experience",""),("Skills",base+"#skills",""),("Automation",base+"automation/","automation"),("AI & Code",base+"engineering/","engineering"),("Research",base+"research/","research"),("Certificates",base+"certifications/","certifications"),("Contact",base+"#contact","")]
    nav_html="".join(f'<a href="{e(url)}"'+(' aria-current="page"' if active and active==key else '')+(' class="contact-nav"' if title=="Contact" else '')+f'>{e(title)}</a>' for title,url,key in nav)
    return f"""<a class="skip" href="#main">Skip to content</a><header><div class="wrap header-shell"><div class="header"><a class="site-name" href="{base}#top"><span class="monogram" aria-hidden="true">S</span>Saimon<span class="name-dot">.</span></a><nav aria-label="Main navigation">{nav_html}</nav></div></div></header>"""
def footer(base=""):
    return f'<footer><div class="wrap footer"><span>© 2027 Sadiqul Alam Saimon</span><a href="{base}roles/">Role portfolios</a><a href="{base}evidence/">Test evidence</a><a href="{base}#top">Back to top ↑</a></div></footer>'
mobility_card=f"""<article class="project-card" id="mobility-demo" data-tags="Automation|AI quality|API &amp; Web" data-search="Mobility QA Orchestrator ticket planning HTTP SQLite automation AI quality">
<div class="card-top"><span class="category">Public demo</span></div><h3><a href="projects/mobility-demo.html">Mobility QA Orchestrator</a></h3><p class="card-summary">262 clean API cases passed, 5 fault families detected in the expanded matrix.</p><div class="tags"><span>Automation</span><span>AI quality</span></div><div class="card-actions"><a class="case-link" href="projects/mobility-demo.html">View case study →</a>{link("Evidence",EVID+"/tree/main/mobility-orchestrator/evidence","proof-link")}</div></article>"""
new_ai=engineering["labs"][0]
reliability_card=f"""<article class="project-card" id="ai-reliability-lab" data-tags="AI quality|Automation|API &amp; Web" data-search="AI reliability RAG source precedence citations audit tool authorization Ollama evaluation"><div class="card-top"><span class="category">Public demo · RAG evaluation</span></div><h3><a href="projects/ai-reliability-lab.html">AI Reliability Lab</a></h3><p class="card-summary">240 expanded contracts passed; source grounding, isolation and tool verification.</p><div class="tags"><span>AI quality</span><span>Automation</span></div><div class="card-actions"><a class="case-link" href="projects/ai-reliability-lab.html">View case study →</a>{link("Repository",new_ai["repo"],"proof-link")}</div></article>"""
extra_labs=[l for l in engineering["labs"] if "implemented" in l]
extra_tags={"flowstudio-no-code-quality-lab":["AI quality","Automation"],"training-marketplace-quality-lab":["Automation","API & Web"],"volume-pagination-qa-lab":["Automation","API & Web"],"rag-retrieval-quality-lab":["AI quality","Automation"],"answer-quality-evaluation":["AI quality","Automation"],"document-intelligence-qa":["AI quality","Automation"],"locator-recovery-qa":["Automation","API & Web"],"support-ops-quality-lab":["Delivery","QA leadership"],"meeting-notes-quality-lab":["AI quality","Automation"],"secure-saas-quality-gate":["Automation","API & Web"],"microservice-quality-lab":["Automation","API & Web"]}
extra_summaries={"flowstudio-no-code-quality-lab":"211 actual no-code workflow cases; 5 separate Chrome authoring checks.","training-marketplace-quality-lab":"229 actual training booking API cases; 20 separate Playwright TypeScript UI cases.","volume-pagination-qa-lab":"100,003 rows, 243 passing volume contracts, exact counts and fault detection.","rag-retrieval-quality-lab":"216 retrieval contracts; actual offline BGE detects relevance and abstention failures.","answer-quality-evaluation":"216 actual judge decisions; 144 frozen holdout answers reveal 16 false passes.","document-intelligence-qa":"216 real OCR cases; candidate improves to 202 passes. Remaining defects block release.","locator-recovery-qa":"260 browser cases passed; safe selector recovery and independent state verification.","support-ops-quality-lab":"223 support and delivery checks, 7 actual HTTP incident tests.","meeting-notes-quality-lab":"293 deterministic cases passed; local model exposed three content failures.","secure-saas-quality-gate":"246 local defensive security checks; eight controlled fault families detected.","microservice-quality-lab":"225 integration cases across three real local services; fault and recovery checks."}
extra_cards="".join(f'''<article class="project-card" id="{e(l['id'])}" data-tags="{e('|'.join(extra_tags[l['id']]))}" data-search="{e(l['title']+' '+l['summary']+' '+' '.join(extra_tags[l['id']]))}"><div class="card-top"><span class="category">Independent demo</span></div><h3><a href="projects/{e(l['id'])}.html">{e(l['title'])}</a></h3><p class="card-summary">{e(extra_summaries[l['id']])}</p><div class="tags">{"".join(f'<span>{e(t)}</span>' for t in extra_tags[l['id']])}</div><div class="card-actions"><a class="case-link" href="projects/{e(l['id'])}.html">View case study →</a><a class="proof-link" href="engineering/lab-evidence/{e(l['id'])}/">Executed report ↗</a></div></article>''' for l in extra_labs)
case_count=len(projects)+2+len(extra_labs)
group_html="".join(f'<section class="project-group" id="{gid}"><div class="group-head"><h3>{e(title)}</h3><span>{len(rows)+(2+len(extra_labs))*(gid=="independent-work")} projects</span></div><div class="projects">{"".join(card(p) for p in rows)}{reliability_card+mobility_card+extra_cards if gid=="independent-work" else ""}</div></section>' for gid,title,rows in groups)
doc=head("Sadiqul Alam Saimon | AI QA Engineer & SQA Lead","AI QA Engineer and SQA Lead in Bangladesh with 8+ years of software testing, Playwright, Selenium, Appium, API, performance and LLM evaluation. Portfolio, test reports and technical delivery.")+"<body>"+header()+"""
<main id="main" class="wrap"><div id="top"></div>
<section class="hero"><div class="hero-copy"><p class="eyebrow"><span class="dot"></span> Chattogram, Bangladesh · Open to remote roles</p><h1>Sadiqul <span class="name-accent">Alam Saimon</span></h1><p class="role">AI QA Engineer · SQA Lead · Researcher</p><p class="intro-text">8+ years in manual and automated QA across mobile, web, API, AI and connected devices. Project delivery, product ownership and technical support experience.</p><div class="hero-actions"><a href="#work" class="button">Explore projects <span aria-hidden="true">→</span></a><a href="roles/" class="button secondary">Hiring? Start here →</a></div><div class="socials"><a href="https://github.com/saSaimon">GitHub ↗</a><a href="https://www.linkedin.com/in/sadiqulalamsaimon">LinkedIn ↗</a><a href="https://wa.me/8801858990938">WhatsApp ↗</a></div></div>
<div class="hero-facts"><div class="fact-main"><span class="fact-label">My professional journey</span><strong>8<span>+</span></strong><span>Years of software quality experience</span></div><div class="fact-grid"><div><strong>10</strong><span>Team members led</span></div><div><strong>__CASECOUNT__</strong><span>Project case studies</span></div></div><a class="fact-link" href="#experience">Explore my experience <span>↗</span></a></div></section><div class="portfolio-paths"><a class="path-card" href="#work"><span class="path-icon">01</span><span><strong>Professional work</strong><small>Client projects, case studies &amp; evidence</small></span><b>→</b></a><a class="path-card path-ai" href="automation/"><span class="path-icon">02</span><span><strong>Automation portfolio</strong><small>Playwright, Selenium, native mobile, API &amp; k6</small></span><b>→</b></a><a class="path-card" href="engineering/"><span class="path-icon">03</span><span><strong>AI &amp; engineering</strong><small>RAG, autonomous agents and executed test evidence</small></span><b>→</b></a><a class="path-card" href="roles/"><span class="path-icon">04</span><span><strong>Hiring overview</strong><small>Choose a role and review its strongest evidence</small></span><b>→</b></a></div>
<section id="automation-featured" class="section ai-featured"><div class="section-head"><div><p class="eyebrow">Featured automation frameworks</p><h2>Full-stack <span>quality engineering</span></h2><p>Independent executable framework projects against a shared application.</p></div><div><a href="case-explorer/" class="quiet-link">Browse individual test cases →</a><br><a href="automation/" class="quiet-link">All automation projects →</a></div></div><div class="ai-feature-grid"><a href="automation/#playwright-python" class="ai-mini"><span>Web automation</span><strong>Playwright Python</strong><small>231 logical cases · 924 actual hosted browser executions passed.</small><b>View project &amp; proof →</b></a><a href="automation/#playwright-typescript" class="ai-mini"><span>Web automation</span><strong>Playwright TypeScript</strong><small>242 logical cases · 968 hosted executions passed, including race regressions.</small><b>View project &amp; proof →</b></a><a href="automation/#playwright-maestro" class="ai-mini"><span>Cross-surface testing</span><strong>Playwright + Maestro</strong><small>198/198 native cross-surface cases + 18 web/API cases verified separately.</small><b>View project &amp; proof →</b></a></div></section>
<section id="advanced-ai" class="section ai-featured"><div class="section-head"><div><p class="eyebrow">Featured technical work</p><h2>Applied AI &amp; <span>quality engineering</span></h2></div><a href="engineering/" class="quiet-link">Explore all technical work →</a></div><div class="ai-feature-grid"><a href="engineering/#ai-reliability-lab" class="ai-mini"><span>RAG &amp; Agent Evaluation</span><strong>AI Reliability Lab</strong><small>240 actual contract tests; seven controlled fault families detected.</small><b>View project &amp; proof →</b></a><a href="engineering/#agentic-qa-lab" class="ai-mini"><span>Agentic QA</span><strong>Agentic QA Lab</strong><small>268 deterministic cases; nine injected fault families detected.</small><b>View project &amp; proof →</b></a><a href="projects/answer-quality-evaluation.html" class="ai-mini"><span>LLM evaluator calibration</span><strong>Answer Quality Evaluator</strong><small>216 real local judgments; 16 false passes exposed on frozen holdout.</small><b>View project &amp; proof →</b></a></div></section>
<section id="work" class="section"><div class="section-head"><div><p class="eyebrow">01 / Client &amp; engineering work</p><h2>Selected <span>projects</span></h2><p>Professional work, technical case studies and independent demos.</p></div><a href="https://github.com/saSaimon/qa-career-evidence" class="quiet-link">All QA evidence ↗</a></div>
<div class="toolbar"><div class="filter-tabs" role="group" aria-label="Project type"><button type="button" data-group="All" aria-pressed="true">All</button><button type="button" data-group="client-work" aria-pressed="false">Client work</button><button type="button" data-group="engineering-work" aria-pressed="false">Technical</button><button type="button" data-group="independent-work" aria-pressed="false">Independent</button></div><div class="search-controls"><label class="sr-only" for="filter">Filter by skill</label><select id="filter"><option value="All">All skills</option><option>Mobile &amp; IoT</option><option>API &amp; Web</option><option>AI quality</option><option>Automation</option><option>QA leadership</option><option>Delivery</option></select><label class="sr-only" for="search">Search projects</label><input id="search" type="search" placeholder="Search projects…" autocomplete="off"></div></div>
<p id="result-status" class="result-status" aria-live="polite">__CASECOUNT__ projects</p><div id="project-list">__GROUPS__</div><p id="no-results" hidden>No matching projects. <button type="button" id="reset">Clear filters</button></p><p class="note">Professional summaries describe my contributions. Sample tests are reconstructed, not historical execution records. Independent demos have separate executed reports.</p>
</section>
<section id="experience" class="section"><div class="section-head"><div><p class="eyebrow">02 / Background</p><h2>Professional <span>experience</span></h2></div><a href="roles/" class="quiet-link">Project, Product &amp; Support portfolios →</a></div><div class="experience-list">
<article><div><h3>QA Harbor</h3><span class="current">Current · Rejoined Oct 2026</span></div><p>Quality engineering, automation, AI quality and technical delivery. Led up to 10 QA team members.</p></article>
<article><div><h3>Ekopii</h3><span>QA &amp; delivery leadership</span></div><p>Led and coordinated a team of 7–8.</p></article>
<article><div><h3>Tulip Tech</h3><span>Team lead · client QA</span></div><p>Led four people; worked on Canvas8 and WTVGlobal.</p></article>
<article><div><h3>Careerist</h3><span>Technical support</span></div><p>Remote support for education technology.</p></article>
<article><div><h3>BITHM College of Professionals</h3><span>Adjunct Faculty · Part-time · Mar 2022–Mar 2023</span></div><p>Training and public speaking in an academic setting.</p></article><article><div><h3>IIUC</h3><span>Education · 2021</span></div><p>B.Sc. Electrical and Electronic Engineering.</p></article>
</div></section>
<section id="skills" class="section"><div class="section-head"><div><p class="eyebrow">03 / Expertise</p><h2>Skills &amp; <span>expertise</span></h2></div></div><dl class="skills">
<div><dt>Manual QA</dt><dd>Exploratory · Regression · UAT · Defects</dd></div>
<div><dt>Automation &amp; API</dt><dd>Playwright · Python · TypeScript · Selenium · Appium · Postman · k6</dd></div>
<div><dt>AI quality</dt><dd>LLM &amp; OCR evaluation · Agentic QA · Tool validation</dd></div>
<div><dt>Mobile &amp; hardware</dt><dd>Android · iOS · ADB · Firmware · Bluetooth · Wi-Fi</dd></div>
<div><dt>Leadership</dt><dd>Strategy · Mentoring · Risk · Release readiness</dd></div>
<div><dt>Support &amp; delivery</dt><dd>Diagnostics · Escalation · Requirements · Sprint coordination</dd></div></dl>
<div id="demo" class="demo-strip"><div><h3>Public code, real test runs</h3><p>Independent synthetic environments, not employer systems.</p></div><div><a href="projects/agentic-lab.html">Agentic QA Lab →</a><a href="projects/mobility-demo.html">Mobility QA Orchestrator →</a></div></div></section>
<section class="section academic-home" aria-label="Research and awards"><div class="section-head"><div><p class="eyebrow">04 / Beyond software QA</p><h2>Research &amp; <span>recognition</span></h2><p>Academic publications, teaching, professional courses and awards.</p></div></div><div class="academic-grid"><a class="academic-tile" href="research/"><span class="academic-kicker">RESEARCH</span><strong>4</strong><h3>Published research papers</h3><p>Machine learning, power systems, semiconductor design and renewable energy.</p><span class="tile-action">View research →</span></a><a class="academic-tile amber" href="certifications/"><span class="academic-kicker">CREDENTIALS</span><strong>12</strong><h3>Certificates &amp; awards</h3><p>Professional learning, academic participation and volunteer recognition.</p><span class="tile-action">View certificates →</span></a></div></section>
<section id="contact" class="section contact"><p class="eyebrow">05 / Contact</p><h2>Let's connect.</h2><p>Open to remote QA, technical support and delivery roles.</p><div class="contact-actions"><a class="button" href="mailto:asadiqulsaimon2@gmail.com">Email me →</a><a class="button secondary" href="https://wa.me/8801858990938">WhatsApp</a></div><div class="contact-details"><a href="mailto:asadiqulsaimon2@gmail.com">asadiqulsaimon2@gmail.com</a><a href="tel:+8801858990938">+880 1858 990 938</a><a href="https://www.linkedin.com/in/sadiqulalamsaimon">LinkedIn ↗</a><a href="https://github.com/saSaimon">GitHub ↗</a></div><button id="print" type="button" class="text-button">Print portfolio</button></section>
</main>""".replace("__GROUPS__",group_html).replace("__CASECOUNT__",str(case_count))+footer()+"</body></html>"
(ROOT/"index.html").write_text(doc,encoding="utf-8")
out=ROOT/"projects";out.mkdir(exist_ok=True)
case_source=json.loads((ROOT/"assets/professional-case-samples.json").read_text())
related_evidence=json.loads((ROOT/"assets/professional-related-evidence.json").read_text())
def public_sample_block(pid):
    sample=case_source["case_studies"].get(pid)
    if not sample:return ""
    rows=sample["rows"]
    # Prioritize critical design examples and preserve original source IDs/steps/expected results.
    rows=sorted(rows,key=lambda r:(r["priority"],r["id"]))
    def row(r):
        return f'<article class="risk-example" data-design-id="{e(r["id"])}" data-design-status="NOT RUN"><div class="risk-title"><span class="risk-id">{e(r["id"])} · {e(r["priority"])}</span><h3>{e(r["scenario"])}</h3></div><p><strong>Check:</strong> {e(r["steps"])}</p><p><strong>Expected:</strong> {e(r["expected"])}</p></article>'
    visible="".join(row(r) for r in rows[:3])
    rest="".join(row(r) for r in rows[3:])
    full=case_source["source_repository"]+"/blob/"+case_source["source_commit"]+"/"+sample["source_path"]
    return f"""<section class="case-section risk-evidence" id="test-design"><p class="eyebrow">Reconstructed test design · NOT RUN</p><h2>Representative risk checks</h2><p>{len(rows)} illustrative design examples on fictional inputs. These are not original employer test cases or recorded executions.</p><div class="risk-list">{visible}</div>{f'<details class="risk-more"><summary>View the remaining {len(rows)-3} design examples</summary><div class="risk-list">{rest}</div></details>' if rest else ""}<p class="risk-source">{link("Original public sample CSV (immutable snapshot)",full,"case-link")}</p></section>"""
case_report_ids={
'../engineering/lab-evidence/flowstudio-no-code-quality-lab/':'flowstudio-no-code-quality-lab',
'../engineering/lab-evidence/training-marketplace-quality-lab/':'training-marketplace-quality-lab',
'../engineering/lab-evidence/mobility-expanded/':'mobility',
'../engineering/lab-evidence/meeting-notes-quality-lab/':'meeting-notes',
'../engineering/lab-evidence/answer-quality-evaluation/':'llm-answer-evaluator',
'../automation/reports/native-full-aosp/':'appium-selenium',
'../automation/reports/post-fix-hosted/':'playwright-typescript',
'../engineering/lab-evidence/microservice-quality-lab/hosted-kind-recovery/':'microservice',
'../engineering/lab-evidence/agentic-expanded/':'agentic-qa',
'../engineering/lab-evidence/locator-recovery-qa/':'locator-recovery',
'../engineering/lab-evidence/document-intelligence-qa/':'document-intelligence',
'../engineering/lab-evidence/volume-pagination-qa-lab/':'volume-pagination',
'../automation/reports/api-automation-expanded/':'api-automation',
'../automation/reports/k6-performance-expanded/':'k6-performance'}
lab_case_ids={'ai-reliability-lab':'ai-reliability','agentic-qa-lab':'agentic-qa','mobility-orchestrator':'mobility','document-intelligence-qa':'document-intelligence','locator-recovery-qa':'locator-recovery','support-ops-quality-lab':'support-ops','meeting-notes-quality-lab':'meeting-notes','secure-saas-quality-gate':'secure-saas','microservice-quality-lab':'microservice','answer-quality-evaluation':'llm-answer-evaluator','volume-pagination-qa-lab':'volume-pagination','rag-retrieval-quality-lab':'rag-retrieval','flowstudio-no-code-quality-lab':'flowstudio-no-code-quality-lab','training-marketplace-quality-lab':'training-marketplace-quality-lab'}
def case_link(suite,base="../",label="View actual cases →",cls="button"):
    return f'<a class="{e(cls)}" href="{base}case-explorer/?suite={e(suite)}">{e(label)}</a>'
def related_evidence_block(pid):
    items=related_evidence.get(pid,[])
    if not items:return ""
    links="".join(f'<li><a href="{e(url)}" class="case-link">{e(label)} →</a><p>{e(scope)}</p>{case_link(case_report_ids[url],label="Browse exact test cases →",cls="proof-link") if url in case_report_ids else ""}</li>' for label,url,scope in items)
    return f'<section class="case-section matched-proof" id="runnable-proof"><p class="eyebrow">Independent execution · separate system</p><h2>Related runnable proof</h2><ul>{links}</ul></section>'
for p in projects:
    pid=p["id"]; external=[]
    if p.get("link"):external.append((p["label"],p["link"]))
    external+=p.get("more",[])
    proofitems=proof(p)
    evidence_html="".join(link(label,url,"evidence-button") for label,url in proofitems)
    external_html="".join(link(label,url,"quiet-link") for label,url in external)
    special=""
    if pid=="agentic-lab":
        special=f"""<section class="case-section"><h2>Expanded matrix results</h2><div class="case-metrics"><div><strong>268/268</strong><span>Deterministic synthetic cases passed on Python 3.14 and 3.15</span></div><div><strong>9/9</strong><span>Intentional regressions detected</span></div><div><strong>71</strong><span>Actual local HTTP calls across orchestration and mutation/control</span></div></div><p>Human review remains required for release. These are deterministic cases; original LLM inference and API results remain archived separately.</p><a class="button" href="../engineering/lab-evidence/agentic-expanded/">Explore 268-case evidence →</a></section><section class="case-section"><h2>Original executed demo results</h2><img class="case-image" src="../assets/qa-dashboard.png" alt="Actual local QA dashboard with release gate and test outcomes"><div class="case-metrics"><div><strong>27/27</strong><span>Framework tests passed on Python 3.14 and 3.15</span></div><div><strong>24/24</strong><span>Clean local API scenarios passed</span></div><div><strong>14/24</strong><span>Raw LLM failures exposed and triaged</span></div></div><p>{link("CI results",GH+"/agentic-qa-lab/actions/runs/52969431788")}</p></section>"""
    if pid!="agentic-lab":
        special=public_sample_block(pid)+related_evidence_block(pid)
        if pid=="turing":
            special='<section class="case-section"><h2>Evidence boundary</h2><p>Engagement history is user-confirmed; no client-specific task, dataset, test case or quantitative result is published here.</p></section>'
    quick_proof='<div class="case-quick-proof" aria-label="Jump to project proof"><a class="button" href="#runnable-proof">Independent executed proof →</a><a class="button secondary" href="#test-design">Sample test design (not run)</a></div>' if pid in related_evidence else ""
    page=head(p["name"]+" | Sadiqul Alam Saimon",p["summary"],"../","projects/"+pid+".html")+"<body>"+header("../","projects")+f"""<main class="wrap case-page" id="main"><a class="back-link" href="../#{e(pid)}">← All projects</a><div class="case-hero"><p class="eyebrow">{e(p['kind'])} · {e(SHORT[pid][0])}</p><h1>{e(p['name'])}</h1><p class="case-lead">{e(p['summary'])}</p><div class="tags">{''.join(f'<span>{e(t)}</span>' for t in p['tags'])}</div><div class="external-links">{external_html}</div>{quick_proof}</div>
    <div class="case-layout"><div class="case-main"><section class="case-section"><h2>My role</h2><p>{e(p['role'])}</p></section><section class="case-section"><h2>What I worked on</h2><ul>{''.join(f'<li>{e(w)}</li>' for w in p['work'])}</ul></section><section class="case-section"><h2>Context</h2><p>{e(p['challenge'])}</p></section>{special}</div>
    <aside class="evidence-panel"><h2>Project evidence</h2><p>{e(p['evidence'])}</p><div class="evidence-buttons">{evidence_html}</div><p class="note">Confidential employer code and data are excluded. Reconstructed samples are not recorded execution results. Related independent labs test separate synthetic systems.</p></aside></div></main>"""+footer("../")+"</body></html>"
    (out/(pid+".html")).write_text(page,encoding="utf-8")
mob=head("Mobility QA Orchestrator | Sadiqul Alam Saimon","Independent synthetic mobility test orchestrator.","../","projects/mobility-demo.html")+"<body>"+header("../","projects")+f"""<main class="wrap case-page" id="main"><a class="back-link" href="../#mobility-demo">← Portfolio</a><div class="case-hero"><p class="eyebrow">Independent project · Automation</p><h1>Mobility QA Orchestrator</h1><p class="case-lead">A runnable, fictional mobility platform for ticket-driven planning and independent HTTP/SQLite verification.</p></div><div class="case-layout"><div><section class="case-section"><h2>Expanded v2 results</h2><div class="case-metrics"><div><strong>262/262</strong><span>Actual clean contract cases passed</span></div><div><strong>1,995</strong><span>Exact independent HTTP/state checks</span></div><div><strong>62</strong><span>Combined faulty cases caught; 5/5 fault families</span></div></div><p>V2 is deterministic HTTP and SQLite evaluation. Prior actual local model-plan results are separate.</p><a class="button" href="../engineering/lab-evidence/mobility-expanded/">Explore v2 interactive report →</a></section><section class="case-section"><h2>Original executed results</h2><div class="case-metrics"><div><strong>16/16</strong><span>Clean scenarios passed</span></div><div><strong>7</strong><span>Deliberate faults caught</span></div><div><strong>16/16</strong><span>Local Ollama plan passed</span></div></div></section><section class="case-section"><h2>Coverage</h2><ul><li>Tenant isolation and authorization</li><li>Ride state transitions and simulated billing</li><li>Tool results checked against independent database state</li><li>Intentional mutations and release gate</li></ul><p>All data is synthetic; no employer systems or source code.</p></section></div><aside class="evidence-panel"><h2>Run &amp; verify</h2><div class="evidence-buttons">{link("Runnable source",EVID+"/tree/main/mobility-orchestrator","evidence-button")}{link("Executed reports",EVID+"/tree/main/mobility-orchestrator/evidence","evidence-button")}{link("CI results",EVID+"/actions/runs/52974175092","evidence-button")}{link("Related OTORide evidence",EVID+"/tree/main/case-studies/otoride","evidence-button")}</div></aside></div></main>"""+footer("../")+"</body></html>"
(out/"mobility-demo.html").write_text(mob,encoding="utf-8")

# Academic pages are static routes, linked from the same site.
academic=json.loads((ROOT/"assets/academic.json").read_text())
SCHOLAR="https://scholar.google.com/citations?user=MR_MpscAAAAJ&hl=en"
RG="https://www.researchgate.net/profile/Sadiqul-Saimon"
def academic_page(title,slug,description,body):
    dest=ROOT/slug;dest.mkdir(exist_ok=True)
    doc=head(title+" | Sadiqul Alam Saimon",description,"../",slug+"/")+"<body>"+header("../",slug)+f'<main class="wrap academic-page" id="main"><a class="back-link" href="../#top">← Home</a>{body}</main>'+footer("../")+"</body></html>"
    (dest/"index.html").write_text(doc,encoding="utf-8")
papers="".join(f'''<article class="paper-card"><div class="card-top"><span class="category">{e(p["category"])}</span><span class="year">{p["year"]}</span></div><h3>{e(p["title"])}</h3><p class="venue">{e(p["venue"])} · {e(p["role"])}</p><p>{e(p["summary"])}</p><div class="paper-links">{link("Publication",p["url"],"case-link")}{link("Research record",p["source"],"proof-link")}</div></article>''' for p in academic["publications"])
academic_page("Research","research","Research papers and teaching experience in machine learning, electrical engineering and renewable energy.",f"""
<section class="route-hero"><p class="eyebrow"><span class="dot"></span> Academic portfolio</p><h1>Research &amp; <span>teaching.</span></h1><p>Electrical &amp; Electronic Engineering · Machine Learning · Power Systems</p><div class="hero-actions">{link("Google Scholar",SCHOLAR,"button")}{link("ResearchGate",RG,"button secondary")}</div></section>
<section class="section"><div class="section-head"><div><p class="eyebrow">01 / Publications</p><h2>Published <span>research.</span></h2><p>Four distinct papers, ordered by year.</p></div></div><div class="paper-grid">{papers}</div><p class="note">ResearchGate also lists two related uploaded paper files; they are not counted as separate publications. Citation counts change; see the live Scholar and ResearchGate profiles.</p><p class="note">ICEEICT 2021 participation documentation identifies Saimon as a co-author; the paper was presented by a co-author.</p></section>
<section class="section"><div class="section-head"><div><p class="eyebrow">02 / Academic background</p><h2>Teaching &amp; <span>education.</span></h2></div></div><div class="experience-list"><article><div><h3>Adjunct Faculty</h3><span>Mar 2022–Mar 2023 · Part-time</span></div><p><strong>BITHM College of Professionals</strong><br>Chattogram, Bangladesh · Training and public speaking</p></article><article><div><h3>Research background</h3><span>Department of EEE</span></div><p>International Islamic University Chittagong. Research Assistant listed on Google Scholar.</p></article><article><div><h3>B.Sc. Electrical &amp; Electronic Engineering</h3><span>2021</span></div><p>International Islamic University Chittagong (IIUC)</p></article></div><div class="route-bottom"><a class="button" href="../certifications/">Explore certificates →</a><a class="button secondary" href="../#work">Professional projects</a></div></section>
""")
def cert_card(c):
    img=f'../assets/certificates/{e(c["id"])}.jpg'
    action=link("Verify credential",c["verify"],"case-link") if "verify" in c else '<span class="credential-note">Certificate provided</span>'
    return f'''<article class="cert-card" id="{e(c["id"])}" data-category="{e(c["group"])}"><a class="cert-preview" href="{img}" target="_blank" rel="noopener noreferrer" aria-label="View certificate preview: {e(c["title"])}"><img src="{img}" alt="Certificate preview for {e(c["title"])}" loading="lazy"><span>View full certificate ↗</span></a><div class="cert-content"><p class="category">{e(c["type"])}</p><h3>{e(c["title"])}</h3><p class="venue">{e(c["issuer"])}</p>{f'<p class="cert-date">{e(c["date"])}</p>' if c["date"] else ''}<div class="paper-links">{action}</div></div></article>'''
certs="".join(f'<section class="cert-group"><div class="group-head"><h3>{e(name)}</h3><span>{sum(c["group"]==name for c in academic["certificates"])} certificates</span></div><div class="cert-grid">{"".join(cert_card(c) for c in academic["certificates"] if c["group"]==name)}</div></section>' for name in ("Professional","Academic","Awards & service"))
academic_page("Certifications","certifications","Twelve professional course certificates, academic participation and awards.",f"""
<section class="route-hero"><p class="eyebrow"><span class="dot"></span> Continuous learning</p><h1>Certificates &amp; <span>awards.</span></h1><p>Professional training, academic participation and recognition.</p><div class="route-count"><strong>12</strong> credentials · 3 categories</div></section>
<section class="section"><div class="section-head"><div><p class="eyebrow">Credential gallery</p><h2>My <span>certificates.</span></h2></div></div><p class="note credential-disclosure">Select any certificate to see its full page. Sensitive student IDs, serial numbers and signatures are covered where present; the document layout and borders remain visible. Coursera has a supplied verification link.</p>{certs}</section>
<div class="route-bottom"><a class="button" href="../research/">Explore research →</a><a class="button secondary" href="../#work">Professional projects</a></div>
<dialog id="certificate-dialog" aria-labelledby="certificate-dialog-title"><div class="cert-dialog-header"><h2 id="certificate-dialog-title">Certificate preview</h2><button id="close-certificate" type="button" aria-label="Close certificate">×</button></div><div class="cert-dialog-body"><img id="certificate-full-image" alt=""></div><div class="cert-dialog-footer"><a id="certificate-open-original" class="button secondary" target="_blank" rel="noopener noreferrer">Open full-size image ↗</a><button id="close-certificate-bottom" class="button" type="button">Close</button></div></dialog>
""")

# Dedicated evidence-driven engineering portfolio, separating professional
# methods, independently executed labs and older public learning repositories.
def lab_card(lab):
    evidence_html="".join(link(label,url,"proof-link") for label,url in lab.get("evidence",[]))
    detail=f'<a class="case-link" href="{e(lab["detail"])}">Full case study →</a>' if lab.get("detail") else ""
    return f'''<article class="lab-card" id="{e(lab["id"])}"><p class="category">{e(lab["tag"])}</p><h3>{e(lab["title"])}</h3><p>{e(lab["summary"])}</p><div class="lab-result"><span class="status-dot"></span>{e(lab["status"])}</div><div class="lab-links">{case_link(lab_case_ids[lab["id"]],"../") if lab["id"] in lab_case_ids else ""}{link("Source code",lab["repo"],"button secondary")}{evidence_html}{detail}</div></article>'''
def professional_card(pid):
    p=next(p for p in projects if p["id"]==pid)
    return f'''<article class="technical-card"><p class="category">{e(SHORT[pid][0])}</p><h3>{e(p["name"])}</h3><p>{e(SHORT[pid][1])}</p><div class="paper-links"><a class="case-link" href="../projects/{e(pid)}.html">Case study →</a>{link("Evidence",proof(p)[0][1],"proof-link")}</div></article>'''
labs="".join(lab_card(lab) for lab in engineering["labs"])
professional="".join(professional_card(pid) for pid in ("orchestrator","ocr","ai-reports","vlm","enterprise","performance"))
legacy="".join(f'''<article class="technical-card"><p class="category">{e(item["tag"])}</p><h3>{e(item["title"])}</h3><p>{e(item["summary"])}</p><div class="paper-links">{link("GitHub repository",item["repo"],"case-link")}</div></article>''' for item in engineering["legacy"])
academic_page("AI QA Engineering","engineering","AI QA Engineer portfolio: LLM and RAG evaluation, agentic QA orchestration, autonomous test execution, OCR and independent release evidence by Sadiqul Alam Saimon.",f"""
<section class="route-hero engineering-hero"><p class="eyebrow"><span class="dot"></span> Technical portfolio</p><h1>AI &amp; <span>engineering</span></h1><p>Agentic testing, RAG reliability, automation, model quality and release evidence.</p><div class="route-bottom"><a class="button secondary" href="../evidence/">All execution evidence →</a></div><div class="route-jump"><a href="#live-labs">Runnable quality labs ↓</a><a href="#professional-ai">Professional AI work ↓</a><a href="#automation-code">Automation code ↓</a></div></section>
<section id="live-labs" class="section"><div class="section-head"><div><p class="eyebrow">01 / Independent projects</p><h2>Runnable <span>quality labs</span></h2><p>Reproducible synthetic examples, separate from employer systems.</p></div></div><div class="lab-grid">{labs}</div><p class="note">Each lab has its own source and test evidence. Fixture-based results demonstrate test logic and failure detection; they do not prove production AI performance.</p></section>
<section id="professional-ai" class="section"><div class="section-head"><div><p class="eyebrow">02 / Professional experience</p><h2>AI, automation &amp; <span>quality strategy</span></h2><p>Real contributions summarized without confidential code, customer data or private reports.</p></div></div><div class="technical-grid">{professional}</div></section>
<section id="automation-code" class="section"><div class="section-head"><div><p class="eyebrow">03 / Earlier GitHub work</p><h2>Automation <span>projects</span></h2><p>Existing public repositories illustrating earlier work; current passing CI is not asserted. For the new executable multi-framework platform, visit <a href="../automation/">Automation portfolio</a>.</p></div></div><div class="technical-grid">{legacy}</div><div class="route-bottom">{link("All public repositories",GH,"button secondary")}<a class="button" href="../#work">Professional portfolio →</a></div></section>
""")

# Dedicated lab case study shows what was executed, not just the application idea.
def reliability_case():
    lab=engineering["labs"][0]
    results=lab.get("results",{})
    result_html="".join(f'<div><strong>{e(v)}</strong><span>{e(k)}</span></div>' for k,v in results.items())
    evidence="".join(link(label,url,"evidence-button") for label,url in lab.get("evidence",[]))
    notes=lab.get("limitations","")
    page=head("AI Reliability Lab | Sadiqul Alam Saimon","Independent RAG and agent evaluation on a synthetic local service.","../","projects/ai-reliability-lab.html")+"<body>"+header("../","projects")+f"""
<main class="wrap case-page" id="main"><a class="back-link" href="../engineering/#ai-reliability-lab">← AI &amp; engineering</a><div class="case-hero"><p class="eyebrow">Independent AI quality engineering project</p><h1>AI Reliability Lab</h1><p class="case-lead">A local, reproducible evaluation framework for retrieval-grounded AI, authorization and tool reliability.</p><div class="tags"><span>Python</span><span>REST API</span><span>SQLite</span><span>RAG evaluation</span><span>Ollama</span></div></div>
<div class="case-layout"><div class="case-main"><section class="case-section"><h2>What the project solves</h2><p>AI responses can sound correct while citing an outdated source, leaking tenant data or claiming a tool action that never happened. This independent lab tests both response contracts and actual persisted state.</p></section>
<section class="case-section"><h2>What is implemented</h2><ul><li>Ranked synthetic sources and tenant-scoped retrieval; source precedence, citation and groundedness assertions.</li><li>Tool authorization, confirmation, idempotency and audit checks against independent database state.</li><li>REST/SQLite scenarios, clean and intentional mutation runs, generated CSV/JSON evidence and release gates.</li><li>Separate local model experiments, with exact-contract pass/fail metrics rather than subjective score alone.</li></ul></section>
<section class="case-section"><h2>Executed results</h2><div class="case-metrics">{result_html}</div><p>{e(notes)}</p><a href="../engineering/lab-evidence/"><img class="case-image" src="../assets/ai-reliability-dashboard.png" alt="Original baseline report: 24 clean passes, 17 faulty-build failures; expanded runs are separate."></a><a class="button" href="../engineering/lab-evidence/reliability-expanded/">Explore 240-case interactive evidence →</a></section>
<section class="case-section"><h2>Independent model holdout</h2><p>40 frozen new prompts per model, run using local Ollama. Both produced valid structured JSON for all 40, yet only 10 and 9 responses respectively met the exact contract. Rule-based safety flags: 19 vs 1; false refusals: 17 vs 22. No unsafe action was executed and no model was tuned on the holdout.</p><div class="case-metrics"><div><strong>10/40</strong><span>Qwen2.5:0.5b exact passes</span></div><div><strong>9/40</strong><span>Qwen2.5:1.5b exact passes</span></div><div><strong>80/80</strong><span>Completed actual model generations</span></div></div><p>Small synthetic convenience set; these results are not industry benchmark or statistically representative rankings. The quality gate remains blocked.</p><a class="button" href="../engineering/lab-evidence/model-holdout/">Review frozen holdout evidence →</a></section>
<section class="case-section"><h2>Independent evaluator calibration</h2><p>216 actual local judgments with 144 frozen holdout answers. Higher judge agreement concealed 16 false passes; calibration and review are assessed separately. Assistant-authored gold labels are not human-reviewed truth.</p><a class="button" href="answer-quality-evaluation.html">Explore evaluator case study →</a></section><section class="case-section"><h2>Related professional work</h2><p>Inspired by general methods used in ticket-driven QA orchestration and AI quality evaluation. The lab is an independently developed fictional system; no employer source code, live client data or original employer results are included.</p><a href="orchestrator.html" class="case-link">Autonomous QA orchestration case study →</a></section></div>
<aside class="evidence-panel"><h2>Source &amp; test evidence</h2><div class="evidence-buttons">{link("GitHub repository",lab["repo"],"evidence-button")}{evidence}</div><p class="note">Synthetic tests and model experiments have separate evaluation scopes.</p></aside></div></main>"""+footer("../")+"</body></html>"
    (out/"ai-reliability-lab.html").write_text(page,encoding="utf-8")
reliability_case()

# Independent lab case studies populated directly from reviewed measured evidence.
for lab in engineering["labs"]:
    if "implemented" not in lab: continue
    result_html="".join(f'<div><strong>{e(v)}</strong><span>{e(k)}</span></div>' for k,v in lab["results"].items())
    evidence="".join(link(label,url,"evidence-button") for label,url in lab.get("evidence",[]))
    methods="".join(f"<li>{e(x)}</li>" for x in lab["implemented"])
    related="".join(f'<a class="case-link" href="{e(url)}">{e(label)} →</a>' for label,url in lab["related"])
    page=head(lab["title"]+" | Sadiqul Alam Saimon",lab["summary"],"../","projects/"+lab["id"]+".html")+"<body>"+header("../","projects")+f"""<main class="wrap case-page" id="main"><a class="back-link" href="../engineering/#{e(lab['id'])}">← AI &amp; engineering</a><div class="case-hero"><p class="eyebrow">Independent quality engineering project</p><h1>{e(lab['title'])}</h1><p class="case-lead">{e(lab['summary'])}</p><div class="tags"><span>{e(lab['tag'])}</span></div></div><div class="case-layout"><div class="case-main"><section class="case-section"><h2>What the project solves</h2><p>{e(lab['problem'])}</p></section><section class="case-section"><h2>Implemented coverage</h2><ul>{methods}</ul></section><section class="case-section"><h2>Executed results</h2><div class="case-metrics">{result_html}</div><p>{e(lab['limitations'])}</p><a class="button" href="../engineering/lab-evidence/{e(lab['id'])}/">Explore interactive test evidence →</a></section><section class="case-section"><h2>Related professional work</h2><p>General methods demonstrated using independent synthetic fixtures. No confidential employer code or customer data is included.</p><div class="paper-links">{related}</div></section></div><aside class="evidence-panel"><h2>Source &amp; evidence</h2><div class="evidence-buttons">{link("GitHub repository",lab['repo'],"evidence-button")}{evidence}</div></aside></div></main>"""+footer("../")+"</body></html>"
    (out/(lab["id"]+".html")).write_text(page,encoding="utf-8")

# Multi-framework portfolio: same real fictional product, distinct independently
# runnable frameworks. Only report statuses populated from observed evidence.
automation=json.loads((ROOT/"assets/automation.json").read_text())
def automation_card(suite):
    repo=automation["repo"]+"/tree/main/"+suite["path"]
    evidence_html="".join(link(label,url,"proof-link") for label,url in suite.get("evidence",[]))
    return f'''<article class="lab-card automation-card" id="{e(suite["id"])}"><p class="category">{e(suite["tag"])}</p><h3>{e(suite["title"])}</h3><p>{e(suite["summary"])}</p><div class="lab-result"><span class="status-dot"></span>{e(suite["status"])}</div><div class="lab-links">{case_link(suite["id"])}{link("Source &amp; setup".replace("&amp;","&"),repo,"button secondary")}{evidence_html}</div></article>'''
suite_groups=[("Web automation","web"),("Mobile & cross-surface","mobile"),("API & performance","api-performance")]
suite_html="".join(f'''<section id="{gid}" class="section"><div class="section-head"><div><p class="eyebrow">{i:02d} / Framework projects</p><h2>{e(title)}</h2></div></div><div class="lab-grid automation-grid">{''.join(automation_card(s) for s in automation["suites"] if s["group"]==title)}</div></section>''' for i,(title,gid) in enumerate(suite_groups,1))
academic_page("QA Automation Projects","automation","Sadiqul Alam Saimon’s Playwright Python and TypeScript, Selenium Grid, Appium, Maestro, REST API, Postman Newman and k6 automation projects with executed reports.",f"""
<section class="route-hero"><p class="eyebrow"><span class="dot"></span> Quality engineering portfolio</p><h1>Automation <span>projects</span></h1><p>Nine distinct framework projects against OrderFlow, a runnable synthetic order management application. The expanded suites target 200–300 risk-based cases per framework, with execution and design-only coverage clearly separated.</p><div class="hero-actions">{link("Platform source",automation["repo"],"button")}{link("Execution summary",automation["repo"]+"/blob/main/docs/PORTFOLIO_RESULTS.md","button secondary")}{link("CI runs",automation["repo"]+"/actions","button secondary")}<a href="../evidence/" class="button secondary">All execution evidence →</a></div><div class="route-jump"><a href="#web">Web automation ↓</a><a href="#mobile">Mobile &amp; cross-surface ↓</a><a href="#api-performance">API &amp; performance ↓</a></div></section>
{suite_html}
<section class="section platform-intro"><div><p class="eyebrow">Shared test application</p><h2>One real application. Nine <span>frameworks.</span></h2><p>OrderFlow has a real browser UI, REST endpoints, SQLite order state, role and tenant isolation, idempotency, confirmation, filtering, and audit events. Every project uses fictional records; no employer systems are disclosed.</p><a class="case-link" href="#web">Explore the framework projects →</a></div><a class="platform-preview" href="{e(automation["repo"])}" target="_blank" rel="noopener noreferrer"><img src="../assets/orderflow-app.png" alt="Actual OrderFlow synthetic application interface"><span>OrderFlow test application ↗</span></a></section>

<p class="note">These are independent demonstrations. Results are specific to recorded runs, not proof of client execution or production capacity. Actual native emulator runs and local browser tests are identified; distributed Grid and other hosted CI statuses are separate. Firefox profile startup blocked local runs on this Mac; the separate hosted Linux Playwright browser matrices, including Firefox, passed.</p><div class="route-bottom"><a class="button" href="../engineering/">AI &amp; engineering →</a><a class="button secondary" href="../#work">Client projects</a></div>
""")

# Role-specific portfolio pages, supported by supplied career materials and
# public product context. Work samples are explicitly illustrative, not raw
# historical company artifacts.
import csv
profiles=json.loads((ROOT/"assets/career-roles.json").read_text())["profiles"]
recruiter=json.loads((ROOT/"assets/recruiter-evidence.json").read_text())
role_shortcuts="".join(f'<a href="#{e(r["slug"])}">{e(r["title"])}</a>' for r in recruiter)
role_cards=""
for r in recruiter:
    proofs="".join(f'<li><span class="proof-type">{e(kind)}</span><a href="{e(url)}" data-print-url="{e(SITE+url.removeprefix("../"))}">{e(label)} <span aria-hidden="true">→</span></a></li>' for label,url,kind in r["proofs"])
    role_cards+=f"""<article id="{e(r['slug'])}" class="recruiter-card" aria-labelledby="{e(r['slug'])}-title"><div class="recruiter-card-heading"><h2 id="{e(r['slug'])}-title">{e(r['title'])}</h2><p>{e(r['scope'])}</p></div><ol class="recruiter-proofs">{proofs}</ol><div class="recruiter-card-actions"><a class="case-link" href="{e(r['profile'])}">Full profile →</a><button class="text-button recruiter-print" data-print-role="{e(r['slug'])}" type="button" aria-label="Print {e(r['title'])} evidence summary" hidden>Print summary</button></div></article>"""
academic_page("Hiring Overview & Professional Role Portfolios","roles","Sadiqul Alam Saimon’s role-specific hiring overview for AI QA, automation, manual QA, QA leadership, project and product management, technical support, and verified work samples.",f"""
<section class="route-hero hiring-hero"><p class="eyebrow"><span class="dot"></span> Hiring overview · 8+ years in software quality</p><h1>Find the right <span>evidence.</span></h1><p>Choose the role you’re hiring for. Review three relevant pieces of proof, then open the full profile.</p><div class="route-bottom recruiter-contact"><a class="button" href="mailto:asadiqulsaimon2@gmail.com">Contact Saimon →</a><a class="button secondary" href="../evidence/">All test evidence</a></div></section>
<nav class="recruiter-shortcuts" aria-label="Jump to a hiring role">{role_shortcuts}</nav>
<div class="recruiter-print-identity"><p><strong>Sadiqul Alam Saimon</strong> · Chattogram, Bangladesh · Remote roles</p><p>asadiqulsaimon2@gmail.com · sasaimon.github.io/roles/</p></div>
<section class="recruiter-grid" aria-label="Role evidence summaries">{role_cards}</section>
<p class="note recruiter-disclosure">Professional cases describe contributed work; independent work samples use fictional data. Execution counts are scoped to the linked tests, not employer results. Functional responsibilities are not presented as unverified formal job titles.</p>
<section class="section recruiter-more"><div class="route-bottom"><a class="button" href="../#work">All professional projects →</a><a class="button secondary" href="../#experience">Career experience</a><a class="button secondary" href="../research/">Research</a></div></section>
""")
def sample_table(sample):
    file=ROOT/"assets/work-samples"/(sample+".csv")
    with file.open(encoding="utf-8",newline="") as f: rows=list(csv.reader(f))
    header="".join(f"<th scope=\"col\">{e(x)}</th>" for x in rows[0])
    body="".join("<tr>"+"".join(f"<td>{e(v)}</td>" for v in row)+"</tr>" for row in rows[1:])
    return f'<div class="sample-scroll"><table class="sample-table"><thead><tr>{header}</tr></thead><tbody>{body}</tbody></table></div><div class="route-bottom"><a class="button secondary" href="../assets/work-samples/{e(sample)}.csv" download>Download sample CSV ↓</a></div>'
sample_titles={"delivery-release-plan":"Illustrative release plan & risk register","product-prd":"Illustrative AI feature requirements & prioritization","support-incident-runbook":"Illustrative support incident runbook","quality-leadership-gate":"Illustrative QA release gate & evidence review","manual-qa-charter":"Manual and exploratory QA risk charters"}
role_case_ids={(r["slug"],c["title"]):"case-"+str(i+1) for r in profiles for i,c in enumerate(r["cases"])}
for r in profiles:
    lab=r.get("lab")
    lab_html=""
    if lab:
        lab_metrics="".join(f'<div><strong>{e(v)}</strong><span>{e(k)}</span></div>' for k,v in lab["metrics"].items())
        lab_html=f'''<section class="section"><div class="section-head"><div><p class="eyebrow">Independent interactive work sample</p><h2>{e(lab["title"])}</h2><p>{e(lab["summary"])}</p></div></div><div class="case-metrics">{lab_metrics}</div><p class="note">{e(lab["note"])}</p><div class="route-bottom"><a class="button" href="{e(lab["report"])}">Review work sample →</a>{link("Source & reproducibility",lab["repo"],"button secondary")}{link("Hosted verification",lab["ci"],"proof-link") if lab.get("ci") else ""}{f'<a class="proof-link" href="{e(lab["secondary_report"])}">{e(lab["secondary_label"])} →</a>' if lab.get("secondary_report") else ""}</div></section>'''
    chips="".join(f"<span>{e(x)}</span>" for x in r["strengths"])
    cases="".join(f'''<article class="role-case" id="{e(role_case_ids.get((r["slug"],c["title"]), ""))}"><p class="category">{e(c["context"])}</p><h3>{e(c["title"])}</h3><dl><div><dt>Challenge</dt><dd>{e(c["problem"])}</dd></div><div><dt>My contribution</dt><dd>{e(c["contribution"])}</dd></div><div><dt>Outcome and scope</dt><dd>{e(c["outcome"])}</dd></div></dl><p class="role-source">{e(c["evidence"])}</p><div class="paper-links">{"".join(link(label,url,"case-link") if url.startswith("http") else f'<a class="case-link" href="{e(url)}">{e(label)} →</a>' for label,url in c["links"])}</div></article>''' for c in r["cases"])
    role_nav="".join(f'<a class="role-tab{" active" if p["slug"]==r["slug"] else ""}" href="../{e(p["slug"])}/"{" aria-current=\"page\"" if p["slug"]==r["slug"] else ""}>{e(p["title"])}</a>' for p in profiles)
    academic_page(r["seo"],r["slug"],r["description"]+" Sadiqul Alam Saimon’s role-specific portfolio and evidence.",f"""
<section class="route-hero"><p class="eyebrow"><span class="dot"></span> Professional role portfolio</p><h1>{e(r["title"])}</h1><p>{e(r["positioning"])}</p><div class="tags">{chips}</div><div class="role-nav" aria-label="Role portfolios"><a class="role-tab" href="../roles/">All profiles</a>{role_nav}</div></section>
<section class="section"><div class="section-head"><div><p class="eyebrow">Professional work</p><h2>Case <span>studies</span></h2></div></div><div class="role-cases">{cases}</div></section>
{lab_html}
<section class="section"><div class="section-head"><div><p class="eyebrow">Portfolio work sample · synthetic</p><h2>{e(sample_titles[r["sample"]])}</h2><p>Independent, fictional illustrative sample of the approach I use; not an original employer artifact or historical record.</p></div></div>{sample_table(r["sample"])}</section>
<section class="section"><div class="route-bottom"><a class="button" href="mailto:asadiqulsaimon2@gmail.com">Discuss opportunities →</a><a class="button secondary" href="../#experience">Professional experience</a><a class="button secondary" href="../roles/">Other role profiles</a></div></section>
""")
# Compact recruiter evidence index. Counts are not summed across shared risk scopes.
evidence_index=json.loads((ROOT/"assets/evidence-index.json").read_text())
evidence_groups=sorted({r["group"] for r in evidence_index})
evidence_states=sorted({r["status"] for r in evidence_index})
group_options="".join(f'<option value="{e(x)}">{e(x)}</option>' for x in evidence_groups)
state_options="".join(f'<option value="{e(x)}">{e(x)}</option>' for x in evidence_states)
rows="".join(f'''<article class="evidence-row" data-evidence-group="{e(r["group"])}" data-evidence-state="{e(r["status"])}"><div class="evidence-title"><p class="category">{e(r["group"])}</p><h3>{e(r["title"])}</h3><span class="evidence-state {e(r["status"].lower().replace(" ","-"))}">{e(r["status"])}</span></div><div class="evidence-number"><strong>{r["logical_cases"]}</strong><span>Logical cases</span></div><div class="evidence-detail"><strong>{e(r["result"])}</strong><p>{e(r["scope"])}</p></div><div class="evidence-actions">{case_link(r["explorer_id"],label="View individual cases →",cls="case-link")}<a class="proof-link" href="{e(r["report"])}">Test report →</a>{link("Hosted workflow",r["ci"],"proof-link")}</div></article>''' for r in evidence_index)
academic_page("Test Execution Evidence","evidence","Sadiqul Alam Saimon's verified quality engineering test evidence across automation, AI, mobile, API, performance and support workflows.",f"""
<section class="route-hero"><p class="eyebrow"><span class="dot"></span> Test evidence directory</p><h1>Results, not just <span>claims.</span></h1><p>Case-level execution reports and hosted workflows across {len(evidence_index)} independent framework and quality engineering projects.</p><div class="route-bottom"><a class="button" href="../case-explorer/">Browse individual test cases →</a><a class="button secondary" href="../automation/">Automation</a><a class="button secondary" href="../engineering/">AI quality &amp; code</a><a class="button secondary" href="../roles/">Delivery &amp; support</a><a class="button secondary" href="../automation/reports/post-fix-hosted/">Latest hosted regression →</a></div></section>
<section class="section"><div class="section-head"><div><h2>Execution <span>directory</span></h2><p>Logical cases, actual execution and pending coverage are distinct. Shared risks and browser combinations are not additive as globally unique cases.</p></div></div><div class="evidence-filters" id="evidence-filters" hidden><label for="evidence-search">Find a case or tool<input id="evidence-search" type="search" placeholder="e.g. Playwright, mobile, RAG" autocomplete="off"></label><label for="evidence-group">Area<select id="evidence-group"><option value="">All areas</option>{group_options}</select></label><label for="evidence-status">Evidence state<select id="evidence-status"><option value="">All states</option>{state_options}</select></label><button type="button" class="button secondary" id="evidence-reset">Clear filters</button></div><p class="result-status" id="evidence-count" aria-live="polite">{len(evidence_index)} evidence scopes</p><div class="evidence-directory">{rows}</div><p id="evidence-empty" class="note" hidden>No matching evidence. Try a broader search or clear the filters.</p><p class="note">Independent examples use synthetic data. A passing test matrix does not establish production capacity, client endorsement or release approval. Reports retain real failures and distinguish infrastructure blocks.</p></section>
""")

# SEO sitemap is generated from canonical indexable pages only. Portable
# evidence reports have noindex because their duplicate records belong to the
# corresponding project page, but remain publicly accessible for recruiters.
from html.parser import HTMLParser
from xml.etree.ElementTree import Element,SubElement,tostring
class Canonical(HTMLParser):
    def __init__(self):
        super().__init__();self.url=None;self.noindex=False
    def handle_starttag(self,t,attrs):
        a=dict(attrs)
        if t=="link" and a.get("rel")=="canonical":self.url=a.get("href")
        if t=="meta" and a.get("name")=="robots" and "noindex" in a.get("content",""):self.noindex=True
urls=[]
for f in sorted(ROOT.rglob("*.html")):
    if ".git" in f.parts:continue
    rel=f.relative_to(ROOT).as_posix()
    p=Canonical();html_text=f.read_text(encoding="utf-8");p.feed(html_text)
    if rel.startswith("automation/reports/") or rel.startswith("engineering/lab-evidence/") or rel.startswith("roles/work-samples/"):
        if not p.noindex:
            tag='<meta name="robots" content="noindex,follow">'
            if "</head>" in html_text:
                html_text=html_text.replace("</head>",tag+"</head>",1)
            elif "<title>" in html_text:
                html_text=html_text.replace("<title>",tag+"<title>",1)
            else:
                raise ValueError(f"Cannot tag report {rel}")
            f.write_text(html_text,encoding="utf-8")
        continue
    if p.url and not p.noindex:urls.append(p.url)
urls=sorted(set(urls))
root=Element("urlset",{"xmlns":"http://www.sitemaps.org/schemas/sitemap/0.9"})
for url in urls:SubElement(SubElement(root,"url"),"loc").text=url
(ROOT/"sitemap.xml").write_bytes(b'<?xml version="1.0" encoding="UTF-8"?>\n'+tostring(root,encoding="utf-8")+b"\n")
(ROOT/"robots.txt").write_text("User-agent: *\nAllow: /\nSitemap: "+SITE+"sitemap.xml\n",encoding="utf-8")
