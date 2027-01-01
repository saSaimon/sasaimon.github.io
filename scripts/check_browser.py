"""Browser smoke checks for the published portfolio, using a loopback server."""
import argparse
import json
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
class Handler(SimpleHTTPRequestHandler):
    def log_message(self, *args): pass

def main():
    parser=argparse.ArgumentParser(); parser.add_argument("--channel",default="chrome"); args=parser.parse_args()
    http=ThreadingHTTPServer(("127.0.0.1",0),partial(Handler,directory=str(ROOT)))
    threading.Thread(target=http.serve_forever,daemon=True).start()
    base=f"http://127.0.0.1:{http.server_address[1]}"
    results=[]
    try:
        with sync_playwright() as p:
            browser=p.chromium.launch(channel=args.channel or None)
            for width in (320,390,1440):
                page=browser.new_page(viewport={"width":width,"height":900})
                for route in ("/","/roles/","/qa-leadership/","/manual-qa/","/project-management/","/product-management/","/technical-support/","/automation/","/engineering/","/research/","/certifications/","/projects/document-intelligence-qa.html","/projects/locator-recovery-qa.html","/projects/support-ops-quality-lab.html","/engineering/lab-evidence/document-intelligence-qa/","/engineering/lab-evidence/locator-recovery-qa/","/engineering/lab-evidence/support-ops-quality-lab/","/projects/ai-reliability-lab.html","/projects/mobility-demo.html","/projects/agentic-lab.html","/engineering/lab-evidence/reliability-expanded/","/engineering/lab-evidence/agentic-expanded/","/engineering/lab-evidence/mobility-expanded/","/evidence/","/engineering/lab-evidence/model-holdout/","/projects/meeting-notes-quality-lab.html","/engineering/lab-evidence/meeting-notes-quality-lab/","/automation/reports/native-full-initial/","/roles/work-samples/product-discovery/","/roles/work-samples/delivery-planning/output/","/projects/secure-saas-quality-gate.html","/engineering/lab-evidence/secure-saas-quality-gate/","/automation/reports/walker-retest/","/projects/microservice-quality-lab.html","/engineering/lab-evidence/microservice-quality-lab/","/roles/work-samples/manual-qa/","/automation/reports/race-regression/","/automation/reports/post-fix-hosted/","/roles/work-samples/support-incident/","/projects/answer-quality-evaluation.html","/engineering/lab-evidence/answer-quality-evaluation/","/engineering/lab-evidence/microservice-quality-lab/deployment-local-bridge/","/automation/reports/native-full-aosp/","/automation/reports/maestro-full-native/","/engineering/lab-evidence/microservice-quality-lab/hosted-compose-full/","/engineering/lab-evidence/microservice-quality-lab/hosted-kind-full/","/roles/work-samples/quality-release-decision/","/engineering/lab-evidence/microservice-quality-lab/hosted-compose-recovery/","/engineering/lab-evidence/microservice-quality-lab/hosted-kind-recovery/","/projects/volume-pagination-qa-lab.html","/projects/rag-retrieval-quality-lab.html","/engineering/lab-evidence/volume-pagination-qa-lab/","/engineering/lab-evidence/rag-retrieval-quality-lab/","/projects/scriptless.html","/projects/acceler8.html","/projects/flowstudio-no-code-quality-lab.html","/projects/training-marketplace-quality-lab.html","/engineering/lab-evidence/flowstudio-no-code-quality-lab/","/engineering/lab-evidence/training-marketplace-quality-lab/","/case-explorer/"):
                    errors=[]; page.on("pageerror",lambda exc:errors.append(str(exc)))
                    response=page.goto(base+route); assert response.status==200,route
                    assert page.locator("h1").count()==1,route
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"),(width,route,page.evaluate("document.documentElement.scrollWidth"))
                    assert not errors,(route,errors)
                    results.append({"viewport":width,"route":route,"status":"PASS"})
                page.goto(base+"/")
                page.locator("#experience").scroll_into_view_if_needed()
                page.evaluate("document.querySelector('#experience').scrollIntoView({block:'start',behavior:'instant'})")
                page.wait_for_function("document.querySelector('nav a[aria-current=location]')?.hash === '#experience'")
                results.append({"viewport":width,"check":"scroll-driven experience navigation","status":"PASS"})
                page.goto(base+"/roles/")
                page.locator('a[href="../project-management/"]').first.click()
                assert page.url.endswith("/project-management/")
                assert page.locator(".role-nav [aria-current=page]").count()==1
                results.append({"viewport":width,"check":"role navigation and active tab","status":"PASS"})
                page.goto(base+"/")
                full=page.locator(".project-card").count(); expected=len(json.loads((ROOT/"assets/project-index.json").read_text()))+2+sum("implemented" in v for v in json.loads((ROOT/"assets/engineering.json").read_text())["labs"]);assert full==expected,full
                page.locator("#search").fill("locator recovery qa")
                assert page.locator(".project-card:visible").count()==1
                assert page.locator("#locator-recovery-qa").is_visible()
                page.locator("#search").fill("no-match-z99")
                assert page.locator("#no-results").is_visible()
                page.locator("#reset").click()
                assert page.locator(".project-card:visible").count()==full
                page.locator("#filter").select_option("Delivery")
                assert page.locator("#support-ops-quality-lab").is_visible()
                assert not page.locator("#locator-recovery-qa").is_visible()
                results.append({"viewport":width,"check":"project search, empty state, reset and delivery filter","status":"PASS"})
                page.goto(base+"/evidence/")
                total=page.locator(".evidence-row").count();assert total==len(json.loads((ROOT/"assets/evidence-index.json").read_text()))
                page.locator("#evidence-search").fill("playwright typescript")
                assert page.locator(".evidence-row:visible").count()==2
                assert set(page.locator(".evidence-row:visible h3").all_inner_texts())=={"Playwright TypeScript","Training Marketplace Quality Lab"}
                page.locator("#evidence-group").select_option("Mobile automation")
                assert page.locator(".evidence-row:visible").count()==0 and page.locator("#evidence-empty").is_visible()
                page.locator("#evidence-reset").click()
                assert page.locator(".evidence-row:visible").count()==total and page.locator("#evidence-search").evaluate("e => e===document.activeElement")
                page.goto(base+"/evidence/?area=Mobile+automation")
                assert page.locator(".evidence-row:visible").count()==3
                assert page.locator("#evidence-group").input_value()=="Mobile automation"
                page.locator("#evidence-reset").click()
                page.locator("#evidence-status").select_option("Evaluated")
                assert page.locator(".evidence-row:visible").count()==1
                assert page.locator(".evidence-row:visible h3").inner_text()=="LLM Answer Quality Evaluator"
                results.append({"viewport":width,"check":"evidence filters, no results, reset, shareable area and judged-state","status":"PASS"})
                # Professional samples are demonstrably reconstructed and never treated as executed.
                professional=json.loads((ROOT/"assets/professional-case-samples.json").read_text())
                links=json.loads((ROOT/"assets/professional-related-evidence.json").read_text())
                for slug,sample in professional["case_studies"].items():
                    route="/projects/"+slug+".html";resp=page.goto(base+route);assert resp.status==200
                    nav=page.locator(".case-quick-proof")
                    assert nav.locator("a").count()==2
                    nav.locator("a[href='#runnable-proof']").focus();page.keyboard.press("Enter")
                    page.wait_for_function("location.hash==='#runnable-proof'")
                    nav.locator("a[href='#test-design']").focus();page.keyboard.press("Enter")
                    page.wait_for_function("location.hash==='#test-design'")
                    scope=page.locator("#test-design")
                    assert scope.count()==1 and "NOT RUN" in scope.inner_text()
                    assert scope.locator(".risk-example:visible").count()==3
                    assert scope.locator(".risk-more").count()==1
                    summary=scope.locator("summary");summary.focus();page.keyboard.press("Enter")
                    assert scope.locator(".risk-more").evaluate("e=>e.open")
                    actual=scope.locator(".risk-example:visible").evaluate_all("els=>els.map(e=>[e.dataset.designId,e.dataset.designStatus])")
                    assert len(actual)==len(sample["rows"]) and {x[0] for x in actual}=={r["id"] for r in sample["rows"]}
                    assert all(x[1]=="NOT RUN" for x in actual)
                    source=scope.locator(".risk-source a").get_attribute("href")
                    assert professional["source_commit"] in source and source.endswith(sample["source_path"])
                    proof=page.locator(".matched-proof a.case-link")
                    assert proof.count()==len(links[slug]) and proof.evaluate_all("els=>els.map(a=>a.getAttribute('href'))")==[x[1] for x in links[slug]]
                    assert "separate system" in page.locator(".matched-proof .eyebrow").inner_text().lower()
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
                    results.append({"viewport":width,"check":"public design evidence provenance, expansion and related proof "+slug,"status":"PASS"})
                page.goto(base+"/projects/turing.html")
                assert page.locator("#test-design,.matched-proof").count()==0
                assert page.get_by_role("heading",name="Evidence boundary").count()==1
                results.append({"viewport":width,"check":"Turing evidence boundary, no inferred tests","status":"PASS"})
                # Hiring guide: each role has three distinct proof links; keyboard jump and narrow layout.
                page.goto(base+"/roles/")
                recruiters=json.loads((ROOT/"assets/recruiter-evidence.json").read_text())
                assert page.locator(".recruiter-card").count()==len(recruiters)==7
                assert page.locator(".recruiter-shortcuts a").count()==7
                for role in recruiters:
                    card=page.locator("#"+role["slug"])
                    assert card.locator(".recruiter-proofs li a").count()==3
                    assert len(set(card.locator(".recruiter-proofs li a").evaluate_all("els=>els.map(a=>a.href)")))==3
                    jump=page.locator('.recruiter-shortcuts a[href="#'+role["slug"]+'"]')
                    jump.focus();page.keyboard.press("Enter")
                    page.wait_for_function("id=>location.hash==='#'+id",arg=role["slug"])
                    assert card.locator("h2").inner_text()==role["title"]
                    assert card.evaluate("e=>e.matches(':target')")
                    assert card.locator(".recruiter-card-actions a").get_attribute("href")==role["profile"]
                    assert card.locator("[data-print-role]").is_visible()
                    results.append({"viewport":width,"check":"hiring guide keyboard & proof "+role["slug"],"status":"PASS"})
                page.evaluate("window.print=()=>{window.__printRequested=true;}")
                for role in recruiters:
                    card=page.locator("#"+role["slug"]);card.locator("[data-print-role]").click()
                    assert page.evaluate("window.__printRequested&&document.body.classList.contains('print-role')")
                    page.emulate_media(media="print")
                    assert page.locator(".recruiter-card:visible").count()==1
                    assert card.is_visible() and card.locator(".recruiter-proofs li a").count()==3
                    assert page.locator(".recruiter-print-identity").is_visible()
                    assert all(x.startswith("https://sasaimon.github.io/") for x in card.locator(".recruiter-proofs li a").evaluate_all("els=>els.map(a=>a.dataset.printUrl)"))
                    page.emulate_media(media="screen")
                    page.evaluate("window.dispatchEvent(new Event('afterprint'));window.__printRequested=false")
                    assert page.locator(".recruiter-card:visible").count()==7
                    results.append({"viewport":width,"check":"single role print state and restore "+role["slug"],"status":"PASS"})
                page.goto(base+"/")
                assert page.get_by_role("link",name="Hiring? Start here").get_attribute("href")=="roles/"
                results.append({"viewport":width,"check":"homepage hiring overview CTA","status":"PASS"})
                page.goto(base+"/certifications/")
                previews=page.locator(".cert-preview");assert previews.count()==len(json.loads((ROOT/"assets/academic.json").read_text())["certificates"])
                for i in range(previews.count()):
                    a=previews.nth(i);url=a.evaluate("e=>e.href");name=a.get_attribute("aria-label")
                    a.click()
                    assert page.locator("#certificate-dialog").is_visible()
                    image=page.locator("#certificate-full-image")
                    image.wait_for(state="visible")
                    page.wait_for_function("url=>{const e=document.querySelector('#certificate-full-image');return e.complete&&e.naturalWidth>0&&e.naturalHeight>0&&e.src===url}",arg=url)
                    geometry=image.evaluate("""e=>{const r=e.getBoundingClientRect(),d=document.querySelector('#certificate-dialog').getBoundingClientRect();return {width:e.naturalWidth,height:e.naturalHeight,fit:getComputedStyle(e).objectFit,insideHorizontal:r.left>=d.left-1&&r.right<=d.right+1,originalLink:document.querySelector('#certificate-open-original').href===e.src}}""")
                    assert geometry["fit"] in ("contain","scale-down") and geometry["insideHorizontal"] and geometry["originalLink"],(width,name,geometry)
                    page.keyboard.press("Escape")
                    assert not page.locator("#certificate-dialog").is_visible()
                    results.append({"viewport":width,"check":"full certificate "+name,"natural_width":geometry["width"],"natural_height":geometry["height"],"status":"PASS"})
                page.close()
            browser.close()
    finally: http.shutdown();http.server_close()
    print(json.dumps({"scope":"local actual Chromium responsive navigation smoke","case_count":len(results),"passed":len(results),"cases":results},indent=2))
if __name__=="__main__":main()
