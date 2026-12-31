"use strict";
const cards=Array.from(document.querySelectorAll(".project-card"));
const search=document.querySelector("#search");
const buttons=Array.from(document.querySelectorAll(".filters button"));
const status=document.querySelector("#result-status");
let filter="All";
function update(){
 const term=search.value.trim().toLowerCase();
 let count=0;
 cards.forEach(card=>{
   const matchesTag=filter==="All"||card.dataset.tags.split("|").includes(filter);
   const matchesTerm=!term||card.textContent.toLowerCase().includes(term);
   card.hidden=!(matchesTag&&matchesTerm);
   if(!card.hidden)count++;
 });
 status.textContent="Showing "+count+" of "+cards.length+" case studies"+(count===0?" — try a different search.":"");
 document.querySelector("#project-count").textContent=cards.length;
}
buttons.forEach(button=>button.addEventListener("click",()=>{
 filter=button.dataset.filter;
 buttons.forEach(b=>b.setAttribute("aria-pressed",String(b===button)));
 update();
}));
search.addEventListener("input",update);
let printState=[];
window.addEventListener("beforeprint",()=>{
 printState=Array.from(document.querySelectorAll("details.case")).map(e=>[e,e.open]);
 printState.forEach(([e])=>e.open=true);
});
window.addEventListener("afterprint",()=>printState.forEach(([e,v])=>e.open=v));
document.querySelector("#print").addEventListener("click",()=>window.print());
update();
