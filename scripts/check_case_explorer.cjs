"use strict";
const assert=require("node:assert/strict"),http=require("node:http"),fs=require("node:fs"),path=require("node:path");
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||"playwright");
const cases=Array.from({length:30},(_,i)=>({id:"A-"+String(i+1).padStart(3,"0"),scenario:i===2?"Unique tenant sentinel <img src=x onerror=alert(1)>":"Synthetic browser case "+(i+1),category:i%2?"auth":"lifecycle",expected:"Expected tenant isolation",observed:i===2?"<script>window.injected=true</script> contained":"Recorded fixture outcome",verdict:i===2?"FAIL":"PASS",evidence:i===2?"https://example.test/case-003":"Actual synthetic observation"}));
const model={id:"eval",title:"Model evaluator",scope:"Frozen synthetic holdout, no human adjudication.",source_url:"https://github.com/example/eval",report_url:"https://example.test/eval",expected_count:3,cases:[{id:"E-001",scenario:"A false pass",category:"policy",expected:"FAIL",observed:"PASS",verdict:"FALSE PASS"},{id:"E-002",scenario:"Unresolved answer",expected:{label:"REVIEW"},observed:null,verdict:"REVIEW"},{id:"E-003",scenario:"Unsafe link test",expected:"reject",observed:"rejected",verdict:"CUSTOM LABEL",evidence:[{url:"javascript:alert(1)",label:"must not link"}]}]};
const fixture={suites:[{id:"browser",title:"Browser matrix",scope:"Fixture only",source_url:"https://github.com/example/browser",report_url:"https://example.test/report",expected_count:30,cases:[...cases,cases[0]]},model]};
const checks=[];
function check(name,truth){assert.ok(truth,name);checks.push({name,passed:true})}
async function main(){
 let manifestMode=false;const fetched=[];
 const server=http.createServer((req,res)=>{
   const u=new URL(req.url,"http://127.0.0.1");
   fetched.push(u.pathname);
   if(manifestMode&&u.pathname==="/manifest.json"){res.writeHead(200,{"Content-Type":"application/json"});return res.end(JSON.stringify({suites:fixture.suites.map(({cases,...s})=>({...s,file:"suites/"+s.id+".json"}))}))}
   if(manifestMode&&u.pathname.startsWith("/suites/")){const s=fixture.suites.find(s=>u.pathname==="/suites/"+s.id+".json");if(s){res.writeHead(200,{"Content-Type":"application/json"});return res.end(JSON.stringify({cases:s.cases}))}}
   if(u.pathname==="/cases.json"){res.writeHead(200,{"Content-Type":"application/json"});return res.end(JSON.stringify(fixture))}
   const filename=u.pathname==="/"?"index.html":u.pathname.slice(1);
   if(!["index.html","explorer.js","explorer.css"].includes(filename)){res.writeHead(404);return res.end()}
   res.writeHead(200,{"Content-Type":filename.endsWith(".js")?"text/javascript":filename.endsWith(".css")?"text/css":"text/html"});
   res.end(fs.readFileSync(path.join(__dirname,"..","case-explorer",filename)));
 });
 await new Promise(resolve=>server.listen(0,"127.0.0.1",resolve));
 const base="http://127.0.0.1:"+server.address().port+"/";
 let browser;
 try{
   browser=await chromium.launch({headless:true,...(process.env.CHROMIUM_EXECUTABLE?{executablePath:process.env.CHROMIUM_EXECUTABLE}:{})});
   const page=await browser.newPage({viewport:{width:1280,height:900}});
   const errors=[],dialogs=[];page.on("pageerror",e=>errors.push(e.message));page.on("dialog",async d=>{dialogs.push(d.message());await d.dismiss()});
   await page.goto(base);await page.locator(".case-card").first().waitFor();
   check("24 cards per initial page",await page.locator(".case-card").count()===24);
   check("Duplicate ID excluded and explicitly warned",(await page.locator("#stats").textContent()).includes("33 matching case records")&&(await page.locator("#stats").textContent()).includes("1 duplicate/invalid"));
   await page.locator("#next").click();check("Pagination remaining 9 records",await page.locator(".case-card").count()===9);
   await page.locator("#previous").click();check("Previous returns 24 records",await page.locator(".case-card").count()===24);
   await page.locator("#suite").selectOption("eval");check("Suite filter",await page.locator(".case-card").count()===3);
   check("Suite links and scope",await page.locator("#selected-suite").getByText("Frozen synthetic holdout, no human adjudication.").count()===1);
   await page.locator("#verdict").selectOption("FALSE PASS");check("Exact model label retained",await page.locator(".badge").textContent()==="FALSE PASS");
   await page.locator("#query").fill("does-not-exist");check("No results state",await page.locator(".case-card").count()===0 && await page.locator("#status").isVisible());
   await page.locator("#reset").click();await page.locator("#query").fill("tenant sentinel");check("Text search finds one exact case",await page.locator(".case-card").count()===1);
   check("Malicious scenario displayed as literal text",(await page.locator(".case-card h3").textContent()).includes("<img")&&await page.locator(".case-card img").count()===0);
   check("Malicious observed string displayed safely",(await page.locator(".field .value").last().textContent()).includes("<script>")&&!(await page.evaluate(()=>window.injected)));
   check("Case direct links include suite and exact ID",(await page.locator(".case-id a").getAttribute("href")).includes("suite=browser&case=A-003"));
   await page.locator(".case-id a").click();await page.locator(".case-card").first().waitFor();check("Deep ID exact filter and highlight",await page.locator(".case-card.highlight").count()===1&&await page.locator(".case-card").count()===1);
   await page.goto(base+"?suite=eval&case=E-002");await page.locator(".case-card").first().waitFor();check("Missing observed not fabricated",(await page.locator(".field .value").last().textContent()).includes("Not reported"));
   await page.goto(base+"?suite=eval&case=E-003");await page.locator(".case-card").first().waitFor();await page.locator("summary").click();check("Disallowed URL cannot become executable link",await page.locator('a[href^="javascript:"]').count()===0);
   await page.goto(base+"?suite=eval");await page.locator(".case-card").first().waitFor();check("Direct suite URL loads only proper suite",await page.locator(".case-card").count()===3);
   await page.setViewportSize({width:320,height:800});check("320px viewport has no page horizontal overflow",await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
   check("Responsive expected/observed stack",await page.locator(".pair").first().evaluate(e=>getComputedStyle(e).gridTemplateColumns.split(" ").length===1));
   check("Filter labels exist",await page.getByLabel("Test suite",{exact:true}).count()===1&&await page.getByLabel("Search cases",{exact:true}).count()===1&&await page.getByLabel("Verdict",{exact:true}).count()===1);
   await page.goto(base+"?suite=unknown");await page.locator("#status").getByText("Unknown suite in the requested URL.").waitFor();check("Invalid suite has visible error",await page.locator(".case-card").count()===0);
   await page.locator("#reset").click();check("Clear filters recovers unknown suite",await page.locator(".case-card").count()===24);
   manifestMode=true;fetched.length=0;
   await page.goto(base+"?suite=eval&case=E-001");await page.locator(".case-card").first().waitFor();check("Manifest deep case loads only selected suite",await page.locator(".case-card").count()===1&&fetched.includes("/manifest.json")&&fetched.includes("/suites/eval.json")&&!fetched.includes("/suites/browser.json")&&!fetched.includes("/cases.json"));
   await page.locator("#suite").selectOption("browser");await page.locator(".case-card").first().waitFor();check("Suite switch lazy-loads other suite",fetched.includes("/suites/browser.json")&&await page.locator(".case-card").count()===24);
   await page.locator("#reset").click();await page.locator(".case-card").first().waitFor();check("All-suites deliberate choice combines cached suite cases",(await page.locator("#stats").textContent()).includes("33 matching"));
   fetched.length=0;await page.goto(base);await page.locator(".case-card").first().waitFor();check("Manifest default only first suite",fetched.includes("/suites/browser.json")&&!fetched.includes("/suites/eval.json")&&!fetched.includes("/cases.json"));
   check("No browser exceptions/dialogs",errors.length===0&&dialogs.length===0);
   fs.writeFileSync(path.join(__dirname,"test-results.json"),JSON.stringify({synthetic_fixture:true,executed:checks.length,passed:checks.length,checks,environment:{browser:browser.version(),node:process.version},note:"UI tests only; not portfolio contract case results."},null,2)+"\n");
   console.log(checks.length+" UI checks passed");
 }finally{if(browser)await browser.close();await new Promise(resolve=>server.close(resolve))}
}
main().catch(e=>{console.error(e);process.exitCode=1});
