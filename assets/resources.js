"use strict";
const $=id=>document.getElementById(id);
const query=$("query"),category=$("category");
if(query&&category){
  const cards=[...document.querySelectorAll("#directory-list article")];
  const apply=()=>{
    const terms=query.value.toLowerCase().trim().split(/\s+/).filter(Boolean);
    let n=0;
    cards.forEach(card=>{const visible=(!category.value||card.dataset.category===category.value)&&terms.every(term=>card.textContent.toLowerCase().includes(term));card.hidden=!visible;if(visible)n++;});
    $("directory-count").textContent=n+" of "+cards.length+" options";$("no-match").hidden=n!==0;
  };
  query.addEventListener("input",apply);category.addEventListener("change",apply);apply();
}
function num(id){const el=$(id);return el.value!==""&&el.validity.valid&&Number.isFinite(el.valueAsNumber)?el.valueAsNumber:NaN;}
function format(n,currency){return new Intl.NumberFormat("en",{style:"currency",currency}).format(n);}
if($("cost-result")){
  const cost=()=>{
    const h=num("horizon"),cur=$("currency").value;
    const calc=s=>{const [u,i,m,r,a]=["upfront","intro","months","renew","annual"].map(k=>num(s+"-"+k));const initial=Math.min(m,h);return u+i*initial+r*(h-initial)+a*h/12;};
    const a=calc("a"), b=calc("b");
    $("cost-result").textContent=Number.isFinite(a)&&Number.isFinite(b)?`Option A: ${format(a,cur)} · Option B: ${format(b,cur)} · ${a===b?"Equal estimated cost":(a<b?"A":"B")+" is lower by "+format(Math.abs(a-b),cur)}.`:"Enter valid nonnegative quote values and a horizon of 1–120 months.";
  };
  const power=()=>{const [n,p,u,s,w,h]=["wired","powered","uplink","spare","watts","headroom"].map(num);$("poe-result").textContent=[n,p,u,s,w,h].every(Number.isFinite)&&!(p===0&&w>0)&&!(p>0&&w===0)?`Plan at least ${n+p+u+s} physical ports, including ${p} powered ports, and ${Math.ceil(w*(1+h/100))} W total PoE capacity.`:"Enter valid counts and consistent powered-device wattage.";};
  document.querySelectorAll("#horizon,#currency,[id^='a-'],[id^='b-']").forEach(el=>{el.addEventListener("input",cost);el.addEventListener("change",cost);});
  ["wired","powered","uplink","spare","watts","headroom"].forEach(id=>$(id).addEventListener("input",power));
  const checks=[...document.querySelectorAll("#checklist input")];
  const progress=()=>$("check-result").textContent=checks.filter(c=>c.checked).length+" of "+checks.length+" criteria confirmed.";
  checks.forEach(c=>c.addEventListener("change",progress));$("reset-check").addEventListener("click",()=>{checks.forEach(c=>c.checked=false);progress();});
  cost();power();progress();
}
