(function(){
'use strict';
const one=q=>document.querySelector(q),all=q=>Array.from(document.querySelectorAll(q));
const nav=all('.navitem'), pages=all('[data-nav]'),search=one('#search');
const box=one('#sidenav'),entries=all('.checks input');
function selectRoute(i){
 all('.route').forEach((el,j)=>el.hidden=j!==i);
 all('.tabs button').forEach((b,j)=>b.setAttribute('aria-pressed',String(j===i)));
}
selectRoute(0);
all('[data-tab]').forEach((b,j)=>b.addEventListener('click',()=>selectRoute(j)));
const mobile=()=>window.matchMedia('(max-width:880px)').matches;
function menu(open){document.body.classList.toggle('shown',open);one('.menu').setAttribute('aria-expanded',String(open));if(open)search.focus();}
one('.menu').onclick=()=>menu(!document.body.classList.contains('shown'));
one('#close').onclick=one('#mask').onclick=()=>menu(false);
function filter(){
 const words=search.value.trim().toLowerCase().split(/\s+/);
 nav.forEach((a,i)=>a.hidden=!!search.value.trim()&&(!pages[i].matches("article")||!words.every(w=>(pages[i].textContent+' '+a.textContent).toLowerCase().includes(w))));
 one('#empty').hidden=nav.some(a=>!a.hidden);
 one('.navlabel').textContent=search.value.trim()?'匹配项目 · '+nav.filter(a=>!a.hidden).length:'逐项解析';
}
nav.forEach(a=>a.onclick=()=>{menu(false);search.value='';filter()});
search.addEventListener('input',filter);
document.addEventListener('keydown',e=>{
 if(e.key==='/'&&!/input|textarea/i.test(e.target.tagName)&&!e.ctrlKey&&!e.metaKey){e.preventDefault();if(mobile())menu(true);search.focus()}
 if(e.key==='Escape'){if(search.value){search.value='';filter()}else{menu(false);search.blur()}}
 if(e.key==='Enter'&&e.target===search){const a=nav.find(a=>!a.hidden);if(a){search.blur();a.click()}}
});
let current=null,scheduled=false;
function track(){
 scheduled=false;
 let now=pages[0];for(const p of pages){if(p.getBoundingClientRect().top<118)now=p}
 const h=document.documentElement.scrollHeight-window.innerHeight;
 if(h>0&&window.scrollY>=h-4)now=pages[pages.length-1];
 one('#readbar').style.width=(100*window.scrollY/Math.max(h,1))+'%';
 if(now===current)return;current=now;
 nav.forEach(a=>{let active=a.dataset.key===now.dataset.nav;a.classList.toggle('active',active);
 if(active){a.setAttribute('aria-current','location');one('#crumb').textContent=a.textContent.replace('✓','').replace(/^(\d\d)/,'$1　');if(!search.value&&!mobile()){const r=a.getBoundingClientRect(),s=box.getBoundingClientRect();if(r.bottom>s.bottom-14)box.scrollTop+=r.bottom-s.bottom+45;if(r.top<s.top+6)box.scrollTop+=r.top-s.top-48;}}
 else a.removeAttribute('aria-current')});
}
function request(){if(!scheduled){scheduled=true;requestAnimationFrame(track)}}
window.addEventListener('scroll',request,{passive:true});window.addEventListener('resize',()=>{if(!mobile())menu(false);request()});window.addEventListener('load',request);track();
const storage='product-guide-v1';
function status(save){
 const checked=entries.filter(c=>c.checked).map(c=>c.id);
 one('#count').textContent=checked.length+' / 30';one('#done').value=checked.length;
 nav.slice(1,-1).forEach(a=>{a.querySelector('small').textContent=checked.filter(k=>k.startsWith('c'+a.dataset.key+'-')).length===3?'✓':''});
 if(save)try{localStorage.setItem(storage,JSON.stringify(checked))}catch(e){one('#local').textContent='此环境仅保留本次勾选'}
}
try{const old=JSON.parse(localStorage.getItem(storage)||'[]');entries.forEach(c=>c.checked=old.includes(c.id))}catch(e){one('#local').textContent='此环境仅保留本次勾选'}
entries.forEach(c=>c.onchange=()=>status(true));status(false);
all('.copy').forEach(b=>b.onclick=async()=>{
 const code=b.closest('.snippet').querySelector('pre code'),t=b.querySelector('span');
 try{await navigator.clipboard.writeText(code.textContent);t.textContent='已复制'}
 catch(e){let selection=window.getSelection(),range=document.createRange();range.selectNodeContents(code);selection.removeAllRanges();selection.addRange(range);
 try{t.textContent=document.execCommand('copy')?'已复制':'已选中，请手动复制'}catch(e){t.textContent='已选中，请手动复制'}}
 setTimeout(()=>t.textContent='复制代码',1900)
});
function cleanup(){document.body.classList.remove('single');all('.selected').forEach(el=>el.classList.remove('selected'))}
function printChapter(id){cleanup();menu(false);if(id){document.body.classList.add('single');document.getElementById(id).classList.add('selected')}window.print()}
one('#print').onclick=()=>printChapter();all('.one').forEach(b=>b.onclick=()=>printChapter(b.dataset.only));window.addEventListener('afterprint',cleanup);
function recalc(){
 const a=one('#authors'),b=one('#freq'),x=a.valueAsNumber,y=b.valueAsNumber;
 if(!Number.isFinite(x+y)||!a.checkValidity()||!b.checkValidity()){one('#volume').textContent='—';one('#decomp').textContent='作者数需为 1 至 100000 的整数，人均投稿量在 0 至 10000 之间，保留一位小数。';return}
 const num=v=>Number(v.toFixed(2)).toLocaleString('zh-CN'),v=x*y;
 one('#volume').textContent=num(v)+' 条';one('#decomp').textContent='作者人数贡献 '+num(4*(x-100))+' 条，投稿频次贡献 '+num(x*(y-4))+' 条，合计 '+num(v-400)+' 条（'+num((v-400)/4)+'%）。'
}
all('.equal input').forEach(el=>el.addEventListener('input',recalc));recalc();
})();
