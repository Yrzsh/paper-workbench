# -*- coding: utf-8 -*-
"""Batch-verify DOIs via CrossRef API for citation support bank."""
import json, io, time, urllib.request, urllib.parse

DOIS = [l.strip() for l in io.open(r'C:\Users\北岸\.zcode\workspace\default\paper-workbench\data\refs\dois.txt', encoding='utf-8') if l.strip()]
OUT = {}

HEADERS = {'User-Agent': 'PaperSpineCitationCheck/1.0 (mailto:student@example.edu)'}

def fetch(doi):
    url = 'https://api.crossref.org/works/' + urllib.parse.quote(doi)
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode('utf-8'))

for i, doi in enumerate(DOIS):
    try:
        d = fetch(doi)
        m = d['message']
        title = (m.get('title') or [''])[0]
        year = None
        for k in ('published-print', 'published-online', 'issued', 'created'):
            if m.get(k) and m[k].get('date-parts'):
                year = m[k]['date-parts'][0][0]
                break
        cont = (m.get('container-title') or [''])
        container = cont[0] if cont else ''
        OUT[doi] = {'title': title, 'year': year, 'journal': container, 'ok': True}
        print(f"[{i+1}/{len(DOIS)}] {year} | {container[:40]} | {title[:60]}")
    except Exception as e:
        OUT[doi] = {'ok': False, 'error': str(e)}
        print(f"[{i+1}/{len(DOIS)}] FAIL {doi}: {e}")
    time.sleep(0.4)

with open(r'C:\Users\北岸\.zcode\workspace\default\paper-workbench\data\refs\_doi_verified.json', 'w', encoding='utf-8') as f:
    json.dump(OUT, f, ensure_ascii=False, indent=1)
ok = sum(1 for v in OUT.values() if v.get('ok'))
print(f"\nOK: {ok}/{len(DOIS)}")
