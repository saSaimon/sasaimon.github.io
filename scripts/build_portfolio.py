"""Generate compact project cards and individually linkable case studies."""
from pathlib import Path
import html, json
ROOT=Path(__file__).resolve().parents[1]
projects=json.loads((ROOT/"assets/project-index.json").read_text())
def e(x): return html.escape(str(x),quote=True)
def link(label,url,cls=""):
    return f'<a class="{e(cls)}" href="{e(url)}" target="_blank" rel="noopener noreferrer">{e(label)}<span aria-hidden="true"> ↗</span></a>'
GH="https://github.com/saSaimon"
EVID=GH+"/qa-career-evidence"
SHORT={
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
groups=[("client-work","Client & product work",[projects[i] for i in (0,2,5,4,3,6,7,1,8)]),("engineering-work","Technical case studies",projects[9:16]),("independent-work","Independent projects",projects[16:])]
def proof(p):
    items=[("Evidence brief",EVID+"/tree/main/case-studies/"+p["id"])]
    if p["id"] not in ("turing","agentic-lab"): items.append(("Sample test cases",EVID+"/blob/main/case-studies/"+p["id"]+"/test-cases.csv"))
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
    <div class="card-actions"><a class="case-link" href="projects/{e(p['id'])}.html">View case study <span aria-hidden="true">→</span></a>{link("Evidence",proof(p)[0][1],"proof-link")}</div>
    </article>"""
def head(title,description,base="",canonical=""):
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="{e(description)}"><title>{e(title)}</title><link rel="canonical" href="https://sasaimon.github.io/{e(canonical)}"><link rel="stylesheet" href="{base}style.css?v=6"><script src="{base}app.js?v=6" defer></script></head>"""
def header(base=""):
    return f"""<a class="skip" href="#main">Skip to content</a><header><div class="wrap header"><a class="site-name" href="{base}#top">Sadiqul<span class="name-dot">.</span></a><nav aria-label="Main navigation"><a href="{base}#work">Projects</a><a href="{base}#experience">Experience</a><a href="{base}#skills">Skills</a><a href="{base}#contact">Contact</a></nav></div></header>"""
def footer(base=""):
    return f'<footer><div class="wrap footer"><span>© 2026 Sadiqul Alam Saimon</span><a href="{base}#top">Back to top ↑</a></div></footer>'
mobility_card=f"""<article class="project-card" id="mobility-demo" data-tags="Automation|AI quality|API &amp; Web" data-search="Mobility QA Orchestrator ticket planning HTTP SQLite automation AI quality">
<div class="card-top"><span class="category">Public demo</span></div><h3><a href="projects/mobility-demo.html">Mobility QA Orchestrator</a></h3><p class="card-summary">Ticket-driven automation with 16 clean cases and 7 detected faults.</p><div class="tags"><span>Automation</span><span>AI quality</span></div><div class="card-actions"><a class="case-link" href="projects/mobility-demo.html">View case study →</a>{link("Evidence",EVID+"/tree/main/mobility-orchestrator/evidence","proof-link")}</div></article>"""
group_html="".join(f'<section class="project-group" id="{gid}"><div class="group-head"><h3>{e(title)}</h3><span>{len(rows)+(gid=="independent-work")} projects</span></div><div class="projects">{"".join(card(p) for p in rows)}{mobility_card if gid=="independent-work" else ""}</div></section>' for gid,title,rows in groups)
doc=head("Sadiqul Alam Saimon | Portfolio","QA engineering, AI quality and team leadership. Real projects and public technical evidence.")+"<body>"+header()+"""
<main id="main" class="wrap"><div id="top"></div>
<section class="hero"><div class="hero-copy"><p class="eyebrow"><span class="dot"></span> Chattogram, Bangladesh · Open to remote roles</p><h1>Sadiqul Alam Saimon</h1><p class="role">Quality Engineer &amp; Team Lead</p><p class="intro-text">Hands-on QA across mobile, web, API, AI and connected devices. Experience in technical support and project delivery.</p><div class="hero-actions"><a href="#work" class="button">Explore projects <span aria-hidden="true">→</span></a><a href="mailto:asadiqulsaimon2@gmail.com" class="button secondary">Get in touch</a></div><div class="socials"><a href="https://github.com/saSaimon">GitHub ↗</a><a href="https://www.linkedin.com/in/sadiqulalamsaimon">LinkedIn ↗</a><a href="https://wa.me/8801858990938">WhatsApp ↗</a></div></div>
<div class="hero-facts"><div><strong>8+</strong><span>Years in software QA</span></div><div><strong>10</strong><span>Team members led</span></div><div><strong>16</strong><span>Professional case studies</span></div></div></section>
<section id="work" class="section"><div class="section-head"><div><p class="eyebrow">01 / Portfolio</p><h2>Projects</h2><p>Real product work. Technical case studies. Evidence behind each.</p></div><a href="https://github.com/saSaimon/qa-career-evidence" class="quiet-link">All QA evidence ↗</a></div>
<div class="toolbar"><div class="filter-tabs" role="group" aria-label="Project type"><button type="button" data-group="All" aria-pressed="true">All</button><button type="button" data-group="client-work" aria-pressed="false">Client work</button><button type="button" data-group="engineering-work" aria-pressed="false">Technical</button><button type="button" data-group="independent-work" aria-pressed="false">Independent</button></div><div class="search-controls"><label class="sr-only" for="filter">Filter by skill</label><select id="filter"><option value="All">All skills</option><option>Mobile &amp; IoT</option><option>API &amp; Web</option><option>AI quality</option><option>Automation</option><option>QA leadership</option><option>Delivery</option></select><label class="sr-only" for="search">Search projects</label><input id="search" type="search" placeholder="Search projects…" autocomplete="off"></div></div>
<p id="result-status" class="result-status" aria-live="polite">18 projects</p><div id="project-list">__GROUPS__</div><p id="no-results" hidden>No matching projects. <button type="button" id="reset">Clear filters</button></p><p class="note">Professional summaries describe my contributions. Sample tests are reconstructed, not historical execution records. Independent demos have separate executed reports.</p>
</section>
<section id="experience" class="section"><div class="section-head"><div><p class="eyebrow">02 / Background</p><h2>Experience</h2></div></div><div class="experience-list">
<article><div><h3>QA Harbor</h3><span class="current">Current · Rejoined Oct 2026</span></div><p>Quality engineering, automation, AI quality and technical delivery. Led up to 10 QA team members.</p></article>
<article><div><h3>Ekopii</h3><span>QA &amp; delivery leadership</span></div><p>Led and coordinated a team of 7–8.</p></article>
<article><div><h3>Tulip Tech</h3><span>Team lead · client QA</span></div><p>Led four people; worked on Canvas8 and WTVGlobal.</p></article>
<article><div><h3>Careerist</h3><span>Technical support</span></div><p>Remote support for education technology.</p></article>
<article><div><h3>IIUC</h3><span>Education · 2021</span></div><p>B.Sc. Electrical and Electronic Engineering.</p></article>
</div></section>
<section id="skills" class="section"><div class="section-head"><div><p class="eyebrow">03 / Expertise</p><h2>Skills</h2></div></div><dl class="skills">
<div><dt>Manual QA</dt><dd>Exploratory · Regression · UAT · Defects</dd></div>
<div><dt>Automation &amp; API</dt><dd>Playwright · Python · TypeScript · Selenium · Appium · Postman · k6</dd></div>
<div><dt>AI quality</dt><dd>LLM &amp; OCR evaluation · Agentic QA · Tool validation</dd></div>
<div><dt>Mobile &amp; hardware</dt><dd>Android · iOS · ADB · Firmware · Bluetooth · Wi-Fi</dd></div>
<div><dt>Leadership</dt><dd>Strategy · Mentoring · Risk · Release readiness</dd></div>
<div><dt>Support &amp; delivery</dt><dd>Diagnostics · Escalation · Requirements · Sprint coordination</dd></div></dl>
<div id="demo" class="demo-strip"><div><h3>Public code, real test runs</h3><p>Independent synthetic environments, not employer systems.</p></div><div><a href="projects/agentic-lab.html">Agentic QA Lab →</a><a href="projects/mobility-demo.html">Mobility QA Orchestrator →</a></div></div></section>
<section id="contact" class="section contact"><p class="eyebrow">04 / Contact</p><h2>Let's connect.</h2><p>Open to remote QA, technical support and delivery roles.</p><div class="contact-actions"><a class="button" href="mailto:asadiqulsaimon2@gmail.com">Email me →</a><a class="button secondary" href="https://wa.me/8801858990938">WhatsApp</a></div><div class="contact-details"><a href="mailto:asadiqulsaimon2@gmail.com">asadiqulsaimon2@gmail.com</a><a href="tel:+8801858990938">+880 1858 990 938</a><a href="https://www.linkedin.com/in/sadiqulalamsaimon">LinkedIn ↗</a><a href="https://github.com/saSaimon">GitHub ↗</a></div><button id="print" type="button" class="text-button">Print portfolio</button></section>
</main>""".replace("__GROUPS__",group_html)+footer()+"</body></html>"
(ROOT/"index.html").write_text(doc,encoding="utf-8")
out=ROOT/"projects";out.mkdir(exist_ok=True)
for p in projects:
    pid=p["id"]; external=[]
    if p.get("link"):external.append((p["label"],p["link"]))
    external+=p.get("more",[])
    proofitems=proof(p)
    evidence_html="".join(link(label,url,"evidence-button") for label,url in proofitems)
    external_html="".join(link(label,url,"quiet-link") for label,url in external)
    special=""
    if pid=="agentic-lab":
        special=f"""<section class="case-section"><h2>Executed demo results</h2><img class="case-image" src="../assets/qa-dashboard.png" alt="Actual local QA dashboard with release gate and test outcomes"><div class="case-metrics"><div><strong>27/27</strong><span>Framework tests passed on Python 3.14 and 3.15</span></div><div><strong>24/24</strong><span>Clean local API scenarios passed</span></div><div><strong>14/24</strong><span>Raw LLM failures exposed and triaged</span></div></div><p>{link("CI results",GH+"/agentic-qa-lab/actions/runs/52969431788")}</p></section>"""
    if pid in ("otoride","skootel","orchestrator"):
        special='<section class="case-section related"><h2>Related public demo</h2><p>A clean-room mobility QA orchestrator on a fictional system, with actual synthetic execution results.</p><a class="case-link" href="mobility-demo.html">Explore the runnable project →</a></section>'
    page=head(p["name"]+" | Sadiqul Alam Saimon",p["summary"],"../","projects/"+pid+".html")+"<body>"+header("../")+f"""<main class="wrap case-page" id="main"><a class="back-link" href="../#{e(pid)}">← All projects</a><div class="case-hero"><p class="eyebrow">{e(p['kind'])} · {e(SHORT[pid][0])}</p><h1>{e(p['name'])}</h1><p class="case-lead">{e(p['summary'])}</p><div class="tags">{''.join(f'<span>{e(t)}</span>' for t in p['tags'])}</div><div class="external-links">{external_html}</div></div>
    <div class="case-layout"><div class="case-main"><section class="case-section"><h2>My role</h2><p>{e(p['role'])}</p></section><section class="case-section"><h2>What I worked on</h2><ul>{''.join(f'<li>{e(w)}</li>' for w in p['work'])}</ul></section><section class="case-section"><h2>Context</h2><p>{e(p['challenge'])}</p></section>{special}</div>
    <aside class="evidence-panel"><h2>Project evidence</h2><p>{e(p['evidence'])}</p><div class="evidence-buttons">{evidence_html}</div><p class="note">Confidential employer code and data are excluded. Reconstructed samples are not recorded execution results.</p></aside></div></main>"""+footer("../")+"</body></html>"
    (out/(pid+".html")).write_text(page,encoding="utf-8")
mob=head("Mobility QA Orchestrator | Sadiqul Alam Saimon","Independent synthetic mobility test orchestrator.","../","projects/mobility-demo.html")+"<body>"+header("../")+f"""<main class="wrap case-page" id="main"><a class="back-link" href="../#mobility-demo">← Portfolio</a><div class="case-hero"><p class="eyebrow">Independent project · Automation</p><h1>Mobility QA Orchestrator</h1><p class="case-lead">A runnable, fictional mobility platform for ticket-driven planning and independent HTTP/SQLite verification.</p></div><div class="case-layout"><div><section class="case-section"><h2>Executed results</h2><div class="case-metrics"><div><strong>16/16</strong><span>Clean scenarios passed</span></div><div><strong>7</strong><span>Deliberate faults caught</span></div><div><strong>16/16</strong><span>Local Ollama plan passed</span></div></div></section><section class="case-section"><h2>Coverage</h2><ul><li>Tenant isolation and authorization</li><li>Ride state transitions and simulated billing</li><li>Tool results checked against independent database state</li><li>Intentional mutations and release gate</li></ul><p>All data is synthetic; no employer systems or source code.</p></section></div><aside class="evidence-panel"><h2>Run &amp; verify</h2><div class="evidence-buttons">{link("Runnable source",EVID+"/tree/main/mobility-orchestrator","evidence-button")}{link("Executed reports",EVID+"/tree/main/mobility-orchestrator/evidence","evidence-button")}{link("CI results",EVID+"/actions/runs/52974175092","evidence-button")}{link("Related OTORide evidence",EVID+"/tree/main/case-studies/otoride","evidence-button")}</div></aside></div></main>"""+footer("../")+"</body></html>"
(out/"mobility-demo.html").write_text(mob,encoding="utf-8")
