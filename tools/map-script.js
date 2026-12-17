(()=>{const $=i=>document.getElementById(i);
/* ---------- data: embedded copy first, then data/pendency.json if it is newer and passes the same checks ---------- */
let D=JSON.parse($('nb-pendency').textContent);
const sane=j=>{try{return j&&j.schema===1&&typeof j.updated==='string'&&['district','high_court'].every(k=>{const t=j.state_tables[k];return t.rows.length&&t.rows.reduce((s,r)=>s+r.total,0)===t.printed_total&&t.rows.every(r=>j.sources[t.source]&&(r.criminal==null||r.civil+r.criminal===r.total))})&&Object.values(j.national_series).every(a=>a.length&&a.every(p=>j.sources[p.source]))}catch(_){return false}};
const MODE={d:{tier:'district',table:'district',label:'District courts',noun:'district-court'},h:{tier:'high_court',table:'high_court',label:'High Courts',noun:'High Court'}};
let mode='d',paths=[],lift,base,vb,names={},shown=null;
const esc=x=>String(x).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const fmt=n=>n==null?'Not available':n.toLocaleString('en-IN');
const big=(n,r)=>(r?'about ':'')+(n>=1e7?(n/1e7).toFixed(2)+' crore':n>=1e5?(n/1e5).toFixed(2)+' lakh':fmt(n));
const day=s=>new Date(s+'T00:00:00Z').toLocaleDateString('en-IN',{day:'numeric',month:'short',year:'numeric',timeZone:'UTC'});
const ago=s=>Math.max(0,Math.round((Date.now()-Date.parse(s+'T00:00:00Z'))/864e5));
const src=k=>D.sources[k];
const link=(k,ref)=>`<a href="${esc(src(k).url)}" target="_blank" rel="noopener">${esc(src(k).publisher)}</a>`+(ref?` · <a href="${esc(ref)}" target="_blank" rel="noopener">data file</a>`:'');
const pill=k=>`<span class="cm-pill ${src(k).kind}">${src(k).kind==='official'?'Official':src(k).kind==='secondary'?'Secondary':'Reference'}</span>`;
const latest=t=>D.national_series[t].at(-1);
/* ---------- per-shape figures for the current mode ---------- */
function figures(id){const t=D.state_tables[MODE[mode].table],rows=t.rows.filter(r=>r.ids.includes(id));if(!rows.length)return null;
 const sum=k=>rows.some(r=>r[k]==null)?null:rows.reduce((s,r)=>s+r[k],0);
 return{rows,t,total:sum('total'),civil:sum('civil'),criminal:sum('criminal'),key:rows.map(r=>r.name).join('|')}}
const C=['#e2c4c4','#c99a9b','#ad6a6e','#8c464c','#622c31'];
let scale=[];
const IDS=()=>[...new Set(D.state_tables.district.rows.flatMap(r=>r.ids))];
function rescale(){const u=new Map();IDS().forEach(id=>{const f=figures(id);if(f)u.set(f.key,f.total)});scale=[...u.values()].sort((a,b)=>a-b)}
const colour=id=>{const f=figures(id);return f?C[Math.min(4,scale.indexOf(f.total)*5/scale.length|0)]:'#d6d0cf'};
/* ---------- tiles, key, freshness, sources ---------- */
function tiles(){const mk=(t,title,sub)=>{const p=latest(t),on=(mode==='d')===(t==='district')||(mode==='h'&&t!=='district');
 return`<div class="cm-tile${on?' on':''}"><h3>${title}</h3><strong>${big(p.pending,p.rounded)}</strong><small>pending${p.rounded||p.pending<1e5?'':' · '+fmt(p.pending)} · as on ${day(p.as_of)}</small>${p.note?`<em>${esc(p.note)}</em>`:''}<span>${pill(p.source)} ${link(p.source)}</span></div>`};
 $('cm-tiles').innerHTML=mk('district','District courts')+mk('high_court','High Courts (25)')+mk('supreme_court','Supreme Court')}
function chrome(){const m=MODE[mode],t=D.state_tables[m.table],n=ago(t.as_of),stale=n>(D.stale_after_days||60);
 $('cm-m-d').setAttribute('aria-pressed',mode==='d');$('cm-m-h').setAttribute('aria-pressed',mode==='h');
 $('cm-sub').textContent=mode==='d'?'Pending cases in each state’s district and subordinate courts. Hover over or tap a state.':'Pending cases in the High Court that serves each state. The Supreme Court sits in Delhi and serves the whole country, so its figure is in the tile above. Hover over or tap a state.';
 const f=$('cm-fresh');f.className='cm-fresh'+(stale?' warn':'');
 f.innerHTML=`State figures: ${esc(src(t.source).data_source)}, <b>as on ${day(t.as_of)}</b> (${n===0?'today':n===1?'1 day ago':n+' days ago'}), via ${esc(src(t.source).short)}. ${stale?'The daily refresh looks overdue, so these figures may be behind the live NJDG.':''}`;
 $('cm-lo').textContent='Fewer pending · '+fmt(scale[0]);$('cm-hi').textContent='More pending · '+fmt(scale.at(-1));
 $('cm-svg').setAttribute('aria-label','Map of India coloured by pending cases in '+m.label.toLowerCase())}
function sources(){const rows=[];
 const add=(t,lab)=>rows.push(`<tr><td>${lab}</td><td>${fmt(t.printed_total)}</td><td>${day(t.as_of)}</td><td>${link(t.source,t.ref_url)} ${pill(t.source)}<small>${esc(src(t.source).locator)}</small></td></tr>`);
 for(const[k,m]of Object.entries(MODE))add(D.state_tables[m.table],m.label+', state by state');
 for(const[k,m]of Object.entries(MODE)){const t=(D.official_snapshots||{})[m.table];if(t)add(t,m.label+', state by state (Government table)')}
 const L={district:'District courts, India',high_court:'High Courts, India',supreme_court:'Supreme Court'};
 for(const t of Object.keys(L))[...D.national_series[t]].reverse().forEach(p=>rows.push(`<tr><td>${L[t]}</td><td>${big(p.pending,p.rounded)}${p.rounded||p.pending<1e5?'':' ('+fmt(p.pending)+')'}</td><td>${day(p.as_of)}</td><td>${link(p.source,p.ref_url)} ${pill(p.source)}<small>${esc(src(p.source).locator)}${p.note?' '+esc(p.note):''}</small></td></tr>`));
 $('cm-srcbody').innerHTML=rows.join('');
 $('cm-upd').textContent='Data file updated '+day(D.updated)+'.'}
function csv(){const q=x=>'"'+String(x==null?'':x).replace(/"/g,'""')+'"',o=[['scope','court_tier','name','civil','criminal','total_pending','as_of','source','source_url','source_type'].map(q).join(',')];
 for(const[k,m]of Object.entries(MODE)){const t=D.state_tables[m.table];t.rows.forEach(r=>o.push(['state-wise',m.tier,r.name,r.civil,r.criminal,r.total,t.as_of,src(t.source).title,src(t.source).url,src(t.source).kind].map(q).join(',')))}
 for(const[t,a]of Object.entries(D.national_series))a.forEach(p=>o.push(['national',t,'All India',p.civil,p.criminal,p.pending+(p.rounded?' (rounded)':''),p.as_of,src(p.source).title,src(p.source).url,src(p.source).kind].map(q).join(',')));
 return o.join('\n')}
/* ---------- card ---------- */
const box=$('cm-card').parentNode,card=$('cm-card'),svg=$('cm-svg');
function off(){card.hidden=true;lift&&lift.remove();lift=null;shown=null}
function show(id,p,x,y){off();shown=id;const f=figures(id),nm=names[id]||id,m=MODE[mode];
 if(!f){card.innerHTML=`<h3>${esc(nm)}</h3><p>No figure in the source table.</p>`}
 else{const t=f.t,pc=f.total/t.printed_total*100,share=pc<.1?'less than 0.1':pc.toFixed(1),multi=f.rows.length>1;
  const who=mode==='h'?f.rows[0].name:null,also=mode==='h'?f.rows[0].ids.filter(i=>i!==id).map(i=>names[i]):(f.rows[0].ids.length>1&&!multi?f.rows[0].ids.filter(i=>i!==id).map(i=>names[i]):[]);
  card.innerHTML=`<h3>${esc(nm)}</h3>${who?`<small>Served by ${esc(who)}</small>`:''}<strong>${fmt(f.total)}</strong><small>cases pending in ${mode==='h'?'the High Court':'district courts'}</small>`+
  (f.civil!=null&&f.criminal!=null?`<p><b>${fmt(f.civil)}</b>civil · <b>${fmt(f.criminal)}</b>criminal</p>`:`<p>Civil and criminal split not available.</p>`)+
  `<p><b>${share}%</b>of India’s ${m.noun} backlog</p>`+
  (also.length?`<p class="cm-n">${mode==='h'?'Also serves':'Reported with'} ${esc(also.join(', '))}.</p>`:'')+
  (multi?`<p class="cm-n">Adds two rows of the Government table: ${f.rows.map(r=>esc(r.name)+' ('+fmt(r.total)+')').join(' and ')}.</p>`:'')+
  `<p class="cm-n">Source: ${esc(src(t.source).data_source)}, as on ${day(t.as_of)}<br>${esc(src(t.source).short)}</p>`}
 card.hidden=false;card.style.left=Math.max(8,x+250>box.clientWidth?x-250:x+20)+'px';card.style.top=Math.max(8,Math.min(y-40,box.clientHeight-card.offsetHeight-8))+'px';
 if(p){lift=p.cloneNode();['tabindex','role','aria-label'].forEach(a=>lift.removeAttribute(a));lift.setAttribute('class','lift');svg.append(lift)}}
function paint(){rescale();chrome();tiles();sources();paths.forEach(([p,id])=>{p.setAttribute('fill',colour(id));const f=figures(id);p.setAttribute('aria-label',(names[id]||id)+(f?': '+fmt(f.total)+' pending':': no data'))})}
function render(){off();paint()}
/* ---------- map ---------- */
import('https://cdn.jsdelivr.net/npm/@svg-maps/india@2.0.0/+esm').then(({default:M})=>{base=M.viewBox.split(' ').map(Number);vb=[...base];svg.setAttribute('viewBox',M.viewBox);
 M.locations.forEach(l=>{names[l.id]=l.name;const p=document.createElementNS('http://www.w3.org/2000/svg','path');p.setAttribute('d',l.path);p.setAttribute('class','st');p.setAttribute('tabindex','0');p.setAttribute('role','img');
  const at=e=>{const r=box.getBoundingClientRect();show(l.id,p,e.clientX-r.left,e.clientY-r.top)};
  p.addEventListener('pointermove',e=>{if(lift&&shown===l.id){const r=box.getBoundingClientRect(),x=e.clientX-r.left;card.style.left=Math.max(8,x+250>r.width?x-250:x+20)+'px'}else at(e)});
  p.addEventListener('click',at);p.addEventListener('pointerleave',e=>{if(e.pointerType!=='touch')off()});
  p.addEventListener('focus',()=>{const b=p.getBoundingClientRect(),r=box.getBoundingClientRect();show(l.id,p,b.left-r.left+b.width/2,b.top-r.top+b.height/2)});p.addEventListener('blur',off);
  svg.append(p);paths.push([p,l.id])});
 paint();$('cm-load').hidden=true}).catch(()=>{$('cm-load').textContent='The map could not load. Check your internet connection.'});
box.addEventListener('pointerdown',e=>{if(e.pointerType==='touch'&&!e.target.classList.contains('st'))off()});
addEventListener('keydown',e=>{if(e.key==='Escape')off()});
paint();
/* ---------- controls ---------- */
$('cm-m-d').onclick=()=>{mode='d';render()};$('cm-m-h').onclick=()=>{mode='h';render()};
$('cm-dl').onclick=()=>{const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([csv()],{type:'text/csv'}));a.download='court-pendency-with-sources.csv';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),2e3)};
document.querySelectorAll('a[href="#cm-src"]').forEach(a=>a.addEventListener('click',()=>{$('cm-src').open=true}));
document.querySelectorAll('#cmap [data-z]').forEach(b=>b.onclick=()=>{if(!vb)return;const z=+b.dataset.z;if(!z)vb=[...base];else{const w=Math.min(base[2],Math.max(base[2]/5,vb[2]*z)),h=w*base[3]/base[2];vb=[vb[0]+(vb[2]-w)/2,vb[1]+(vb[3]-h)/2,w,h]}off();svg.setAttribute('viewBox',vb.join(' '))});
/* ---------- pick up a newer data file without touching the page ---------- */
fetch('data/pendency.json',{cache:'no-cache'}).then(r=>r.ok?r.json():null).then(j=>{if(!j)return;if(!sane(j)){console.warn('pendency.json failed its checks; keeping the embedded copy');return}if(j.updated>=D.updated){D=j;render()}}).catch(()=>{});
})();
