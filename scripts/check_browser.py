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
                for route in ("/","/roles/","/qa-leadership/","/manual-qa/","/project-management/","/product-management/","/technical-support/","/automation/","/engineering/","/research/","/certifications/","/projects/document-intelligence-qa.html","/projects/locator-recovery-qa.html","/projects/support-ops-quality-lab.html","/engineering/lab-evidence/document-intelligence-qa/","/engineering/lab-evidence/locator-recovery-qa/","/engineering/lab-evidence/support-ops-quality-lab/","/projects/ai-reliability-lab.html","/projects/mobility-demo.html","/projects/agentic-lab.html","/engineering/lab-evidence/reliability-expanded/","/engineering/lab-evidence/agentic-expanded/","/engineering/lab-evidence/mobility-expanded/","/evidence/","/engineering/lab-evidence/model-holdout/","/projects/meeting-notes-quality-lab.html","/engineering/lab-evidence/meeting-notes-quality-lab/","/automation/reports/native-full-initial/","/roles/work-samples/product-discovery/","/roles/work-samples/delivery-planning/output/","/projects/secure-saas-quality-gate.html","/engineering/lab-evidence/secure-saas-quality-gate/","/automation/reports/walker-retest/","/projects/microservice-quality-lab.html","/engineering/lab-evidence/microservice-quality-lab/","/roles/work-samples/manual-qa/","/automation/reports/race-regression/","/automation/reports/post-fix-hosted/","/roles/work-samples/support-incident/","/projects/answer-quality-evaluation.html","/engineering/lab-evidence/answer-quality-evaluation/","/engineering/lab-evidence/microservice-quality-lab/deployment-local-bridge/","/automation/reports/native-full-aosp/","/automation/reports/maestro-full-native/","/engineering/lab-evidence/microservice-quality-lab/hosted-compose-full/","/engineering/lab-evidence/microservice-quality-lab/hosted-kind-full/","/roles/work-samples/quality-release-decision/"):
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
                page.goto(base+"/certifications/")
                page.locator(".cert-preview").first.click()
                assert page.locator("#certificate-dialog").is_visible()
                image=page.locator("#certificate-full-image")
                image.wait_for(state="visible")
                page.wait_for_function("document.querySelector('#certificate-full-image').naturalWidth > 0")
                assert image.evaluate("e => getComputedStyle(e).objectFit") in ("contain","scale-down","fill")
                page.keyboard.press("Escape")
                assert not page.locator("#certificate-dialog").is_visible()
                results.append({"viewport":width,"check":"full-page certificate and keyboard dismiss","status":"PASS"})
                page.close()
            browser.close()
    finally: http.shutdown();http.server_close()
    print(json.dumps({"scope":"local actual Chromium responsive navigation smoke","case_count":len(results),"passed":len(results),"cases":results},indent=2))
if __name__=="__main__":main()
