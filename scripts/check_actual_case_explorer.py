"""Actual public catalogue browser integration, tested on loopback with real Chrome."""
import json,threading
from pathlib import Path
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import urlencode
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
class Handler(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
data=json.loads((ROOT/'case-explorer/manifest.json').read_text())['suites']
srv=ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=str(ROOT)))
threading.Thread(target=srv.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{srv.server_address[1]}/case-explorer/'
results=[]
try:
 with sync_playwright() as p:
  browser=p.chromium.launch(channel='chrome')
  for width in (320,390,1440):
   page=browser.new_page(viewport={'width':width,'height':900})
   for suite in data:
    actual=json.loads((ROOT/'case-explorer'/suite['file']).read_text())['cases']
    assert len(actual)==suite['expected_count']
    victim=actual[next((i for i,x in enumerate(actual) if 'FAIL' in x['verdict'].upper() or x['verdict']=='NOT RUN'),0)]
    url=base+'?'+urlencode({'suite':suite['id'],'case':victim['id']})
    response=page.goto(url);assert response.status==200
    card=page.locator('.case-card')
    card.wait_for(state='visible',timeout=20000)
    assert card.count()==1,(suite['id'],card.count())
    assert card.get_attribute('data-case-id')==victim['id']
    assert card.get_attribute('data-suite-id')==suite['id']
    assert card.locator('.badge').inner_text()==victim['verdict']
    assert card.locator('.field').count()==2 and card.locator('.field .value').nth(0).text_content()==victim['expected'] and card.locator('.field .value').nth(1).text_content()==victim['observed']
    assert card.locator('a[href^="https://github.com/saSaimon/"]').count()>=1
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'),(suite['id'],width)
    results.append({'suite':suite['id'],'case_id':victim['id'],'viewport':width,'actual_verdict':victim['verdict'],'status':'PASS'})
   page.close()
  browser.close()
finally:srv.shutdown();srv.server_close()
print(json.dumps({'scope':'Actual integrated case explorer loaded from real catalogue, deep-link and exact expected/observed/verdict verification on three viewports. These are site checks, not product test executions.','checks':len(results),'passed':len(results),'results':results},indent=2))
