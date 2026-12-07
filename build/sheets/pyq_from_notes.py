"""Lift the grey PYQ toggles (<toggle color="gray">, lines "- <b>2024 (10 marks):</b> …") out of a fetched notes page.
Usage: python3 -I pyq_from_notes.py <notes page.md> <deck folder>   Writes <deck>/pyq_notes.json: [{ln, title, q:[…]}].
Then map each toggle's line number to topic ids in config.json "pyq_map" (print the list to see which card each belongs to)."""
import json, re, sys, os
L = open(sys.argv[1]).read().split('\n'); out = []
for i, l in enumerate(L):
    if l.strip().startswith('<toggle color="gray">'):
        j = i + 1; qs = []
        while not L[j].strip().startswith('</toggle'):
            t = L[j].strip()
            if t.startswith('- <b>'): qs.append(t[2:])
            j += 1
        out.append({'ln': i + 1, 'title': L[i + 1].strip()[:60], 'q': qs})
json.dump(out, open(os.path.join(sys.argv[2], 'pyq_notes.json'), 'w'), ensure_ascii=False, indent=1)
for o in out:
    for q in o['q']: print(o['ln'], '|', re.sub(r'<[^>]+>', '', q)[:120])
