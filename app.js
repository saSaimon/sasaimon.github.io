"use strict";
const projects=Array.from(document.querySelectorAll(".project-card"));
const search=document.querySelector("#search"),filter=document.querySelector("#filter"),status=document.querySelector("#result-status");
const tabs=Array.from(document.querySelectorAll("[data-group]")),groups=Array.from(document.querySelectorAll(".project-group"));
let selected="All";
function update(){
 if(!search)return;
 const q=search.value.trim().toLowerCase(),area=filter.value;let count=0;
 projects.forEach(card=>{const match=(!q||card.dataset.search.toLowerCase().includes(q))&&(area==="All"||card.dataset.tags.split("|").includes(area))&&(selected==="All"||card.closest(".project-group").id===selected);card.hidden=!match;if(match)count++;});
 groups.forEach(group=>{group.hidden=!Array.from(group.querySelectorAll(".project-card")).some(p=>!p.hidden);});
 tabs.forEach(t=>t.setAttribute("aria-pressed",String(t.dataset.group===selected)));
 status.textContent=count===projects.length?count+" projects":"Showing "+count+" of "+projects.length;
 document.querySelector("#no-results").hidden=count!==0;
}
if(search){search.addEventListener("input",update);filter.addEventListener("change",update);
 tabs.forEach(t=>t.addEventListener("click",()=>{selected=t.dataset.group;update();}));
 document.querySelector("#reset").addEventListener("click",()=>{selected="All";filter.value="All";search.value="";update();search.focus();});
 document.querySelector("#print").addEventListener("click",()=>window.print());update();}
const header=document.querySelector("header"),navItems=Array.from(document.querySelectorAll("header nav a"));
const sections=navItems.map(link=>({link,section:link.hash&&document.getElementById(link.hash.slice(1))})).filter(x=>x.section);
function syncHeaderHeight(){if(!header)return 0;const height=Math.ceil(header.getBoundingClientRect().height);document.documentElement.style.setProperty("--header-height",height+"px");return height;}
if(header){syncHeaderHeight();if("ResizeObserver" in window)new ResizeObserver(syncHeaderHeight).observe(header);else window.addEventListener("resize",syncHeaderHeight);}
function markSection(){
 if(!sections.length)return;
 const height=syncHeaderHeight();
 const offset=height+Math.min(125,innerHeight*.17);let active=null;
 sections.forEach(x=>{if(x.section.getBoundingClientRect().top<=offset)active=x;});
 if(window.innerHeight+scrollY>=document.documentElement.scrollHeight-5&&scrollY>0)active=sections.at(-1);
 navItems.forEach(a=>{if(active?.link===a)a.setAttribute("aria-current","location");else a.removeAttribute("aria-current");});
}
if(sections.length){window.addEventListener("scroll",markSection,{passive:true});window.addEventListener("resize",markSection);window.addEventListener("hashchange",()=>{const el=document.getElementById(location.hash.slice(1));if(el?.classList.contains("project-card")&&el.hidden){selected="All";search.value="";filter.value="All";update();el.scrollIntoView();}markSection();});if("ResizeObserver" in window)new ResizeObserver(markSection).observe(header);markSection();
let prev=scrollY;setInterval(()=>{if(scrollY!==prev){prev=scrollY;markSection();}},120);}

// Full-page certificate viewer. The original preview link also works without JS.
const certDialog=document.querySelector("#certificate-dialog");
if(certDialog&&typeof certDialog.showModal==="function"){
 const title=document.querySelector("#certificate-dialog-title"),full=document.querySelector("#certificate-full-image"),original=document.querySelector("#certificate-open-original");
 document.querySelectorAll(".cert-preview").forEach(a=>a.addEventListener("click",event=>{
  if(event.metaKey||event.ctrlKey||event.shiftKey||event.altKey)return;
  event.preventDefault();const img=a.querySelector("img");
  title.textContent=img.alt.replace("Certificate preview for ","");
  full.src=a.href;full.alt=img.alt;original.href=a.href;certDialog.showModal();
 }));
 document.querySelector("#close-certificate").addEventListener("click",()=>certDialog.close());
 document.querySelector("#close-certificate-bottom").addEventListener("click",()=>certDialog.close());
 certDialog.addEventListener("click",event=>{if(event.target===certDialog){const box=certDialog.getBoundingClientRect();if(event.clientX<box.left||event.clientX>box.right||event.clientY<box.top||event.clientY>box.bottom)certDialog.close();}});
}

// Evidence finder: works with shareable queries; no-JavaScript fallback retains all reports.
const evidenceFilters=document.querySelector("#evidence-filters");
if(evidenceFilters){
 const input=document.querySelector("#evidence-search"),area=document.querySelector("#evidence-group"),state=document.querySelector("#evidence-status"),count=document.querySelector("#evidence-count"),empty=document.querySelector("#evidence-empty");
 const rows=[...document.querySelectorAll(".evidence-row")];
 const params=new URLSearchParams(location.search);
 input.value=(params.get("q")||"").slice(0,200);
 if([...area.options].some(o=>o.value===params.get("area")))area.value=params.get("area");
 if([...state.options].some(o=>o.value===params.get("state")))state.value=params.get("state");
 function applyEvidence(){
  const terms=input.value.trim().toLowerCase().split(/\s+/).filter(Boolean),category=area.value,verdict=state.value;
  let visible=0;
  rows.forEach(r=>{const show=terms.every(t=>r.textContent.toLowerCase().includes(t))&&(!category||r.dataset.evidenceGroup===category)&&(!verdict||r.dataset.evidenceState===verdict);r.hidden=!show;if(show)visible++;});
  count.textContent=visible===rows.length?visible+" evidence scopes":"Showing "+visible+" of "+rows.length+" evidence scopes";
  empty.hidden=visible!==0;
  const url=new URL(location.href);for(const [key,value] of [["q",input.value.trim()],["area",category],["state",verdict]])value?url.searchParams.set(key,value):url.searchParams.delete(key);
  if(url.href!==location.href)history.replaceState(null,"",url);
 }
 input.addEventListener("input",applyEvidence);area.addEventListener("change",applyEvidence);state.addEventListener("change",applyEvidence);
 document.querySelector("#evidence-reset").addEventListener("click",()=>{input.value=area.value=state.value="";applyEvidence();input.focus();});
 evidenceFilters.hidden=false;applyEvidence();
}

// Print only the selected role's compact evidence summary; all links remain usable without JS.
document.querySelectorAll("[data-print-role]").forEach(button=>{
 const card=document.getElementById(button.dataset.printRole);
 if(!card)return;
 button.hidden=false;
 button.addEventListener("click",()=>{
  document.querySelectorAll(".recruiter-card.print-selected").forEach(x=>x.classList.remove("print-selected"));
  card.classList.add("print-selected");document.body.classList.add("print-role");
  window.print();
 });
});
window.addEventListener("afterprint",()=>{document.body.classList.remove("print-role");document.querySelectorAll(".recruiter-card.print-selected").forEach(x=>x.classList.remove("print-selected"));});
