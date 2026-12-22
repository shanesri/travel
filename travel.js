// fill trip facts from trips.js (single source of truth: days / budget / dates / peak)
(function(){
  const slug=document.body.dataset.slug;if(!slug)return;
  const t=(window.TRIPS||[]).find(x=>x.slug===slug)||(window.SOMEDAY||[]).find(x=>x.slug===slug);if(!t)return;
  const M=['ม.ค.','ก.พ.','มี.ค.','เม.ย.','พ.ค.','มิ.ย.','ก.ค.','ส.ค.','ก.ย.','ต.ค.','พ.ย.','ธ.ค.'];
  const n=x=>Number(x).toLocaleString('en-US');
  const F={
    days:()=>typeof t.days==='number'?t.days+' วัน':t.days,
    k:()=>'~'+Math.round(t.cost/1000)+'k',
    whenY:()=>{let w=String(t.when).replace(/\s*\(.*\)\s*$/,'');return /\d{4}/.test(w)?w:w+' '+t.year},
    startLbl:()=>{const d=new Date(t.start+'T00:00:00+07:00');return 'เริ่ม '+(String(t.when).startsWith('~')?'~':'')+d.getDate()+' '+M[d.getMonth()]},
    price:()=>String(t.price).replace(/\s*฿.*$/,''),
    peak:()=>t.peak,
    costFull:()=>'~'+n(t.cost)+' ฿',
    pp2:()=>'~'+n(Math.round(t.cost/2)),
    total:()=>'~'+n(t.budgetMin)+' – '+n(t.budgetMax)+' ฿',
    pp:()=>'ตกคนละ ~'+n(Math.floor(t.budgetMin/2))+' – '+n(Math.floor(t.budgetMax/2))+' บาท',
  };
  document.querySelectorAll('[data-t]').forEach(el=>{const k=el.dataset.t;
    if(k==='start'){el.dataset.countdown=t.start;return}
    if(F[k]){const v=F[k]();if(v!=null&&!/undefined|NaN/.test(v))el.textContent=v}});
})();
// tap Chinese names to copy (paste into Didi / Apple Maps)
(function(){
  const toast=document.createElement('div');toast.className='toast';document.body.appendChild(toast);
  function show(t){toast.textContent=t;toast.classList.add('on');clearTimeout(show.t);show.t=setTimeout(()=>toast.classList.remove('on'),1400)}
  document.querySelectorAll('span.zh').forEach(el=>{
    el.classList.add('copy');el.title='แตะเพื่อก๊อป';
    el.addEventListener('click',e=>{e.preventDefault();e.stopPropagation();
      const t=el.textContent.split('·')[0].trim();
      (navigator.clipboard?navigator.clipboard.writeText(t):Promise.reject()).then(()=>show('ก๊อปแล้ว: '+t)).catch(()=>show(t));});
  });
  const exp=document.getElementById('expand');
  if(exp)exp.addEventListener('click',()=>{const d=[...document.querySelectorAll('details.day')];const open=!d.every(x=>x.open);d.forEach(x=>x.open=open);exp.textContent=open?'ย่อทุกวัน':'ขยายทุกวัน'});
  const f=document.getElementById('field');
  if(f){let on=false;try{on=localStorage.getItem('field')==='1'}catch(e){}
    const set=v=>{document.body.classList.toggle('field',v);f.setAttribute('aria-pressed',v);try{localStorage.setItem('field',v?'1':'0')}catch(e){}};
    set(on);f.addEventListener('click',()=>set(f.getAttribute('aria-pressed')!=='true'));}
  // countdown
  document.querySelectorAll('[data-countdown]').forEach(el=>{
    const d=Math.ceil((new Date(el.dataset.countdown+'T00:00:00+07:00')-Date.now())/864e5);
    el.textContent=d>1?'อีก '+d+' วัน':d===1?'พรุ่งนี้!':d>=-10?'กำลังเที่ยว':'';
  });
})();
// v2 pages: tabs are built from the <section class="zone" data-tab="…"> blocks on the page
// (add/remove a section and its tab follows; emoji comes from the section's .ze sticker)
(function(){
  const zones=[...document.querySelectorAll('section.zone[id]')];if(zones.length<2)return;
  const nav=document.createElement('nav');nav.className='jump';nav.setAttribute('aria-label','ไปหมวด');
  const ol=document.createElement('ol');nav.appendChild(ol);
  const links=zones.map(z=>{const li=document.createElement('li'),a=document.createElement('a');a.href='#'+z.id;
    const e=z.querySelector('.ze'),cs=getComputedStyle(z);a.style.setProperty('--z',cs.getPropertyValue('--z'));a.style.setProperty('--zs',cs.getPropertyValue('--zs'));
    a.innerHTML=(e?'<span class="je" aria-hidden="true">'+e.textContent+'</span>':'')+'<span></span>';
    a.lastChild.textContent=z.dataset.tab||(z.querySelector('h2')?.firstChild?.textContent||z.id).trim();
    li.appendChild(a);ol.appendChild(li);return a});
  zones[0].before(nav);
  // desktop: arrows when tabs overflow, mouse wheel scrolls sideways, drag to scroll
  const mk=(c,t)=>{const b=document.createElement('button');b.type='button';b.className='jarr '+c;b.textContent=t;b.setAttribute('aria-label',c==='l'?'แท็บก่อนหน้า':'แท็บถัดไป');nav.appendChild(b);
    b.addEventListener('click',()=>ol.scrollBy({left:(c==='l'?-1:1)*ol.clientWidth*.7,behavior:'smooth'}));return b};
  mk('l','‹');mk('r','›');
  const edge=()=>{nav.classList.toggle('can-l',ol.scrollLeft>2);nav.classList.toggle('can-r',ol.scrollLeft+ol.clientWidth<ol.scrollWidth-2)};
  ol.addEventListener('scroll',edge,{passive:true});addEventListener('resize',edge);edge();
  ol.addEventListener('wheel',e=>{if(ol.scrollWidth<=ol.clientWidth||Math.abs(e.deltaX)>Math.abs(e.deltaY))return;e.preventDefault();ol.scrollLeft+=e.deltaY},{passive:false});
  let dx=null,moved=false;
  ol.addEventListener('pointerdown',e=>{if(e.pointerType!=='mouse'||ol.scrollWidth<=ol.clientWidth)return;dx={x:e.clientX,l:ol.scrollLeft};moved=false});
  addEventListener('pointermove',e=>{if(!dx)return;const d=e.clientX-dx.x;if(Math.abs(d)>4){moved=true;ol.classList.add('drag')}if(moved)ol.scrollLeft=dx.l-d});
  addEventListener('pointerup',()=>{dx=null;setTimeout(()=>ol.classList.remove('drag'))});
  ol.addEventListener('click',e=>{if(moved){e.preventDefault();e.stopPropagation();moved=false}},true);
  ol.addEventListener('dragstart',e=>e.preventDefault());
  const set=a=>{links.forEach(x=>x.removeAttribute('aria-current'));a.setAttribute('aria-current','true');ol.scrollTo({left:a.offsetLeft-ol.clientWidth/2+a.clientWidth/2,behavior:'smooth'})};
  const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting)set(links[zones.indexOf(e.target)])}),{rootMargin:'-40% 0px -55% 0px'});
  zones.forEach(z=>io.observe(z));
  addEventListener('scroll',()=>{if(innerHeight+scrollY>=document.documentElement.scrollHeight-4)set(links[links.length-1])},{passive:true});
  const openHash=()=>{const el=document.getElementById(location.hash.slice(1));if(el&&el.tagName==='DETAILS')el.open=true};
  addEventListener('hashchange',openHash);openHash();
})();
