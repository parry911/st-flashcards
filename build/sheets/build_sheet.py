"""Big cards from a learning sheet: one card per topic block of a Notion sheet page (methodology doc, section 4 shape).
Usage: python3 -I build_sheet.py <deck folder>   (the folder holds config.json, page.md, comments.json, optional pyq_notes.json)
Every word on a card is Perry's, cut and placed, never reworded. Writes <deck>/deck.json and a coverage report."""
import json, re, hashlib, html as H, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
DK = os.path.abspath(sys.argv[1])
CFG = json.load(open(os.path.join(DK, 'config.json')))
from inline import chars, snap, plain, render
from tree import parse

L = open(os.path.join(DK, 'page.md')).read().split('\n')
a = L.index('<content>') + 1
b = [i for i, l in enumerate(L) if l.strip() == '</content>'][0]
T = parse(L, a, b)
CM = json.load(open(os.path.join(DK, 'comments.json')))
TIER = {'green': 'g', 'pink': 'y', 'orange': 'w'}
TIERNAME = {'g': 'Tier 1', 'y': 'Tier 2', 'w': 'Tier 3'}
missing = []
used_lines = set()   # page line numbers that reached the deck (coverage check)


def cmtext(d):
    v = CM.get(d)
    if not v:
        missing.append(d); return None
    return v


class Card:
    def __init__(s): s.cm = {}; s.cmk = {}; s.hs = []

    def html(s, txt):
        C = snap(chars(txt))
        for x in C:
            d = x['cm']
            if d and d not in s.cmk:
                t = cmtext(d)
                if t is None: x['cm'] = None; continue
                k = str(len(s.cm)); s.cm[k] = H.escape(t, quote=False); s.cmk[d] = k
        return C

    def out(s, C): return render(C, s.cmk)


LAB = re.compile(r'^([^:<]{1,40}):\s*')


def labels_of(txt):
    """Perry's inner labels ("IR: … · IS: …") joined by ·, when there are two or more."""
    p = plain(chars(txt))
    segs = [x.strip() for x in p.split(' · ')]
    labs = [x.split(':', 1)[0].strip() for x in segs if ':' in x and len(x.split(':', 1)[0].strip()) <= 30 and len(x.split(':', 1)[0].split()) <= 4]
    return labs if len(labs) >= 2 else []


def build_topic(sec, tier, t):
    title = t['title']
    m = re.match(r'^<span color="([a-z]+)">(.*?)</span>(.*)$', title)
    col, nm = (m.group(1), (m.group(2) + m.group(3)).strip()) if m else (None, title.strip())
    nm = re.sub(r'\s+', ' ', nm)
    circ = TIER.get(col) or tier
    used_lines.update({t['ln'], t['ln'] + 1})
    card = Card(); out = []

    def pt(txt, cue=None):
        C = card.html(txt)
        o = {'t': card.out(C).strip()}
        if cue: o['h'] = H.escape(cue, quote=False)
        out.append(o)

    def sec_(name): out.append({'sec': H.escape(name, quote=False)})

    kids = t['kids']; i = 0
    # anchor: the first italic line
    if kids and kids[0]['k'] == 'p' and kids[0]['x'].startswith('<i>'):
        sec_('Anchor'); pt(kids[0]['x']); used_lines.add(kids[0]['ln']); i = 1
    loose = False
    while i < len(kids):
        x = kids[i]
        if x['k'] == 'p' and x['x'].startswith('```mermaid'):
            j = i + 1; code = []
            while kids[j]['x'] != '```': code.append(kids[j]['x']); used_lines.add(kids[j]['ln']); j += 1
            used_lines.update({x['ln'], kids[j]['ln']})
            code_txt = '\n'.join(code).replace('\\$', '$')
            k = len(card.hs)
            card.hs.append({'t': 'Diagram', 'b': f'<pre class="mmd">{H.escape(code_txt, quote=False)}</pre>'})
            sec_('Diagram'); out.append({'t': f'<button class="hs chipx" data-h="{k}">Diagram</button>'})
            i = j + 1; continue
        if x['k'] != 'li': raise Exception(f'line {x["ln"]}: {x["k"]} {x.get("x", "")[:60]}')
        used_lines.add(x['ln'])
        txt = x['x']; m = LAB.match(txt); kd = x.get('kids', [])
        if kd and not m:   # "Significance", "Issues (below potential)": a part with labelled points
            sec_(plain(chars(txt)).strip())
            for y in kd:
                used_lines.add(y['ln'])
                if y.get('kids'): raise Exception(f'line {y["ln"]}: third level')
                ym = LAB.match(y['x'])
                pt(y['x'], ym.group(1).strip() if ym else None)
            loose = False
        elif m:   # "Overview: …", "Fixes (same labels): IR: … · IS: …"
            lab = m.group(1).strip(); rest = txt[m.end():]
            inner = labels_of(rest)
            sec_(plain(chars(lab)))
            pt(rest, ' · '.join(inner) if inner else None)
            for y in kd:
                used_lines.add(y['ln'])
                ym = LAB.match(y['x'])
                pt(y['x'], ym.group(1).strip() if ym else None)
            loose = False
        else:   # a short block's facts line, no label
            if not loose: sec_('Facts'); loose = True
            pt(txt)
            for y in kd: used_lines.add(y['ln']); pt(y['x'])
        i += 1
    sid = CFG['slug'] + '-' + re.sub(r'[^a-z0-9]+', '-', plain(chars(nm)).lower()).strip('-')
    payload = {'id': sid + ':big', 'big': 1, 'path': [], 'roles': [], 'rows': out, 'hs': card.hs, 'cm': card.cm}
    payload['v'] = hashlib.md5(json.dumps([r.get('t', r.get('sec')) for r in out], ensure_ascii=False).encode()).hexdigest()[:6]
    top = {'id': sid, 'subj': sec, 'name': card.out(card.html(nm)), 'cards': [payload], 'circle': circ, 'group': TIERNAME[circ]}
    return top


# ---- keys box: intro line, frames and doctrine words, each syllabus line's topic map ----
PINCM = {}; _pk = {}


def keyhtml(txt):
    C = snap(chars(txt))
    for x in C:
        d = x['cm']
        if d and d not in _pk:
            t = cmtext(d)
            if t is None: x['cm'] = None; continue
            _pk[d] = 'k' + str(len(PINCM)); PINCM[_pk[d]] = H.escape(t, quote=False)
    return render(C, _pk)


intro = T[0]; assert intro['k'] == 'p'; used_lines.add(intro['ln'])
frames = T[1]; used_lines.update({frames['ln'], frames['ln'] + 1})
fl = []
for y in frames['kids']:
    used_lines.add(y['ln'])
    m = LAB.match(y['x'])
    fl.append(f'<li><span><b>{H.escape(m.group(1), quote=False)}:</b> {keyhtml(y["x"][m.end():])}</span></li>' if m else f'<li><span>{keyhtml(y["x"])}</span></li>')
keys = [[H.escape(plain(chars(frames['title'])), quote=False), '<ul class="keys">' + ''.join(fl) + '</ul>']]

subjects = []; tops = []; maps = []
for n, s in enumerate(T[2:], 1):
    assert s['k'] == 'tog' and s['h'] == 'h2'; used_lines.update({s['ln'], s['ln'] + 1})
    sid = f's{n:02d}'; subjects.append({'id': sid, 'name': H.escape(s['title'], quote=False)})
    tier = None
    for x in s['kids']:
        if x['k'] == 'p' and x['x'].startswith('Tier 1:'):
            used_lines.add(x['ln'])
            rows = ''.join(f'<li><span>{keyhtml(r.strip())}</span></li>' for r in x['x'].split('<br />'))
            maps.append(f'<li><span><b>{H.escape(s["title"], quote=False)}</b></span></li>' + rows)
        elif x['k'] == 'p' and x['x'].startswith('<b>Tier'):
            used_lines.add(x['ln'])
            tier = {'1': 'g', '2': 'y', '3': 'w'}[re.match(r'<b>Tier (\d)', x['x']).group(1)]
        elif x['k'] == 'tog' and x['h'] == 'h3':
            tops.append(build_topic(sid, tier, x))
        else:
            raise Exception(f'line {x["ln"]}: unexpected {x["k"]}')
keys.append(['Topic map · each syllabus line', '<ul class="keys">' + ''.join(maps) + '</ul>'])
pin = {'kw': keyhtml(intro['x']), 'cm': PINCM, 'keys': keys}


# ---- PYQs: from the grey PYQ toggles of the broader notes page (pyq_notes.json, made by pyq_from_notes.py), word for word, onto the star.
# config "pyq_map": toggle line number -> list of topic ids (without the slug prefix); "pyq_skip": line numbers to leave out
PMAP = {int(k): v for k, v in CFG.get('pyq_map', {}).items()}
SKIP = set(CFG.get('pyq_skip', []))
byid = {t['id']: t for t in tops}
placed = 0; unmapped = []
PQ = os.path.join(DK, 'pyq_notes.json')
for o in (json.load(open(PQ)) if os.path.exists(PQ) else []):
    if o['ln'] in SKIP: continue
    if o['ln'] not in PMAP: unmapped.append(o['ln']); continue
    for k in PMAP[o['ln']]:
        L_ = byid[CFG['slug'] + '-' + k].setdefault('pyq', [])
        for q in o['q']:
            h = render(chars(q), {})
            if h not in L_: L_.append(h); placed += 1
def _yr(q):
    m = re.search(r'(\d{4})', q); return -int(m.group(1)) if m else 0
for t in tops:
    if 'pyq' in t: t['pyq'].sort(key=_yr)
D = {'subjects': subjects, 'topics': tops, 'pin': pin, 'notion': 'https://app.notion.com/p/' + CFG['notion_id'],
     'title': H.escape(CFG['title'], quote=False), 'img': {}}
D['subtitle'] = f"{CFG['paper']} · {len(subjects)} syllabus lines · {len(tops)} topics · one big card per topic"
json.dump(D, open(os.path.join(DK, 'deck.json'), 'w'), ensure_ascii=False)

# ---- report ----
content = [i + 1 for i in range(a, b) if L[i].strip() and not L[i].strip().startswith('</toggle')]
left = [n for n in content if n not in used_lines]
pts = sum(sum(1 for r in t['cards'][0]['rows'] if 't' in r) for t in tops)
print('sections', len(subjects), '| topics', len(tops), '| points', pts, '| diagrams', sum(len(t['cards'][0]['hs']) for t in tops),
      '| comments', sum(len(t['cards'][0]['cm']) for t in tops) + len(PINCM))
print('by tier', {TIERNAME[k]: sum(1 for t in tops if t['circle'] == k) for k in 'gyw'})
print('missing comment texts', len(missing))
print('PYQs placed', placed, 'on', sum(1 for t in tops if t.get('pyq')), 'cards | unmapped PYQ toggles', unmapped)
print('page lines not on the deck', len(left), [L[n - 1].strip()[:70] for n in left][:10])
