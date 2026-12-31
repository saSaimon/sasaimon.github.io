import {chromium} from 'playwright';import {pathToFileURL} from 'node:url';import path from 'node:path';import fs from 'node:fs';import assert from 'node:assert/strict';
const root=process.cwd(),out=path.join(root,'output'),file=path.join(out,'index.html');
const browser=await chromium.launch({headless:true,channel:process.platform==='darwin'&&fs.existsSync('/Applications/Google Chrome.app')?'chrome':undefined});
const evidence={scope:'Actual Chromium dashboard UI smoke, independent illustrative scheduling artifacts',checks:[]};
try{
 const page=await browser.newPage({viewport:{width:1440,height:1000}}),errors=[];page.on('pageerror',e=>errors.push(e.message));
 await page.goto(pathToFileURL(file).href);
 const check=async(name,fn)=>{await fn();evidence.checks.push({name,result:'PASS'});};
 await check('Baseline forecast and backlog rendered',async()=>{assert.match(await page.locator('#cards').innerText(),/2027-03-12/);assert.equal(await page.locator('#backlog tr').count(),28);});
 await check('No authorization and readiness status',async()=>{assert.match(await page.locator('main').innerText(),/Not authorized for release/);assert.equal(await page.locator('#readiness tr').count(),7);assert.match(await page.locator('#readiness').innerText(),/NOT VERIFIED/);});
 await check('Change scenario forecast updates calculated cards and backlog',async()=>{await page.locator('#change').click();assert.match(await page.locator('#cards').innerText(),/2027-03-24/);assert.match(await page.locator('#cards').innerText(),/\+8 late/);assert.equal(await page.locator('#backlog tr').count(),32);assert.equal(await page.locator('#change').getAttribute('aria-pressed'),'true');});
 await check('Change role overage appears in S2 capacity detail',async()=>{await page.locator('#capacity-filter').selectOption('S2');const row=page.locator('#capacity tr').filter({hasText:'Backend Engineer'});assert.match(await row.innerText(),/S2\s+Backend Engineer\s+8\s+12/);assert.equal(await page.locator('#capacity tr').count(),8);});
 await check('Backlog filters work together',async()=>{await page.locator('#search').fill('retention');assert.equal(await page.locator('#backlog tr').count(),5);await page.locator('#sprint-filter').selectOption('S2');assert.equal(await page.locator('#backlog tr').count(),4);await page.locator('#search').fill('');await page.locator('#sprint-filter').selectOption('all');});
 await page.screenshot({path:path.join(out,'dashboard-change-preview.png'),fullPage:false});
 await check('Return to baseline is deterministic',async()=>{await page.locator('#baseline').click();assert.equal(await page.locator('#backlog tr').count(),28);assert.match(await page.locator('#cards').innerText(),/2027-03-12/);});
 await check('All linked downloadable artifacts exist',async()=>{for(const href of await page.locator('footer a').evaluateAll(links=>links.map(x=>x.getAttribute('href')))){assert.ok(fs.existsSync(path.resolve(out,href)),href);}});
 await page.screenshot({path:path.join(out,'dashboard-baseline-preview.png'),fullPage:false});
 await check('Narrow viewport has no page-level horizontal overflow or script errors',async()=>{await page.setViewportSize({width:390,height:844});assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth+1));assert.deepEqual(errors,[]);});
 await page.screenshot({path:path.join(out,'dashboard-mobile-preview.png'),fullPage:false});
}finally{await browser.close();}
evidence.passed=evidence.checks.length;evidence.failed=0;fs.writeFileSync(path.join(out,'dashboard-ui-smoke.json'),JSON.stringify(evidence,null,2)+'\n');console.log(JSON.stringify(evidence,null,2));
