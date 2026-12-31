/* Node-only deterministic event/DOM contract check (not a real browser layout test). */
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const script=fs.readFileSync(__dirname+'/../assets/resources.js','utf8');
class El{
 constructor(value='',min=0,max=1e9,step=1){this.value=String(value);this.min=min;this.max=max;this.step=step;this.textContent='';this.checked=false;this.hidden=false;this.listeners={};}
 addEventListener(event,f){this.listeners[event]=f;}
 fire(event){this.listeners[event]?.();}
 get valueAsNumber(){return this.value===''?NaN:Number(this.value);}
 get validity(){const n=this.valueAsNumber;return {valid:Number.isFinite(n)&&n>=this.min&&n<=this.max&&Math.abs(n/this.step-Math.round(n/this.step))<1e-7};}
}
const el={query:new El(),category:new El(),'directory-count':new El(),'no-match':new El(),'cost-result':new El(),'poe-result':new El(),'check-result':new El(),'reset-check':new El(),horizon:new El(36,1,120),currency:new El('USD'),wired:new El(8),powered:new El(8),uplink:new El(2),spare:new El(4),watts:new El(88,0,100000,.1),headroom:new El(25,0,100)};
for(const k of ['a','b'])for(const [key,value,max,step] of [['upfront',0,1e9,.01],['intro',k==='a'?2:5,1e9,.01],['months',k==='a'?12:36,120,1],['renew',k==='a'?9:5,1e9,.01],['annual',12,1e9,.01]])el[k+'-'+key]=new El(value,0,max,step);
const cards=[{dataset:{category:'Backup'},textContent:'Backup and recovery',hidden:false},{dataset:{category:'Networking'},textContent:'Cisco switch PoE',hidden:false},{dataset:{category:'Backup'},textContent:'Windows File History',hidden:false}];
const checks=Array.from({length:8},()=>new El());
const document={getElementById:id=>el[id]??null,querySelectorAll:s=>s==='#directory-list article'?cards:s==='#checklist input'?checks:Object.keys(el).filter(x=>x==='horizon'||x==='currency'||x.startsWith('a-')||x.startsWith('b-')).map(x=>el[x])};
vm.runInNewContext(script,{document,Number,Intl,Math});
const results=[];
function check(name,fn){fn();results.push(name);}
check('initial directory count',()=>assert.equal(el['directory-count'].textContent,'3 of 3 options'));
check('text filter',()=>{el.query.value='poe';el.query.fire('input');assert.equal(el['directory-count'].textContent,'1 of 3 options');});
check('no-match state',()=>{el.query.value='not present';el.query.fire('input');assert.equal(el['no-match'].hidden,false);});
check('category filter and search reset',()=>{el.query.value='';el.category.value='Backup';el.category.fire('change');assert.equal(el['directory-count'].textContent,'2 of 3 options');});
check('cost example',()=>assert.match(el['cost-result'].textContent,/Option A: \$276\.00 · Option B: \$216\.00 · B is lower by \$60\.00/));
check('cost recalculation',()=>{el['a-renew'].value='0';el['a-renew'].fire('input');assert.match(el['cost-result'].textContent,/Option A: \$60\.00/);});
check('invalid cost horizon',()=>{el.horizon.value='0';el.horizon.fire('input');assert.match(el['cost-result'].textContent,/Enter valid/);});
check('currency change',()=>{el.horizon.value='36';el.currency.value='PKR';el.currency.fire('change');assert.match(el['cost-result'].textContent,/PKR/);});
check('PoE example',()=>assert.match(el['poe-result'].textContent,/22 physical ports, including 8 powered ports, and 110 W/));
check('PoE invalid inconsistent draw',()=>{el.powered.value='0';el.powered.fire('input');assert.match(el['poe-result'].textContent,/consistent/);});
check('PoE updated input',()=>{el.powered.value='4';el.watts.value='60';el.watts.fire('input');assert.match(el['poe-result'].textContent,/18 physical ports, including 4 powered ports, and 75 W/);});
check('checklist counter',()=>{checks[0].checked=true;checks[0].fire('change');assert.match(el['check-result'].textContent,/1 of 8/);});
check('checklist reset',()=>{el['reset-check'].fire('click');assert.match(el['check-result'].textContent,/0 of 8/);assert.ok(checks.every(c=>!c.checked));});
console.log(JSON.stringify({tests:results,passed:results.length,method:'Node VM mock DOM; no layout or browser engine claim'},null,2));
