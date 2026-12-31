"use strict";
const projects=Array.from(document.querySelectorAll(".project-card"));
const search=document.querySelector("#search");
const filter=document.querySelector("#filter");
const status=document.querySelector("#result-status");
const groups=Array.from(document.querySelectorAll(".project-group"));
function update(){
  const q=search.value.trim().toLowerCase(), area=filter.value;
  let count=0;
  projects.forEach(card=>{
    const matches=(!q||card.textContent.toLowerCase().includes(q))&&(area==="All"||card.dataset.tags.split("|").includes(area));
    card.hidden=!matches;if(matches)count++;
  });
  groups.forEach(group=>group.hidden=!Array.from(group.querySelectorAll(".project-card")).some(p=>!p.hidden));
  status.textContent=count===projects.length?count+" projects":"Showing "+count+" of "+projects.length;
  document.querySelector("#no-results").hidden=count!==0;
}
search.addEventListener("input",update);filter.addEventListener("change",update);
let printState=[];
window.addEventListener("beforeprint",()=>{printState=Array.from(document.querySelectorAll("details.case")).map(e=>[e,e.open]);printState.forEach(([e])=>e.open=true);});
window.addEventListener("afterprint",()=>printState.forEach(([e,v])=>e.open=v));
document.querySelector("#print").addEventListener("click",()=>window.print());
update();

// Scroll-aware navigation: the highlight represents the current document position.
const header=document.querySelector("header");
const navItems=Array.from(document.querySelectorAll("nav a[href^='#']"));
const sections=navItems.map(link=>({link,section:document.querySelector(link.getAttribute("href"))})).filter(x=>x.section);
function headerOffset(){const height=Math.ceil(header.getBoundingClientRect().height);document.documentElement.style.setProperty("--header-height",height+"px");return height;}
function setCurrent(active){navItems.forEach(a=>{if(active?.link===a)a.setAttribute("aria-current","location");else a.removeAttribute("aria-current");});}
function markSection(){
 const offset=header.getBoundingClientRect().height+Math.min(180,innerHeight*0.15);
 let active=null;
 sections.forEach(x=>{if(x.section.getBoundingClientRect().top<=offset)active=x;});
 if(window.innerHeight+window.scrollY>=document.documentElement.scrollHeight-8&&window.scrollY>0)active=sections.at(-1);
 setCurrent(active);
}
function refreshNav(){headerOffset();markSection();}
sections.forEach(x=>x.link.addEventListener("click",e=>{
 if(e.button!==0||e.ctrlKey||e.metaKey||e.shiftKey||e.altKey)return;
 e.preventDefault();
 history.pushState(null,"",x.link.getAttribute("href"));
 window.scrollTo({top:window.scrollY+x.section.getBoundingClientRect().top-headerOffset()-17,behavior:"auto"});
 setCurrent(x);
}));
window.addEventListener("scroll",markSection,{passive:true});
window.addEventListener("resize",refreshNav);
window.addEventListener("hashchange",refreshNav);
window.addEventListener("popstate",refreshNav);
if("ResizeObserver" in window)new ResizeObserver(refreshNav).observe(header);
document.querySelector("#project-list").addEventListener("toggle",refreshNav,true);
refreshNav();
// Fallback for browsers that batch or suppress scroll events during programmatic navigation.
let lastScrollPosition=window.scrollY;
setInterval(()=>{if(window.scrollY!==lastScrollPosition){lastScrollPosition=window.scrollY;markSection();}},120);
