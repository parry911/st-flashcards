"""Save a Notion fetch result (the JSON file the tool saved, or its text) as page.md, and its inline comments as comments.json.
Usage: python3 -I save_fetch.py <saved fetch file> <deck folder>"""
import json, re, sys, os, html
s = open(sys.argv[1]).read()
try:
    d = json.loads(s); t = json.loads(d[0]['text'])['text'] if isinstance(d, list) else d.get('text', s)
except Exception:
    t = s
open(os.path.join(sys.argv[2], 'page.md'), 'w').write(t)
cm = {m.group(1): html.unescape(re.sub(r'<[^>]+>', '', m.group(2)))
      for m in re.finditer(r'<discussion id="discussion://[^"]*/([0-9a-f-]+)".*?<comment[^>]*>(.*?)</comment>', t, re.S)}
json.dump(cm, open(os.path.join(sys.argv[2], 'comments.json'), 'w'), ensure_ascii=False, indent=1)
print('page', len(t), 'chars | comments', len(cm))
