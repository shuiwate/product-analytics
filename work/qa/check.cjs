const fs=require('fs'),assert=require('node:assert/strict'),{JSDOM,VirtualConsole}=require('jsdom')
const file=fs.readdirSync('outputs').find(x=>x.endsWith('.html'))
let errors=[],copied=[],prints=[],touch=false
const vc=new VirtualConsole()
vc.on('jsdomError',e=>errors.push(e.message))
const page=new JSDOM(fs.readFileSync('outputs/'+file,'utf8'),{url:"https://preview.invalid/",pretendToBeVisual:true,runScripts:"dangerously",virtualConsole:vc,beforeParse(w){
 w.matchMedia=()=>({matches:touch});
 w.print=()=>{prints.push(w.document.querySelector('.selected')?.id || 'all');w.dispatchEvent(new w.Event('afterprint'))}
 w.navigator.clipboard={writeText:async v=>{copied.push(v)}}
}})
const w=page.window,d=w.document,Q=q=>d.querySelector(q),A=q=>[...d.querySelectorAll(q)];
function input(q,t){let el=Q(q); el.value=t; el.dispatchEvent(new w.Event('input'));}
function visible(){return A('nav a').filter(a=>!a.hidden).map(a=>a.dataset.key)}
for(let [q,n] of Object.entries({article:10,pre:20,'tbody tr':53,'.entry':10,'.checks input':30,'.changes>div':30,'.modplan':10}))assert.equal(A(q).length,n)
assert.equal(A('[id]').length,new Set(A('[id]').map(x=>x.id)).size)
for(const el of A('a[href^="#"]'))assert.ok(d.getElementById(el.hash.slice(1)))
for(const el of A('a[href^="http"]'))assert.equal(el.protocol,"https:")
for(const el of A('.copy'))el.click()
assert.deepEqual(copied,A('pre code').map(x=>x.textContent))
for(const b of A('[data-tab]')){
 b.click();assert.deepEqual(A('.route').filter(v=>!v.hidden).map(v=>v.id),['route'+b.dataset.tab])
}
input('#search','SO64338');assert.deepEqual(visible(),['03','08'])
input('#search','python_chrono_split');assert.deepEqual(visible(),['10'])
async function test(){
const tick=()=>new Promise(r=>setTimeout(r,25));
Q('#search').dispatchEvent(new w.KeyboardEvent('keydown',{key:'Enter',bubbles:true}));await tick();assert.equal(w.location.hash,'#p10')
assert.equal(visible().length,12)
Q('.quick').click();assert.ok(Q('#map').open)
await tick();for(const b of A('.choices a')){b.click();await tick();assert.equal(w.location.hash,b.hash)}
for(const e of A('#p04 .checks input'))e.click()
assert.equal(Q('#count').textContent,"3 / 30");assert.equal(JSON.parse(w.localStorage.getItem('product-guide-v1')).length,3)
assert.equal(Q('[data-key="04"] small').textContent,'✓')
assert.equal(Q('#volume').textContent,'342 条')
input('#authors','100');input('#freq','4');assert.equal(Q('#volume').textContent,'400 条')
input('#authors','0');assert.equal(Q('#volume').textContent,'—')
Q('#dated').click();assert.equal(Q('#amt').textContent,"2 行 · 销售额 35");Q('#dated').click();assert.equal(Q('#amt').textContent,"3 行 · 销售额 70")
touch=true;Q('.menu').click();assert.ok(d.body.classList.contains('shown'));Q('#close').click();assert.ok(!d.body.classList.contains('shown'))
for(const el of A('button.one'))el.click()
Q('#print').click()
assert.deepEqual(prints,[...A('.chapter').map(x=>x.id),'all'])
assert.equal(errors.length,0,JSON.stringify(errors))
console.log('Verified DOM',A('a[href^="#"]').length,'anchors,',A('a[href^="http"]').length,'external references,',copied.length,'snippets,',prints.length,'print targets, 3 tracks, 2 interactive checks. No script errors.')
w.close();
}
test().catch(e=>{console.error(e);process.exitCode=1;w.close()})
