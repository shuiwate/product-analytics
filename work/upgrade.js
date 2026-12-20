;(function(){
const order=document.getElementById('dated'), map=document.getElementById('map');
function toggleOrder(){
 const exclude=order.checked;
 document.querySelector('#missing').classList.toggle('excluded',exclude);
 document.getElementById('amt').textContent=exclude?'2 行 · 销售额 35':'3 行 · 销售额 70';
}
order.addEventListener('change',toggleOrder);
toggleOrder();
function reveal(){
 if(location.hash==='#map'){map.open=true;}
}
window.addEventListener('hashchange',reveal);
document.querySelectorAll('a[href="#map"]').forEach(el=>el.addEventListener('click',()=>{
 map.open=true;
 document.body.classList.remove('shown');
 document.querySelector('.menu').setAttribute('aria-expanded','false');
}));
reveal();
})();
