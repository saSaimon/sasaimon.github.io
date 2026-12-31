"""Assistant-assisted browser observations against a fresh synthetic local OrderFlow service.
Not human-executed employer testing. No remote or production targets; no app code changes.
"""
import argparse
import asyncio
import csv
import json
import re
import socket
import subprocess
import sys
import tempfile
import time
from datetime import datetime,timezone
from pathlib import Path
from playwright.async_api import async_playwright,expect
from cases import CASES

HERE=Path(__file__).resolve().parent
CASE={c["id"]:c for c in CASES}
class ObservationFailure(AssertionError):pass

async def wait_rows(page,ids):
    await expect(page.get_by_test_id("order-row")).to_have_count(len(ids))
    actual=await page.get_by_test_id("order-row").evaluate_all("(rows)=>rows.map(r=>r.dataset.orderId)")
    if set(actual)!=set(ids):raise ObservationFailure(f"Expected IDs {ids}; observed {actual}")
async def rows(page):
    return await page.get_by_test_id("order-row").evaluate_all("(rows)=>rows.map(r=>({id:r.dataset.orderId,status:r.querySelector('[data-testid=order-status]').textContent,customer:r.querySelector('[data-testid=order-customer]').textContent,total:r.querySelector('[data-testid=order-total]').textContent}))")
async def login(page,base,account):
    await page.goto(base);await page.get_by_test_id("account").select_option(account);await page.get_by_test_id("login").click()
    await expect(page.get_by_test_id("identity")).to_contain_text(account)
    await expect(page.get_by_test_id("page-label")).to_contain_text("Page 1")
async def select_filter(page,status="all",search=""):
    await page.get_by_test_id("order-filter").select_option(status)
    await page.get_by_test_id("order-search").fill(search)
    await page.get_by_test_id("apply-filter").click()
async def api(page,base,account,path,method="GET",data=None,key=None):
    headers={}
    if account is not None:headers["Authorization"]="Bearer "+account
    if key:headers["Idempotency-Key"]=key
    r=await page.request.fetch(base+path,method=method,headers=headers,data=data)
    return r.status,await r.json()
async def count(page,base,account):
    code,b=await api(page,base,account,"/api/orders?limit=1");assert code==200
    return b["total"]
async def fixture(page,base,account,customer):
    code,b=await api(page,base,account,"/api/orders","POST",{"sku":"MUG","quantity":2,"customer":customer},customer)
    assert code==201;return b["id"]
async def native_create(page,sku,qty,customer):
    await page.get_by_test_id("product").select_option(sku);await page.get_by_test_id("quantity").fill(str(qty))
    await page.get_by_test_id("customer").fill(customer);await page.get_by_test_id("create-order").click()
    await expect(page.get_by_test_id("message")).to_contain_text("Order created:")
    return (await page.get_by_test_id("message").inner_text()).split(": ",1)[1]

async def exercise(id,page,base,out):
    if id=="MQ-001":
        await page.goto(base);await expect(page.get_by_test_id("login")).to_be_visible();await expect(page.locator("#workspace")).to_be_hidden()
        return {"login_visible":True,"workspace_hidden":True}
    if id=="MQ-002":
        await login(page,base,"alpha-manager");await wait_rows(page,["ORD-A-1002","ORD-A-1001"])
        return {"identity":await page.get_by_test_id("identity").inner_text(),"rows":await rows(page)}
    if id=="MQ-003":
        await login(page,base,"alpha-manager");await page.get_by_test_id("logout").click()
        await page.get_by_test_id("account").select_option("beta-manager");await page.get_by_test_id("login").click()
        await expect(page.locator('[data-order-id="ORD-B-1001"]')).to_be_visible()
        observed=await rows(page);assert all(x["id"].startswith("ORD-B-") for x in observed)
        return {"identity":await page.get_by_test_id("identity").inner_text(),"rows":observed}
    if id=="MQ-005":
        r1=await api(page,base,None,"/api/orders");r2=await api(page,base,"invalid","/api/orders")
        assert r1[0]==r2[0]==401
        return {"missing":r1,"invalid":r2}
    if id=="MQ-006":
        await login(page,base,"alpha-viewer");await expect(page.get_by_test_id("create-form")).to_be_hidden()
        await expect(page.get_by_test_id("cancel-order")).to_have_count(0)
        return {"create_hidden":True,"cancel_controls":0,"read_rows":await rows(page)}
    if id=="MQ-007":
        before=await count(page,base,"alpha-manager")
        code,error=await api(page,base,"alpha-viewer","/api/orders","POST",{"sku":"LAMP","quantity":1,"customer":"Denied viewer"},"manual-qa-deny")
        after=await count(page,base,"alpha-manager");assert code==403 and before==after
        return {"status":code,"before":before,"after":after,"error":error}
    if id=="MQ-008":
        code,error=await api(page,base,"alpha-viewer","/api/orders/ORD-A-1002/cancel","POST",{"confirmed":True})
        _,b=await api(page,base,"alpha-manager","/api/orders/ORD-A-1002")
        assert code==403 and b["status"]=="processing"
        return {"status":code,"actual_order_status":b["status"]}
    if id=="MQ-009":
        c,b=await api(page,base,"alpha-manager","/api/orders/ORD-B-1001");assert c==404
        return {"status":c,"body":b}
    if id=="MQ-010":
        c,b=await api(page,base,"beta-manager","/api/orders/ORD-A-1002/events");assert c==404
        return {"status":c,"body":b}
    if id=="MQ-011":
        c,b=await api(page,base,"alpha-manager","/api/orders/ORD-B-1001/cancel","POST",{"confirmed":True})
        _,actual=await api(page,base,"beta-manager","/api/orders/ORD-B-1001");assert c==404 and actual["status"]=="processing"
        return {"status":c,"actual_beta_status":actual["status"]}
    if id=="MQ-012":
        await login(page,base,"beta-manager");await select_filter(page,search="ORD-A-1001")
        await expect(page.get_by_test_id("empty-state")).to_be_visible();assert not await rows(page)
        return {"empty_state":True,"rows":[]}
    if id in ("MQ-013","MQ-014","MQ-015"):
        account,sku,qty,customer,total={
          "MQ-013":("alpha-manager","LAMP",1,"Manual QA min",2500),
          "MQ-014":("beta-manager","CABLE",10,"Manual QA max",8000),
          "MQ-015":("alpha-manager","MUG",2,"  Trimmed customer  ",3000)}[id]
        await login(page,base,account);oid=await native_create(page,sku,qty,customer)
        await expect(page.locator(f'[data-order-id="{oid}"]')).to_be_visible()
        code,b=await api(page,base,account,"/api/orders/"+oid);assert code==200 and b["total_cents"]==total and b["customer"]==customer.strip() and b["quantity"]==qty
        _,events=await api(page,base,account,"/api/orders/"+oid+"/events");assert [x["event"] for x in events["items"]]==["created"]
        return {"id":oid,"stored":b,"events":events["items"]}
    if id in ("MQ-016","MQ-017","MQ-019"):
        await login(page,base,"alpha-manager");before=await count(page,base,"alpha-manager")
        qty,customer={"MQ-016":(0,"Invalid quantity"),"MQ-017":(11,"Invalid quantity"),"MQ-019":(1,"")}[id]
        await page.get_by_test_id("quantity").fill(str(qty));await page.get_by_test_id("customer").fill(customer)
        await page.get_by_test_id("create-order").click();await expect(page.get_by_test_id("message")).to_contain_text("Valid product")
        after=await count(page,base,"alpha-manager");assert before==after
        return {"message":await page.get_by_test_id("message").inner_text(),"before":before,"after":after}
    if id in ("MQ-024","MQ-025"):
        oid=await fixture(page,base,"alpha-manager",id+" fixture")
        await login(page,base,"alpha-manager")
        await page.locator(f'[data-order-id="{oid}"]').get_by_test_id("cancel-order").click()
        await expect(page.get_by_test_id("confirm-cancel")).to_be_visible()
        await page.get_by_test_id("dismiss-cancel" if id=="MQ-024" else "confirm-cancel").click()
        status="processing" if id=="MQ-024" else "cancelled"
        await expect(page.locator(f'[data-order-id="{oid}"]').get_by_test_id("order-status")).to_have_text(status)
        _,e=await api(page,base,"alpha-manager","/api/orders/"+oid+"/events");e=[x["event"] for x in e["items"]]
        assert e==(["created"] if id=="MQ-024" else ["created","cancelled"])
        return {"id":oid,"status":status,"events":e}
    if id=="MQ-026":
        await login(page,base,"alpha-manager");await select_filter(page,search="ORD-A-1001")
        row=page.locator('[data-order-id="ORD-A-1001"]');await expect(row).to_be_visible();await expect(row.get_by_test_id("cancel-order")).to_have_count(0)
        c,b=await api(page,base,"alpha-manager","/api/orders/ORD-A-1001/cancel","POST",{"confirmed":True});assert c==409
        return {"status":c,"cancel_control":0,"body":b}
    if id=="MQ-029":
        await login(page,base,"alpha-manager");await select_filter(page,"processing")
        await expect(page.get_by_test_id("order-row").first.get_by_test_id("order-status")).to_have_text("processing")
        observed=await rows(page);assert observed and all(x["status"]=="processing" for x in observed)
        return {"rows":observed}
    if id=="MQ-030":
        await login(page,base,"alpha-manager");await select_filter(page,search="no-such-manual-observation")
        await expect(page.get_by_test_id("empty-state")).to_be_visible();assert not await rows(page)
        return {"empty_state":True,"rows":[]}
    if id=="MQ-032":
        for n in range(6):await fixture(page,base,"alpha-manager",f"Pagination fixture {n}")
        await login(page,base,"alpha-manager");first=[x["id"] for x in await rows(page)];assert len(first)==5
        await page.get_by_test_id("next-page").click();await expect(page.get_by_test_id("page-label")).to_contain_text("Page 2")
        second=[x["id"] for x in await rows(page)];assert 1<=len(second)<=5 and not set(first)&set(second)
        await page.get_by_test_id("previous-page").click();await expect(page.get_by_test_id("page-label")).to_contain_text("Page 1")
        assert first==[x["id"] for x in await rows(page)]
        return {"page1":first,"page2":second,"previous_page_stable":True}
    if id in ("MQ-034","MQ-035"):
        held=asyncio.Event();release=asyncio.Event();completed=asyncio.Event();trace=[]
        async def delay(route):
            req=route.request
            matches=(req.headers.get("authorization")=="Bearer alpha-manager" if id=="MQ-034" else "status=processing" in req.url)
            if matches and not held.is_set():
                response=await route.fetch()
                trace.append({"event":"held real local response","status":response.status,"path":req.url.split(base)[-1],"tenant_token":req.headers.get("authorization","").removeprefix("Bearer ")})
                held.set()
                await release.wait()
                await route.fulfill(response=response);trace.append({"event":"released earlier response"});completed.set()
            else:await route.continue_()
        await page.route("**/api/orders?*",delay)
        try:
            if id=="MQ-034":
                await page.goto(base);await page.get_by_test_id("account").select_option("alpha-manager")
                await page.get_by_test_id("login").click();await asyncio.wait_for(held.wait(),5)
                await page.get_by_test_id("logout").click();await page.get_by_test_id("account").select_option("beta-manager");await page.get_by_test_id("login").click()
                await expect(page.locator('[data-order-id="ORD-B-1001"]')).to_be_visible()
                before=await rows(page);identity=await page.get_by_test_id("identity").inner_text()
            else:
                await login(page,base,"alpha-manager");await select_filter(page,"processing");await asyncio.wait_for(held.wait(),5)
                await select_filter(page,"shipped");await expect(page.locator('[data-order-id="ORD-A-1001"]')).to_be_visible()
                before=await rows(page);identity=await page.get_by_test_id("order-filter").input_value()
            await page.screenshot(path=out/(id+"-before-release.png"),full_page=True)
            release.set();await asyncio.wait_for(completed.wait(),5)
            # Wait for browser to apply delivered response. Snapshot actual UI, not server source.
            await page.wait_for_timeout(600);after=await rows(page)
            await page.screenshot(path=out/(id+"-after-release.png"),full_page=True)
            bad=any(x["id"].startswith("ORD-A-") for x in after) if id=="MQ-034" else any(x["status"]!="shipped" for x in after)
            current=await (page.get_by_test_id("identity").inner_text() if id=="MQ-034" else page.get_by_test_id("order-filter").input_value())
            result={"before_release":before,"after_release":after,"identity_or_filter_before":identity,"identity_or_filter_after":current,"controlled_network_trace":trace,"observed_defect":bad}
            if id=="MQ-034" and bad:
                foreign=next(x["id"] for x in after if x["id"].startswith("ORD-A-"))
                result["independent_beta_read_of_foreign_order"]=await api(page,base,"beta-manager","/api/orders/"+foreign)
                assert result["independent_beta_read_of_foreign_order"][0]==404
            return result
        finally:release.set();await page.unroute("**/api/orders?*",delay)
    if id=="MQ-036":
        await login(page,base,"alpha-manager")
        async def fail(route):await route.fulfill(status=503,content_type="application/json",body='{"error":"Synthetic transient service unavailable"}')
        await page.route("**/api/orders?*",fail);await select_filter(page,"processing")
        await expect(page.get_by_test_id("message")).to_contain_text("Synthetic transient service unavailable")
        error=await page.get_by_test_id("message").inner_text();await page.unroute("**/api/orders?*",fail)
        await select_filter(page,"shipped");await expect(page.locator('[data-order-id="ORD-A-1001"]')).to_be_visible()
        observed=await rows(page);assert observed and all(x["status"]=="shipped" for x in observed)
        return {"controlled_failure":error,"rows_after_retry":observed,"message_after_retry":await page.get_by_test_id("message").inner_text()}
    if id=="MQ-038":
        await page.goto(base);await page.keyboard.press("Tab")
        focused=await page.evaluate("document.activeElement.dataset.testid")
        await page.keyboard.press("Tab");second=await page.evaluate("document.activeElement.dataset.testid")
        assert focused=="account" and second=="login"
        await page.keyboard.press("Enter");await expect(page.get_by_test_id("identity")).to_contain_text("alpha-manager")
        return {"tab_order":[focused,second],"identity":await page.get_by_test_id("identity").inner_text()}
    if id=="MQ-039":
        await login(page,base,"alpha-manager")
        labels={}
        for label,role in (("Product","combobox"),("Quantity","spinbutton"),("Customer","textbox"),("Status","combobox"),("Search","searchbox")):
            locator=page.get_by_role(role,name=label,exact=True);await expect(locator).to_be_visible();labels[label]=await locator.count()
        labels["aria_snapshot"]=await page.locator("body").aria_snapshot()
        (out/"MQ-039-accessible-tree.txt").write_text(labels["aria_snapshot"])
        return labels
    if id=="MQ-040":
        await page.set_viewport_size({"width":390,"height":844});await login(page,base,"alpha-manager")
        widths=await page.evaluate("() => ({screen:innerWidth,document:document.documentElement.scrollWidth,table:document.querySelector('.table-wrap').scrollWidth,tableViewport:document.querySelector('.table-wrap').clientWidth})")
        assert widths["document"]<=widths["screen"] and widths["table"]>widths["tableViewport"]
        return widths
    if id=="MQ-041":
        await login(page,base,"alpha-manager");await page.get_by_test_id("quantity").fill("0");await page.get_by_test_id("customer").fill("live status fixture")
        await page.get_by_test_id("create-order").click();status=page.get_by_role("status");await expect(status).to_contain_text("Valid product")
        return {"role":"status","live":await status.get_attribute("aria-live"),"message":await status.inner_text()}
    raise ValueError(id)

SELECTED=["MQ-001","MQ-002","MQ-003","MQ-005","MQ-006","MQ-007","MQ-008","MQ-009","MQ-010","MQ-011","MQ-012","MQ-013","MQ-014","MQ-015","MQ-016","MQ-017","MQ-019","MQ-024","MQ-025","MQ-026","MQ-029","MQ-030","MQ-032","MQ-034","MQ-035","MQ-036","MQ-038","MQ-039","MQ-040","MQ-041"]

async def run(source,out,chrome):
    with tempfile.TemporaryDirectory(prefix="manual-qa-orderflow-") as temp:
        with socket.socket() as sock:sock.bind(("127.0.0.1",0));port=sock.getsockname()[1]
        base=f"http://127.0.0.1:{port}"
        process=subprocess.Popen([sys.executable,str(source/"app/server.py"),"--port",str(port),"--db",str(Path(temp)/"synthetic.sqlite"),"--quiet"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        results=[]
        try:
            async with async_playwright() as p:
                browser=await p.chromium.launch(headless=True,executable_path=chrome)
                try:
                    for _ in range(100):
                        try:
                            context=await browser.new_context();response=await context.request.get(base+"/health",timeout=300)
                            await context.close()
                            if response.ok:break
                        except Exception:await asyncio.sleep(.05)
                    else:raise RuntimeError("Local synthetic backend unavailable")
                    for id in SELECTED:
                        context=await browser.new_context(viewport={"width":1280,"height":900})
                        page=await context.new_page();page.set_default_timeout(5000)
                        r={"id":id,"method":"assistant-assisted actual browser/API observation","expected":CASE[id]["expected"],"evidence":[]}
                        try:
                            actual=await exercise(id,page,base,out);r["actual"]=actual
                            r["verdict"]="FAIL" if actual.get("observed_defect") else "PASS"
                            if actual.get("observed_defect"):r["classification"]="confirmed synthetic product behavior under controlled response delay"
                            if id in ("MQ-034","MQ-035"):r["evidence"]=[id+"-before-release.png",id+"-after-release.png"]
                            elif id=="MQ-039":r["evidence"]=["MQ-039-accessible-tree.txt"]
                            elif id in ("MQ-002","MQ-003","MQ-006","MQ-013","MQ-019","MQ-025","MQ-030","MQ-040","MQ-041"):
                                path=id+".png";await page.screenshot(path=out/path,full_page=True);r["evidence"]=[path]
                        except Exception as exc:
                            r.update(verdict="BLOCKED",actual={"error":str(exc),"error_type":type(exc).__name__})
                            try:path=id+"-diagnostic.png";await page.screenshot(path=out/path,full_page=True);r["evidence"]=[path]
                            except Exception:pass
                        finally:await context.close()
                        results.append(r);print(id,r["verdict"],flush=True)
                finally:await browser.close()
        finally:process.terminate();process.wait(timeout=5)
    all_rows=[next((r for r in results if r["id"]==c["id"]),{"id":c["id"],"method":"not executed","expected":c["expected"],"verdict":"NOT_RUN","actual":None,"evidence":[]}) for c in CASES]
    report={"timestamp_utc":datetime.now(timezone.utc).isoformat(),"scope":"Independent fictional OrderFlow app, fresh synthetic DB, assistant-assisted browser/API observations; no human-authored employer work",
            "source_commit":subprocess.check_output(["git","-C",str(source),"rev-parse","HEAD"],text=True).strip(),
            "browser":"Chromium headless local dedicated context","designed":len(CASES),"attempted":len(results),
            "passed":sum(r["verdict"]=="PASS" for r in results),"failed":sum(r["verdict"]=="FAIL" for r in results),"blocked":sum(r["verdict"]=="BLOCKED" for r in results),
            "not_run":len(CASES)-len(results),"cases":all_rows}
    (out/"observations.json").write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n")
    print(json.dumps({k:v for k,v in report.items() if k!="cases"},indent=2))
def main():
    p=argparse.ArgumentParser();p.add_argument("--source",type=Path,default=HERE.parent/"orderflow-quality-platform")
    p.add_argument("--output",type=Path,default=HERE/"evidence");p.add_argument("--chrome",default="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
    args=p.parse_args();args.output.mkdir(parents=True,exist_ok=True)
    asyncio.run(run(args.source.resolve(),args.output.resolve(),args.chrome))
if __name__=="__main__":main()
