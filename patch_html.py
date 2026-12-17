import re, json, sys
src='/mnt/user-data/attachments/84792fa3-00fc-5991-ab23-485c952a8208/df669d18-NyayBharat_Final__1__1.html'
out='/home/claude/nyaybharat/NyayBharat_Final.html'
h=open(src,encoding='utf-8').read()
def rep(a,b,count=1):
    global h
    assert h.count(a)==count,(h.count(a),a[:80])
    h=h.replace(a,b)

# 1. markup
a=h.index('<section id="cmap"'); b=h.index('</section>',a)+len('</section>')
data=open('data/pendency.json',encoding='utf-8').read()
json.loads(data); assert '</' not in data
markup='''<section id="cmap" aria-labelledby="cm-h"><div class="wrap">
<h2 id="cm-h">India’s pending court cases, state by state</h2>
<p class="cm-sub" id="cm-sub">Hover over or tap a state.</p>
<div class="cm-modes" role="group" aria-label="Which courts to show"><button type="button" id="cm-m-d" aria-pressed="true">District courts</button><button type="button" id="cm-m-h" aria-pressed="false">High Courts &amp; Supreme Court</button></div>
<div class="cm-tiles" id="cm-tiles" aria-live="polite"></div>
<div class="cm-box"><svg id="cm-svg" role="group" aria-label="Map of India coloured by pending cases"></svg><div id="cm-card" hidden></div><p id="cm-load">Loading the map…</p>
<div class="cm-zoom"><button type="button" data-z=".75" aria-label="Zoom in">+</button><button type="button" data-z="1.333" aria-label="Zoom out">−</button><button type="button" data-z="0" aria-label="Reset zoom">↺</button></div></div>
<div class="cm-key"><span id="cm-lo">Fewer pending</span><i></i><span id="cm-hi">More pending</span></div>
<p class="cm-fresh" id="cm-fresh"></p>
<details class="cm-src" id="cm-src" open><summary>Where these numbers come from</summary>
<p>Every figure is a count of <b>pending</b> cases from the National Judicial Data Grid (NJDG). The daily numbers are NJDG readings saved each day by <a href="https://github.com/knowmoreindia/njdg-data" target="_blank" rel="noopener">Know More India</a> (open data, CC BY 4.0, “from National Judicial Data Grid data”), refreshed every night at 12:00 AM IST. “Official” means the Government’s own document, kept here for comparison. “Secondary” means a dataset, news report or tracker quoting NJDG; check it against the live <a href="https://njdg.ecourts.gov.in/" target="_blank" rel="noopener">NJDG</a>.</p>
<div class="cm-tw"><table><thead><tr><th scope="col">Figure</th><th scope="col">Pending cases</th><th scope="col">As on</th><th scope="col">Source</th></tr></thead><tbody id="cm-srcbody"></tbody></table></div>
<p class="cm-note"><button type="button" id="cm-dl">Download all of this as CSV</button> <span id="cm-upd"></span></p>
</details>
</div></section>
<script type="application/json" id="nb-pendency">'''+data+'''</script>'''
h=h[:a]+markup+h[b:]

# 2. footer attribution
rep('Map data: <a href="https://blogs.ecourtsindia.com/2026/11/15/district-court-case-status-india-all-states/">eCourtsIndia</a> (private, unofficial), 15 Nov 2026. Shapes: MapSVG, CC BY 4.0.',
    'Court data: National Judicial Data Grid, daily readings by Know More India (CC BY 4.0). <a href="#cm-src">Sources and dates</a> are listed under the map. Shapes: MapSVG, CC BY 4.0.')

# 3. script
s=h.index('<script>\n(()=>{const $=i=>document.getElementById(i);\n/* name, total records'); e=h.index('</script>',s)+len('</script>')
js=open('tools/map-script.js',encoding='utf-8').read()
assert '</script' not in js
h=h[:s]+'<script>\n'+js+'</script>'+h[e:]

# 4. css (replace the old key rule block with an extended one, keep everything else)
css='''<style>
.cm-modes{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 14px}.cm-modes button{background:#fff;color:#231a19;border:1px solid #d9c6c3;border-radius:6px;padding:.65rem 1.2rem;cursor:pointer;font:500 .95rem var(--sans)}.cm-modes button:hover{border-color:#231a19}.cm-modes button[aria-pressed=true]{background:#231a19;color:#fff;border-color:#231a19}.cm-modes button:focus-visible,.cm-zoom button:focus-visible,#cm-dl:focus-visible,.cm-src summary:focus-visible{outline:2px solid #231a19;outline-offset:2px}
.cm-tiles{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin:0 0 14px}
.cm-tile{background:#fff;border:1px solid #d9c6c3;border-radius:10px;padding:14px 16px;display:flex;flex-direction:column;gap:2px;transition:border-color .2s,box-shadow .2s}
.cm-tile.on{border-color:#231a19;box-shadow:0 0 0 1px #231a19}
.cm-tile h3{margin:0;font:400 .95rem var(--sans);color:#6d5b59}.cm-tile strong{font:400 1.9rem/1.15 var(--serif)}.cm-tile small{color:#6d5b59}.cm-tile em{font-size:.78rem;color:#6d5b59;font-style:normal;margin-top:4px}.cm-tile span{margin-top:8px;font-size:.8rem}
.cm-tile a,.cm-src a{color:#231a19}
.cm-pill{display:inline-block;font-size:.7rem;font-weight:600;letter-spacing:.03em;padding:.12rem .5rem;border-radius:99px;margin-right:6px;vertical-align:1px}
.cm-pill.official{background:#dcefe2;color:#1b5133}.cm-pill.secondary{background:#fbe6c2;color:#6b4200}.cm-pill.reference{background:#e6e2f0;color:#3d3560}
.cm-fresh{font-size:.85rem;color:#4d3f3d;margin:12px 0 0}.cm-fresh.warn{border-left:3px solid #b3541e;padding-left:10px}
#cm-card small{display:block}#cm-card .cm-n{font-size:.76rem;color:#6d5b59}#cm-card p b{display:inline;font-size:1rem}
#cm-svg .st:focus{outline:none}#cm-svg .st:focus-visible{stroke:#231a19;stroke-width:1.6}
.cm-src{margin-top:22px;background:#fff;border:1px solid #d9c6c3;border-radius:10px;padding:14px 18px;font-size:.88rem}.cm-src summary{cursor:pointer;font:400 1.15rem var(--serif)}.cm-src p{max-width:70ch}
.cm-tw{overflow-x:auto}.cm-src table{border-collapse:collapse;width:100%;min-width:640px}.cm-src th,.cm-src td{text-align:left;vertical-align:top;padding:.55rem .6rem;border-top:1px solid #eadcd9}.cm-src th{font-weight:600;color:#6d5b59;font-size:.78rem;text-transform:uppercase;letter-spacing:.05em}.cm-src td small{display:block;color:#6d5b59;margin-top:2px}
#cm-dl{background:#fff;color:#231a19;border:1px solid #d9c6c3;border-radius:6px;padding:.5rem .9rem;cursor:pointer;font:inherit}#cm-dl:hover{background:#f5ecea}
@media(max-width:760px){.cm-tiles{grid-template-columns:none;grid-auto-flow:column;grid-auto-columns:84%;overflow-x:auto;scroll-snap-type:x mandatory;padding-bottom:6px}.cm-tile{scroll-snap-align:start}.cm-modes button{flex:1 1 140px}}
#cmap{scroll-margin-top:90px}
</style>
'''
rep('</style>\n<style>.langs[hidden]','</style>\n'+css+'<style>.langs[hidden]')
open(out,'w',encoding='utf-8').write(h)
print('written',len(h))
