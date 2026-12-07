"""Make one sheet deck's site page: the shared big-card template set up for a single deck, tier filter,
diagrams drawn from the sheet's Mermaid code, and Perry's own notes on words (✎ Note).
Usage: python3 -I make_site.py <deck folder>   Runs build_sheet.py first. Writes <repo>/<slug>/index.html."""
import json, os, subprocess, sys, datetime, html as Hh
HERE = os.path.dirname(os.path.abspath(__file__))
DK = os.path.abspath(sys.argv[1])
CFG = json.load(open(os.path.join(DK, 'config.json'))); SL = CFG['slug']
subprocess.run([sys.executable, '-I', os.path.join(HERE, 'build_sheet.py'), DK], check=True)
D = json.load(open(os.path.join(DK, 'deck.json')))
t = open(os.path.join(HERE, 'template.html')).read().replace('/*CSS_GS3*/', open(os.path.join(HERE, 'gs3_css.css')).read())


def rep(old, new, n=1):
    global t
    assert t.count(old) == n, (t.count(old), old[:80])
    t = t.replace(old, new)


# ---- one deck: IR ----
T_ = Hh.escape(CFG['title'], quote=False)
rep('<title>S&amp;T Flashcards</title>', f'<title>{T_} Flashcards</title>')
rep('<h1 id="title">S&amp;T Flashcards</h1>', f'<h1 id="title">{T_}</h1>')
rep('const DECKS={st:/*DATA*/,env:/*ENVDATA*/};', 'const DECKS={env:/*ENVDATA*/};')
rep('let DK="st"; try{ if(DECKS.env&&localStorage.getItem("deckpick.v1")==="env") DK="env"; }catch(e){}', 'const DK="env";')
rep('const KEY=ENV?"envdeck.v1":"stdeck.v1";', 'const KEY="' + SL + 'deck.v1";\nconst NKEY="' + SL + 'notes.v1"; let NOTES={}; try{ NOTES=JSON.parse(localStorage.getItem(NKEY))||{}; }catch(e){ NOTES={}; }\nlet NM=false;')
rep('const PINKEY=ENV?"envpin.v1":"stpin.v1";', f'const PINKEY="{SL}pin.v1";')
rep('const el=$("#deckbar"); if(!DECKS.env){ el.style.display="none"; return; }\n  if(ENV) document.title="Environment & DM Flashcards";',
    'const el=$("#deckbar"); el.style.display="none"; return;')
# ---- tiers instead of Learn / Answer-ready / Skip ----
rep('const CIRC={g:"🟢",y:"🟡",w:"⚪"}', 'const CIRC={g:"🟢",y:"🟣",w:"🟠"}')
rep('<button data-c="g" title="Learn">🟢</button><button data-c="y" title="Answer-ready">🟡</button><button data-c="w" title="Skip">⚪</button>',
    '<button data-c="g" title="Tier 1: asked 2+ times or in 2024–25">🟢 1</button><button data-c="y" title="Tier 2: asked once, or a big current topic">🟣 2</button><button data-c="w" title="Tier 3: no PYQ">🟠 3</button>')
rep('$("#pinOne").textContent="Keywords · PINCH-FC · PARFREII";', f'$("#pinOne").textContent={json.dumps(CFG["pin_title"], ensure_ascii=False)};')
# ---- sync: own files in the same gist; only where GitHub can be reached (the github.io site) ----
rep('const SK=ENV?"envsync.v1":"stsync.v1", PFX=ENV?"env-dev-":"st-dev-"', f'const SK="{SL}sync.v1", PFX="{SL}-dev-"')
rep('(ENV?["stsync.v1","gs3sync.v3","gs3sync.v1"]:["gs3sync.v3","gs3sync.v1"])', '["envsync.v1","stsync.v1","gs3sync.v3","gs3sync.v1"]')
rep('syncLabel(SY?"Syncing…":"Sync across devices"); if(SY) syncNow();',
    'const CANSYNC=/github\\.io$/.test(location.hostname); if(!CANSYNC){ SY=null; $("#syncBtn").style.display="none"; }\nsyncLabel(SY?"Syncing…":"Sync across devices"); if(SY) syncNow();')
rep('st:toCompact(S.st),at:', 'st:toCompact(S.st),notes:NOTES,at:')
rep('function mergeIn(data){\n', 'function mergeIn(data){\n  mergeNotes(data.notes);\n')
rep('const before=JSON.stringify(S.st)+placeSig();', 'const before=JSON.stringify(S.st)+placeSig()+JSON.stringify(NOTES);')
rep('if(JSON.stringify(S.st)+placeSig()!==before){', 'if(JSON.stringify(S.st)+placeSig()+JSON.stringify(NOTES)!==before){')

# ---- keys: never act on the card while a note box is open or while typing in a text box ----
rep('$("#qmodal").classList.contains("on")) return;', '$("#qmodal").classList.contains("on")||$("#nmodal").classList.contains("on")) return;')
rep('if(e.target.tagName==="SELECT"||e.target.tagName==="INPUT"||e.target.tagName==="SUMMARY") return;', 'if(e.target.tagName==="SELECT"||e.target.tagName==="INPUT"||e.target.tagName==="TEXTAREA"||e.target.tagName==="SUMMARY"||e.target.isContentEditable) return;')
rep('if(e.key==="Escape"){ hideTip(); if($("#hmodal")', 'if(e.key==="Escape"&&$("#nmodal").classList.contains("on")){ $("#nmodal").classList.remove("on"); return; }\n  if(e.key==="Escape"){ hideTip(); if($("#hmodal")')
# extra guard, first thing in the handler: keys typed in any text box or the note box never reach the card
rep('document.addEventListener("keydown",e=>{\n', 'document.addEventListener("keydown",e=>{\n  const ae=document.activeElement, tg=e.target;\n  if((tg&&tg.closest&&tg.closest("#nmodal,textarea,input,select,[contenteditable]"))||(ae&&/^(TEXTAREA|INPUT|SELECT)$/.test(ae.tagName))){ if(e.key==="Escape"&&$("#nmodal").classList.contains("on")) $("#nmodal").classList.remove("on"); return; }\n')
# ---- CSS: diagrams, notes ----
rep('</style>\n</head>', '''.mmdo svg{max-width:100%;height:auto}
pre.mmd{white-space:pre-wrap;font-size:12px;color:var(--ink3)}
.my{text-decoration:underline;text-decoration-style:dotted;text-decoration-color:#2f6fde;text-decoration-thickness:2px;text-underline-offset:3px;background:color-mix(in srgb,#2f6fde 10%,transparent);border-radius:3px;cursor:pointer}
body.nm .rows .rw.s2 .ln{cursor:text;-webkit-user-select:text;user-select:text}
body.nm .rows .rw.s2{outline:1px dashed color-mix(in srgb,#2f6fde 45%,transparent);outline-offset:-1px}
.nmbar{display:none;margin:8px 0 0;padding:8px 10px;border-radius:10px;background:color-mix(in srgb,#2f6fde 12%,transparent);color:var(--ink);font-size:13.5px;line-height:1.45}
body.nm .nmbar{display:block}
.flipback.on{background:#2f6fde;color:#fff;border-color:#2f6fde}
#notefab{position:fixed;z-index:40;display:none;font:inherit;font-size:14px;font-weight:650;background:#2f6fde;color:#fff;border:0;border-radius:999px;padding:8px 14px;box-shadow:var(--shadow)}
#notefab.on{display:block}
#nbox textarea{width:100%;min-height:110px;font:inherit;font-size:16px;padding:10px;border-radius:10px;border:1px solid var(--line);background:var(--card);color:var(--ink)}
#nbox .q{font-size:14px;color:var(--ink2);margin:0 0 8px;padding:6px 10px;border-left:3px solid #2f6fde;background:color-mix(in srgb,#2f6fde 8%,transparent);border-radius:0 8px 8px 0}
.tip .tipact{display:flex;gap:8px;margin-top:8px}
.tip .tipact button{font:inherit;font-size:12.5px;border:1px solid color-mix(in srgb,var(--card) 40%,transparent);background:transparent;color:var(--card);border-radius:8px;padding:3px 10px}
.lost{margin-top:12px;padding:10px 12px;border-radius:10px;border:1px dashed #2f6fde;font-size:13.5px;color:var(--ink2)}
.nl{list-style:none;margin:8px 0 0;padding:0}.nl li{padding:8px 0;border-top:1px solid var(--line);font-size:14px;line-height:1.45}
.nl .w{color:#2f6fde;font-weight:650}.nl .tp{font-size:12px;color:var(--ink3)}
</style>
</head>''')
rep('<div class="modal" id="pmodal"><div class="box wide sheet" id="pbox"></div></div>',
    '<div class="modal" id="pmodal"><div class="box wide sheet" id="pbox"></div></div>\n<div class="modal" id="nmodal"><div class="box wide sheet" id="nbox"></div></div>\n<button id="notefab">＋ Add note</button>')
rep('<button class="linkbtn" id="syncBtn">Sync across devices</button>', '<button class="linkbtn" id="notesBtn">My notes</button>\n    <button class="linkbtn" id="syncBtn">Sync across devices</button>')

# ---- back of card: ✎ Note button and its hint ----
rep('<button class="flipback" id="flipBack">↺ Flip back</button></div></div>`;',
    '<button class="flipback" id="flipBack">↺ Flip back</button> <button class="flipback${NM?" on":""}" id="noteBtn">✎ Note${NM?": on":""}</button><div class="nmbar">Note mode: select words in an open point (or tap one word), then add your note. Tapping won\'t turn points red. Tap ✎ again when done.</div></div></div>`;')
rep('    bindRows(); bindStar(c); if(ENV) markHS();', '    bindRows(); bindStar(c); if(ENV) markHS(); applyNotes(c);\n    $("#noteBtn").onclick=e=>{e.stopPropagation(); setNM(!NM);};')
# row taps: a note word opens the note; in note mode an open point takes a note instead of turning red
rep('const cm=e.target.closest(".cm"); if(cm&&el.classList.contains("s2")){ e.stopPropagation(); showTip(cm); return; } const i=+el.dataset.i; if(el.classList.contains("s2")) toggleRed(i); else step(i);});',
    'const my=e.target.closest(".my"); if(my&&el.classList.contains("s2")){ e.stopPropagation(); showNote(my); return; }\n    if(NM&&el.classList.contains("s2")){ e.stopPropagation(); noteTap(el,e); return; }\n    const cm=e.target.closest(".cm"); if(cm&&el.classList.contains("s2")){ e.stopPropagation(); showTip(cm); return; } const i=+el.dataset.i; if(el.classList.contains("s2")) toggleRed(i); else step(i);});')
rep('document.addEventListener("click",e=>{ if(!e.target.closest(".cm")) hideTip(); });', 'document.addEventListener("click",e=>{ if(!e.target.closest(".cm")&&!e.target.closest(".my")&&!e.target.closest("#tip")) hideTip(); });')
# diagrams: draw the sheet's Mermaid code when a diagram opens
rep('function hsHTML(c,i){ const h=c.payload.hs[i]; return `<div class="from">${strip(c.topic.name)} · hot-spot</div><h3>${h.t}</h3><div class="hsb">${h.b}</div>`; }',
    'function hsHTML(c,i){ const h=c.payload.hs[i]; setTimeout(drawMMD,0); return `<div class="from">${strip(c.topic.name)} · diagram</div><h3>${h.t}</h3><div class="hsb">${h.b}</div>`; }')
rep('Open a point, then tap its highlighted word. The hot-spot opens here.<br><br>This card has ${c.payload.hs.length}.',
    '${c.payload.hs.length?"Open the Diagram point and tap ◆ Diagram. It opens here.":"This card has no diagram."}')
rep('Tap a point to open it, then its highlighted word for the hot-spot. Dotted words explain themselves.<br>Forgot an open point? Tap it to turn it red.<br>',
    'Tap a point to open it. Grey-dotted words explain themselves; blue ones are your notes.<br>Forgot an open point? Tap it to turn it red.<br>')

rep('?` · ${p.hs.length} hot-spot${p.hs.length===1?"":"s"}`', '?` · ${p.hs.length} diagram${p.hs.length===1?"":"s"}`')
rep('`<div class="from">Hot-spots</div>', '`<div class="from">Diagram</div>')
NOTES_JS = r'''
/* ---------- diagrams (Mermaid code from the sheet) ---------- */
let MMDP=null, MMDN=0;
function drawMMD(){ const els=[...document.querySelectorAll("pre.mmd:not([data-done])")]; if(!els.length) return;
  if(!MMDP) MMDP=new Promise((ok,no)=>{ const s=document.createElement("script"); s.src="https://cdnjs.cloudflare.com/ajax/libs/mermaid/11.4.0/mermaid.min.js"; s.onload=ok; s.onerror=no; document.head.appendChild(s); })
    .then(()=>{ mermaid.initialize({startOnLoad:false,securityLevel:"strict",theme:matchMedia("(prefers-color-scheme: dark)").matches?"dark":"default"}); });
  MMDP.then(async()=>{ for(const p of els){ if(p.dataset.done) continue; p.dataset.done="1";
      try{ const {svg}=await mermaid.render("mmd"+(++MMDN),p.textContent); const d=document.createElement("div"); d.className="mmdo"; d.innerHTML=svg; p.replaceWith(d); }catch(e){} } }).catch(()=>{});
}
/* ---------- ✎ Note: Perry's own notes on words, saved on the device and in the sync gist ---------- */
const storeNotes=()=>{ try{localStorage.setItem(NKEY,JSON.stringify(NOTES));}catch(e){} };
function saveNotes(){ storeNotes(); queueSync(); }
function mergeNotes(n){ if(!n) return; Object.entries(n).forEach(([k,o])=>{ const l=NOTES[k]; if(!l||(o.t||0)>(l.t||0)) NOTES[k]=o; }); storeNotes(); }
const liveNotes=cid=>Object.entries(NOTES).filter(([k,o])=>o.c===cid&&!o.del);
const rowText=html=>{ const d=document.createElement("div"); d.innerHTML=html; return d.textContent; };
function setNM(on){ NM=on; document.body.classList.toggle("nm",on); fab(null); render(); toast(on?"Note mode on":"Note mode off"); }
function textNodes(el){ const w=document.createTreeWalker(el,NodeFilter.SHOW_TEXT), a=[]; let n; while((n=w.nextNode())) a.push(n); return a; }
function wrapNote(el,s,e,id){ let pos=0; textNodes(el).forEach(tn=>{ const L=tn.data.length, a=Math.max(s,pos), b=Math.min(e,pos+L);
    if(a<b){ let n=tn; if(a>pos) n=n.splitText(a-pos); if(b<pos+L) n.splitText(b-a); const sp=document.createElement("span"); sp.className="my"; sp.dataset.n=id; n.parentNode.insertBefore(sp,n); sp.appendChild(n); }
    pos+=L; }); }
function findNote(c,o){   /* where the note's words are now: its own point first, then any point of the card */
  const rows=c.payload.rows.filter(r=>"t" in r), txt=rows.map(r=>rowText(r.t));
  const at=(i)=>{ const T=txt[i]; if(T===undefined) return -1; if(T.substr(o.s,o.q.length)===o.q) return o.s; return T.indexOf(o.q); };
  let s=at(o.i); if(s>=0) return [o.i,s];
  for(let i=0;i<txt.length;i++){ s=at(i); if(s>=0) return [i,s]; } return null; }
function applyNotes(c){ const lost=[];
  liveNotes(c.id).forEach(([k,o])=>{ const f=findNote(c,o); if(!f){ lost.push([k,o]); return; }
    const ln=document.querySelector(`.rows .rw.s2[data-i="${f[0]}"] .ln`); if(ln) wrapNote(ln,f[1],f[1]+o.q.length,k); });
  if(lost.length){ const d=document.createElement("div"); d.className="lost";
    d.innerHTML="<b>Your notes whose words changed on the sheet:</b>"+lost.map(([k,o])=>`<div>“${esc(o.q)}”: ${esc(o.n)} <button class="linkbtn" data-ed="${k}">Edit</button></div>`).join("");
    const rs=document.querySelector(".rows"); if(rs){ rs.after(d); d.querySelectorAll("[data-ed]").forEach(b=>b.onclick=e=>{e.stopPropagation(); editNote(b.dataset.ed);}); } } }
function selIn(el){ const s=getSelection(); if(!s||s.isCollapsed||!s.rangeCount) return null; const r=s.getRangeAt(0); const ln=el.querySelector(".ln");
  if(!ln||!ln.contains(r.startContainer)||!ln.contains(r.endContainer)) return null; return [ln,r]; }
function offsets(ln,r){ const p=document.createRange(); p.setStart(ln,0); p.setEnd(r.startContainer,r.startOffset); let s=p.toString().length, q=r.toString();
  const lead=q.length-q.trimStart().length; s+=lead; q=q.trim(); return [s,q]; }
function wordAt(e){ let rg=null; if(document.caretRangeFromPoint) rg=document.caretRangeFromPoint(e.clientX,e.clientY);
  else if(document.caretPositionFromPoint){ const p=document.caretPositionFromPoint(e.clientX,e.clientY); if(p){ rg=document.createRange(); rg.setStart(p.offsetNode,p.offset); } }
  if(!rg||rg.startContainer.nodeType!==3) return null; const tn=rg.startContainer, T=tn.data; let a=rg.startOffset, b=a; const W=/[\p{L}\p{N}'’%₹$.-]/u;
  while(a>0&&W.test(T[a-1])) a--; while(b<T.length&&W.test(T[b])) b++; while(b>a&&/[.\-]/.test(T[b-1])) b--; if(a===b) return null;
  const r=document.createRange(); r.setStart(tn,a); r.setEnd(tn,b); return r; }
function noteTap(el,e){ const i=+el.dataset.i; let sr=selIn(el), ln=el.querySelector(".ln"), r;
  if(sr) r=sr[1]; else{ r=wordAt(e); if(!r||!ln.contains(r.startContainer)) return; }
  const [s,q]=offsets(ln,r); if(!q) return; getSelection().removeAllRanges(); fab(null); newNote(i,s,q); }
function fab(pos){ const b=$("#notefab"); if(!pos){ b.classList.remove("on"); return; } b.style.left=Math.max(8,Math.min(pos.x,innerWidth-140))+"px"; b.style.top=Math.max(8,Math.min(pos.y,innerHeight-130))+"px"; b.classList.add("on"); }
document.addEventListener("selectionchange",()=>{ if(!NM||!S.back){ fab(null); return; } const s=getSelection(); if(!s||s.isCollapsed||!s.rangeCount){ fab(null); return; }
  const r=s.getRangeAt(0), el=(r.startContainer.nodeType===3?r.startContainer.parentElement:r.startContainer).closest(".rw.s2"); if(!el||!selIn(el)){ fab(null); return; }
  const b=r.getBoundingClientRect(); fab({x:b.left,y:b.bottom+8}); });
$("#notefab").addEventListener("pointerdown",e=>e.preventDefault());
$("#notefab").onclick=e=>{ e.stopPropagation(); const s=getSelection(); if(!s||!s.rangeCount) return; const r=s.getRangeAt(0);
  const el=(r.startContainer.nodeType===3?r.startContainer.parentElement:r.startContainer).closest(".rw.s2"); if(!el) return;
  const ln=el.querySelector(".ln"), [st,q]=offsets(ln,r); s.removeAllRanges(); fab(null); if(q) newNote(+el.dataset.i,st,q); };
function newNote(i,s,q){ noteSheet(null,{c:curId(),i,s,q,n:""}); }
function editNote(k){ hideTip(); noteSheet(k,NOTES[k]); }
function noteSheet(k,o){ $("#nbox").innerHTML=`<h3>${k?"Your note":"Add a note"}</h3><div class="q">${esc(o.q)}</div><textarea id="nTxt" placeholder="Your note on these words">${esc(o.n||"")}</textarea>
   <div class="row" style="justify-content:flex-end;margin-top:10px">${k?'<button class="btn miss" style="flex:0 0 auto" id="nDel">Delete</button>':""}<button class="btn ghost" id="nCancel">Cancel</button><button class="btn got" style="flex:0 0 auto" id="nSave">Save</button></div>`;
  $("#nmodal").classList.add("on"); const nt=$("#nTxt"); ["keydown","keypress","keyup"].forEach(ev=>nt.addEventListener(ev,e=>{ e.stopPropagation(); if(ev==="keydown"&&e.key==="Escape") $("#nmodal").classList.remove("on"); })); setTimeout(()=>nt.focus(),50);
  $("#nCancel").onclick=()=>$("#nmodal").classList.remove("on");
  $("#nSave").onclick=()=>{ const n=$("#nTxt").value.trim(); if(!n){ $("#nTxt").focus(); return; }
    const id=k||("n"+Date.now().toString(36)+Math.random().toString(36).slice(2,5)); NOTES[id]=Object.assign({},o,{n,t:Date.now(),del:0});
    saveNotes(); $("#nmodal").classList.remove("on"); render(); toast("Note saved"); };
  if(k) $("#nDel").onclick=()=>{ NOTES[k]={c:o.c,t:Date.now(),del:1}; saveNotes(); $("#nmodal").classList.remove("on"); render(); toast("Note deleted"); }; }
$("#nmodal").onclick=e=>{ if(e.target.id==="nmodal") $("#nmodal").classList.remove("on"); };
function showNote(x){ const k=x.dataset.n, o=NOTES[k]; if(!o) return; const t=$("#tip");
  if(TIPEL===x&&t.classList.contains("on")){ hideTip(); return; }
  TIPEL=x; t.innerHTML=esc(o.n).replace(/\n/g,"<br>")+`<div class="tipact"><button id="tEd">Edit</button></div>`; t.classList.add("on");
  $("#tEd").onclick=e=>{ e.stopPropagation(); editNote(k); };
  const r=x.getBoundingClientRect(), w=t.offsetWidth, h=t.offsetHeight;
  let left=Math.min(Math.max(12,r.left),window.innerWidth-w-12), top=r.bottom+6; if(top+h>window.innerHeight-90) top=Math.max(8,r.top-h-6);
  t.style.left=left+"px"; t.style.top=top+"px"; }
$("#notesBtn").onclick=()=>{ const all=Object.entries(NOTES).filter(([k,o])=>!o.del&&cards[o.c]);
  const order=Object.keys(cards); all.sort((a,b)=>order.indexOf(a[1].c)-order.indexOf(b[1].c)||(a[1].t-b[1].t));
  const plainList=all.map(([k,o])=>`${strip(cards[o.c].topic.name)} · "${o.q}": ${o.n}`).join("\n");
  $("#pbox").innerHTML=`<h3>My notes (${all.length})</h3>${all.length?`<ul class="nl">${all.map(([k,o])=>`<li><div class="tp">${esc(strip(cards[o.c].topic.name))}</div><span class="w">${esc(o.q)}</span>: ${esc(o.n)} <button class="linkbtn" data-go="${o.c}">Go to card</button></li>`).join("")}</ul>`:"<p>No notes yet. On the back of a card, tap ✎ Note, then select words in an open point.</p>"}
   <div class="row" style="justify-content:flex-end;margin-top:12px">${all.length?'<button class="btn ghost" id="nCopy">Copy all</button>':""}<button class="btn" style="flex:0 0 auto" id="nClose">Close</button></div>`;
  $("#pmodal").classList.add("on"); $("#nClose").onclick=()=>$("#pmodal").classList.remove("on");
  if(all.length) $("#nCopy").onclick=async()=>{ try{ await navigator.clipboard.writeText(plainList); toast("Copied"); }catch(e){ toast("Couldn't copy here"); } };
  $("#pbox").querySelectorAll("[data-go]").forEach(b=>b.onclick=()=>{ const id=b.dataset.go; let p=S.queue.indexOf(id);
    if(p<0){ S.subj="all"; S.topic=cards[id].topic.id; buildQueue(); p=0; } S.pos=p; S.back=true; R=null; save(); $("#pmodal").classList.remove("on"); render(); window.scrollTo(0,0); }); };
'''
rep('$("#progBtn").textContent="Progress by "+UNIT;\nrender();', NOTES_JS + '$("#progBtn").textContent="Progress by "+UNIT;\nrender();')

enc = lambda x: json.dumps(x, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
t = t.replace('/*ENVDATA*/', enc(D)).replace('/*BUILD*/', 'updated ' + os.environ.get('BUILD_DATE', datetime.date.today().strftime('%-d %b %Y')))
out = os.path.join(HERE, '..', '..', SL, 'index.html'); os.makedirs(os.path.dirname(out), exist_ok=True)
open(out, 'w').write(t)
print('page', len(t.encode()) // 1024, 'KB')
