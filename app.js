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
const header=document.querySelector("header"),navItems=Array.from(document.querySelectorAll("nav a"));
const sections=navItems.map(link=>({link,section:link.hash&&document.getElementById(link.hash.slice(1))})).filter(x=>x.section);
function markSection(){
 if(!sections.length)return;
 const height=Math.ceil(header.getBoundingClientRect().height);document.documentElement.style.setProperty("--header-height",height+"px");
 const offset=height+Math.min(125,innerHeight*.17);let active=null;
 sections.forEach(x=>{if(x.section.getBoundingClientRect().top<=offset)active=x;});
 if(window.innerHeight+scrollY>=document.documentElement.scrollHeight-5&&scrollY>0)active=sections.at(-1);
 navItems.forEach(a=>{if(active?.link===a)a.setAttribute("aria-current","location");else a.removeAttribute("aria-current");});
}
if(sections.length){window.addEventListener("scroll",markSection,{passive:true});window.addEventListener("resize",markSection);window.addEventListener("hashchange",()=>{const el=document.getElementById(location.hash.slice(1));if(el?.classList.contains("project-card")&&el.hidden){selected="All";search.value="";filter.value="All";update();el.scrollIntoView();}markSection();});if("ResizeObserver" in window)new ResizeObserver(markSection).observe(header);markSection();
let prev=scrollY;setInterval(()=>{if(scrollY!==prev){prev=scrollY;markSection();}},120);}
