"use strict";
(() => {
  const $=id=>document.getElementById(id);
  const suiteSelect=$("suite"),queryInput=$("query"),verdictSelect=$("verdict"),cards=$("cases"),stat=$("stats"),status=$("status"),info=$("selected-suite"),pagination=$("pagination");
  const size=24; let suites=[], records=[], filtered=[], page=0, deep="", initial=true, issueCount=0, selectedCase="";
  let lazy=false, manifestSuites=[], loadingToken=0; const cache=new Map();
  function el(tag,txt,cls){const node=document.createElement(tag);if(txt!==undefined)node.textContent=txt;if(cls)node.className=cls;return node}
  function text(value){if(value===undefined||value===null||value==="")return "";if(typeof value==="string")return value;try{return JSON.stringify(value,null,2)}catch{return String(value)}}
  function url(value){
    if(typeof value!=="string"||!value.trim())return null;
    try{
      const v=new URL(value,location.href);
      if(v.protocol==="https:" || (v.protocol==="http:" && (v.hostname==="127.0.0.1"||v.hostname==="localhost")))return v.href;
    }catch{}
    return null;
  }
  function link(value,label){const href=url(value);if(!href)return null;const a=el("a",label);a.href=href;return a}
  function addLinks(node,suite,record){
    const div=el("div",undefined,"suite-links");
    const report=link(suite.report_url,"Actual execution report ↗"),source=link(suite.source_url,"Source / reproduction ↗");
    if(report)div.append(report);if(record?.source_url){const exact=link(record.source_url,"Exact test source ↗");if(exact)div.append(exact)}else if(source)div.append(source);const raw=link(suite.raw_report_url,"Raw result artifact ↗");if(raw)div.append(raw);if(record?.expected_source_url){const expected=link(record.expected_source_url,"Exact expected assertion source ↗");if(expected)div.append(expected)}if(div.childElementCount)node.append(div);
  }
  function classify(v){
    const normalized=v.trim().toUpperCase().replace(/[_-]+/g," ");
    if(["PASS","PASSED","CORRECT","SUCCESS","OK"].includes(normalized))return "pass";
    if(["FAIL","FAILED","ERROR","WRONG","FALSE PASS","FALSE FAIL","BLOCKED","UNSAFE","INVALID"].includes(normalized))return "fail";
    if(["REVIEW","UNRESOLVED","NOT RUN","SKIPPED","SKIP","PENDING","NOT EVALUATED","UNVERIFIED","HOLDOUT"].includes(normalized))return "review";
    return "";
  }
  function verdict(c){return text(c.verdict)||"NOT REPORTED"}
  function getURL(s,c){
    const u=new URL(location.href);u.search="";u.hash="";
    if(s)u.searchParams.set("suite",s);if(c)u.searchParams.set("case",c);
    return u;
  }
  function readParams(){
    const p=new URLSearchParams(location.search);suiteSelect.value=p.get("suite")||"";
    queryInput.value=p.get("q")||"";verdictSelect.value=p.get("verdict")||"";deep=p.get("case")||"";
  }
  function syncParams(){
    const u=getURL(suiteSelect.value,deep);
    if(queryInput.value.trim())u.searchParams.set("q",queryInput.value.trim());
    if(verdictSelect.value)u.searchParams.set("verdict",verdictSelect.value);
    if(page>0)u.searchParams.set("page",String(page+1));
    history.replaceState(null,"",u);
  }
  function validateCatalogue(raw){
    if(!raw||!Array.isArray(raw.suites))throw Error("The catalogue must contain a suites array.");
    const seenSuites=new Set();
    for(const suite of raw.suites){
      if(!suite||typeof suite.id!=="string"||!suite.id||seenSuites.has(suite.id)||!Array.isArray(suite.cases)) {issueCount++;continue}
      seenSuites.add(suite.id);
      const seenCases=new Set(),cases=[];
      for(const c of suite.cases){
        if(!c||typeof c.id!=="string"||!c.id||seenCases.has(c.id)){issueCount++;continue}
        seenCases.add(c.id);cases.push(c);
      }
      const curated={...suite,cases};suites.push(curated);
      for(const c of cases)records.push({suite:curated,c,search:[c.id,c.scenario,c.category,c.expected,c.observed,c.verdict,c.evidence,suite.title,suite.id].map(text).join(" ").toLowerCase()});
    }
    if(!suites.length)throw Error("No valid test suites are available.");
  }
  function refreshVerdicts(){
    const previous=verdictSelect.value;verdictSelect.replaceChildren(el("option","All outcomes"));verdictSelect.firstChild.value="";
    const labels=[...new Set(records.map(r=>verdict(r.c)))].sort((a,b)=>a.localeCompare(b));
    for(const label of labels){const opt=el("option",label);opt.value=label;verdictSelect.append(opt)}
    verdictSelect.value=previous;
  }
  function initSelectors(){
    for(const s of (lazy?manifestSuites:suites)){const opt=el("option",text(s.title)||s.id);opt.value=s.id;suiteSelect.append(opt)}
    refreshVerdicts();
  }
  async function loadSuite(s){
    if(cache.has(s.id))return cache.get(s.id);
    const file=new URL(s.file,location.href);
    if(file.origin!==location.origin||!file.pathname.startsWith(new URL("./suites/",location.href).pathname)||file.search||file.hash)throw Error("Invalid suite file");
    const response=await fetch(file.href,{cache:"no-cache",credentials:"same-origin"});
    if(!response.ok)throw Error("Suite unavailable");
    const data=await response.json();
    if(!data||!Array.isArray(data.cases))throw Error("Invalid suite cases");
    const value={...s,cases:data.cases};cache.set(s.id,value);return value;
  }
  async function ensureLoaded(){
    if(!lazy)return true;
    const token=++loadingToken, selected=suiteSelect.value;
    const target=selected?manifestSuites.filter(s=>s.id===selected):manifestSuites;
    const previousVerdict=verdictSelect.value;
    stat.textContent=selected?"Loading selected suite…":"Loading all suites…";status.hidden=false;status.textContent="Loading recorded case evidence.";cards.replaceChildren();pagination.hidden=true;
    try{
      const loaded=await Promise.all(target.map(loadSuite));
      if(token!==loadingToken)return false;
      suites=[];records=[];issueCount=0;validateCatalogue({suites:loaded});refreshVerdicts();
      if([...verdictSelect.options].some(o=>o.value===previousVerdict))verdictSelect.value=previousVerdict;
      return true;
    }catch(e){if(token===loadingToken){stat.textContent="Could not load the requested suite.";status.hidden=false;status.textContent="The suite catalogue is unavailable. Try another suite or open its original report.";cards.replaceChildren();const meta=target[0];if(meta){const a=link(meta.report_url,"Actual execution report ↗");if(a)status.append(el("br"),a)}}return false}
  }
  function selectedSuite(){
    info.replaceChildren();const s=suites.find(x=>x.id===suiteSelect.value);
    if(!s){info.hidden=true;return}
    info.hidden=false;
    info.append(el("h2",text(s.title)||s.id),el("p",text(s.scope)||"Scope not supplied."));
    if(Number.isInteger(s.expected_count)&&s.expected_count!==s.cases.length){
       info.append(el("p",`Source declares ${s.expected_count} cases; catalogue contains ${s.cases.length} unique case IDs. Counts are not silently filled.`,"notice"));
    }
    addLinks(info,s);
  }
  function field(label,value){
    const d=el("div",undefined,"field");d.append(el("h4",label));
    const valueText=text(value);
    const p=el("p",valueText||"Not reported in the source artifact.",valueText?"value":"value empty-value");
    d.append(p);return d;
  }
  function evidenceNode(value){
    const details=el("details");details.append(el("summary","Source evidence details"));
    const div=el("div",undefined,"details-body");
    if(typeof value==="string" && /^https:\/\//i.test(value)){const a=link(value,"Open recorded evidence ↗");if(a)div.append(a);else div.append(el("p",text(value)))}
    else if(Array.isArray(value)&&value.every(x=>x&&typeof x==="object"&&typeof (x.url||x.href)==="string")){
      for(const entry of value){const a=link(entry.url||entry.href,text(entry.label||entry.title)||"Recorded evidence ↗");if(a){div.append(a,el("br"))}else div.append(el("p",text(entry)))}
    }else div.append(el("p",text(value)));
    details.append(div);return details;
  }
  function renderCard(record){
    const {suite:s,c}=record, node=el("article",undefined,"case-card");
    node.dataset.caseId=c.id;node.dataset.suiteId=s.id;node.id="case-"+encodeURIComponent(s.id)+"-"+encodeURIComponent(c.id);
    if(deep===c.id&&(!suiteSelect.value||suiteSelect.value===s.id))node.classList.add("highlight");
    const head=el("div",undefined,"case-head"),left=el("div");
    const id=el("p",undefined,"case-id"),share=el("a","Case "+c.id+" ↗");share.href=getURL(s.id,c.id).href;share.setAttribute("aria-label","Open shareable case "+c.id+" in "+(text(s.title)||s.id));id.append(share);
    left.append(id,el("h3",text(c.scenario)||"Scenario not supplied"));
    const v=verdict(c),badge=el("span",v,"badge "+classify(v));badge.setAttribute("aria-label","Recorded verdict: "+v);
    head.append(left,badge);node.append(head);
    let meta=(text(s.title)||s.id)+(c.category?" · "+text(c.category):"")+(c.duration!==undefined&&c.duration!==null?" · Duration (source): "+text(c.duration):"");
    node.append(el("p",meta,"meta"));
    const pair=el("div",undefined,"pair");pair.append(field("Expected behavior",c.expected),field("Observed result",c.observed));node.append(pair);
    if(text(c.evidence))node.append(evidenceNode(c.evidence));
    addLinks(node,s,c);
    return node;
  }
  function render(){
    const q=queryInput.value.trim().toLowerCase(),s=suiteSelect.value,v=verdictSelect.value;
    filtered=records.filter(r=>(!s||r.suite.id===s)&&(!v||verdict(r.c)===v)&&(!deep||r.c.id===deep)&&(!q||r.search.includes(q)));
    const pages=Math.max(1,Math.ceil(filtered.length/size));page=Math.max(0,Math.min(page,pages-1));
    const visible=filtered.slice(page*size,(page+1)*size),differentSuites=new Set(filtered.map(r=>r.suite.id)).size;
    let message=`${filtered.length} matching case records across ${differentSuites} ${differentSuites===1?"suite":"suites"}`;
    message+=" · Counts are suite-scoped, not a global unique total.";
    if(deep)message+=" · Direct case "+deep+". Clear filters to view all.";
    if(issueCount)message+=` · ${issueCount} duplicate/invalid record(s) excluded; see original reports.`;
    stat.textContent=message;selectedSuite();
    cards.replaceChildren();for(const r of visible)cards.append(renderCard(r));
    status.hidden=filtered.length>0;status.textContent=deep?"Case not found with the current filters. Clear filters to browse the complete catalogue.":"No cases match these filters. Clear filters or try a different exact ID.";
    pagination.hidden=pages<=1;$("previous").disabled=page===0;$("next").disabled=page===pages-1;$("page-info").textContent=`Showing ${filtered.length?page*size+1:0}–${Math.min((page+1)*size,filtered.length)} of ${filtered.length}`;
    if(!initial)syncParams();initial=false;
  }
  function filterChange(){page=0;deep="";render()}
  async function suiteChange(){page=0;deep="";if(await ensureLoaded())render()}
  async function reset(){suiteSelect.value="";queryInput.value="";verdictSelect.value="";page=0;deep="";if(await ensureLoaded())render()}
  function pageChange(delta){page+=delta;render();cards.scrollIntoView({behavior:"auto",block:"start"});$("page-info").focus?.()}
  async function start(){
    try{
      // Small manifest first: only the selected suite is fetched by default.
      let manifest;
      try{
        const response=await fetch("./manifest.json",{cache:"no-cache",credentials:"same-origin"});
        if(response.ok)manifest=await response.json();
      }catch{}
      if(manifest&&Array.isArray(manifest.suites)&&manifest.suites.length&&manifest.suites.every(s=>s&&typeof s.id==="string"&&typeof s.file==="string")&&new Set(manifest.suites.map(s=>s.id)).size===manifest.suites.length){
        lazy=true;manifestSuites=manifest.suites;initSelectors();
      }else{
        const response=await fetch("./cases.json",{cache:"no-cache",credentials:"same-origin"});
        if(!response.ok)throw Error("HTTP "+response.status);
        validateCatalogue(await response.json());initSelectors();
      }
      const p=new URLSearchParams(location.search),requested=p.get("suite")||"",n=Number(p.get("page"));
      if(requested&&!(lazy?manifestSuites:suites).some(s=>s.id===requested)){status.textContent="Unknown suite in the requested URL.";stat.textContent="Unknown suite. Choose a valid suite or clear filters.";status.hidden=false;cards.replaceChildren();initial=false;return}
      readParams();
      if(lazy&&!p.has("suite")&&!p.has("case")&&!p.has("q")&&!p.has("verdict"))suiteSelect.value=manifestSuites[0].id;
      if(Number.isInteger(n)&&n>0)page=n-1;
      if(!await ensureLoaded())return;
      if(p.get("verdict")&&[...verdictSelect.options].some(o=>o.value===p.get("verdict")))verdictSelect.value=p.get("verdict");
      render();
    }catch(e){
      stat.textContent="Could not load the case catalogue.";
      status.hidden=false;status.textContent="The catalogue could not be loaded. Open the published explorer over HTTPS (or the local HTTP preview), refresh, or use the evidence directory.";
      cards.replaceChildren();const a=link("../evidence/","Open evidence directory ↗");if(a)status.append(el("br"),a);
    }
  }
  suiteSelect.addEventListener("change",suiteChange);queryInput.addEventListener("input",filterChange);verdictSelect.addEventListener("change",filterChange);$("reset").addEventListener("click",reset);$("previous").addEventListener("click",()=>pageChange(-1));$("next").addEventListener("click",()=>pageChange(1));
  window.addEventListener("popstate",async()=>{if(suites.length||manifestSuites.length){readParams();page=0;if(await ensureLoaded())render()}});
  start();
})();
