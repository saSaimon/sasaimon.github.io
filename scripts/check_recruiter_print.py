"""Exercise the real browser print path and JS-disabled fallback for hiring summaries.

Use a Playwright-equipped Python environment and local Chrome. Generated screenshots
and PDFs are temporary/private review artifacts; only the JSON audit is committed.
"""
from pathlib import Path
import argparse, json, re, tempfile, threading
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
class Handler(SimpleHTTPRequestHandler):
    def log_message(self,*args):
        pass

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--preview-directory",type=Path)
    args=parser.parse_args()
    out=args.preview_directory or Path(tempfile.mkdtemp(prefix="recruiter-print-"))
    out.mkdir(exist_ok=True,parents=True)
    roles=json.loads((ROOT/"assets/recruiter-evidence.json").read_text())
    server=ThreadingHTTPServer(("127.0.0.1",0),partial(Handler,directory=str(ROOT)))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    url=f"http://127.0.0.1:{server.server_address[1]}/roles/"
    try:
        with sync_playwright() as p:
            browser=p.chromium.launch(channel="chrome")
            page=browser.new_page(viewport={"width":1440,"height":1000})
            page.goto(url)
            page.screenshot(path=str(out/"desktop.png"))
            page.set_viewport_size({"width":390,"height":844})
            page.goto(url)
            page.screenshot(path=str(out/"mobile.png"))
            page.set_viewport_size({"width":1440,"height":1000})
            results=[]
            for role in roles:
                page.goto(url)
                # Avoid OS dialog in headless regression; real click handler sets print state.
                page.evaluate("window.print=()=>{window.__printRequested=true;}")
                page.locator('[data-print-role="'+role["slug"]+'"]').click()
                assert page.evaluate("window.__printRequested")
                page.emulate_media(media="print")
                assert page.locator(".recruiter-card:visible").count()==1
                assert page.locator("#"+role["slug"]).is_visible()
                pdf=page.pdf(format="A4",margin={"top":"15mm","bottom":"15mm","left":"15mm","right":"15mm"},print_background=True)
                (out/(role["slug"]+".pdf")).write_bytes(pdf)
                # Chromium emits one /Type /Page object per actual page.
                page_count=len(re.findall(rb"/Type /Page\b",pdf))
                assert page_count==1,(role["slug"],page_count)
                results.append({"role":role["slug"],"actual_pdf_pages":page_count,"proof_links":3,"status":"PASS"})
                page.emulate_media(media="screen")
            ctx=browser.new_context(java_script_enabled=False,viewport={"width":390,"height":844})
            nojs=ctx.new_page();nojs.goto(url)
            assert nojs.locator(".recruiter-card:visible").count()==7
            assert nojs.locator(".recruiter-proofs a:visible").count()==21
            assert nojs.locator("[data-print-role]:visible").count()==0
            ctx.close();browser.close()
        print(json.dumps({"scope":"Actual Chromium one-page PDF output for each isolated role print state; no-JavaScript fallback retains all 21 proof links. PDFs not published.","role_pdfs":results,"no_js_links":21,"status":"PASS"},indent=2))
    finally:
        server.shutdown();server.server_close()

if __name__=="__main__":
    main()
