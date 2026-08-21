# -*- coding: utf-8 -*-
"""Supplement citation pool with recent (2023+) verified literature via CrossRef search."""
import json, io, time, urllib.request, urllib.parse

QUERIES = [
    ('protoplast fusion fungi breeding', 2023),
    ('Hirsutella sinensis', 2023),
    ('Cordyceps militaris fermentation optimization', 2023),
    ('Ganoderma protoplast fusion', 2023),
    ('Ophiocordyceps sinensis', 2023),
    ('Paecilomyces hepiali', 2023),
    ('fungal protoplast regeneration', 2023),
    ('Cordyceps nucleoside adenosine polysaccharide', 2023),
    ('edible mushroom strain improvement breeding', 2023),
    ('fusant identification molecular markers fungi', 2023),
]

HEADERS = {'User-Agent': 'PaperSpineCiteSupplement/1.0 (mailto:student@example.edu)'}
OUT = []

def search(q, year):
    url = ('https://api.crossref.org/works?query=' + urllib.parse.quote(q)
           + f'&filter=from-pub-date:{year}-01-01,type:journal-article'
           + '&rows=6&select=DOI,title,issued,container-title')
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode('utf-8'))

for q, year in QUERIES:
    try:
        d = search(q, year)
        items = d['message']['items']
        for it in items:
            doi = it.get('DOI')
            title = (it.get('title') or [''])[0]
            container = (it.get('container-title') or [''])
            cont = container[0] if container else ''
            yr = None
            if it.get('issued') and it['issued'].get('date-parts'):
                yr = it['issued']['date-parts'][0][0]
            OUT.append({'doi': doi, 'title': title, 'journal': cont, 'year': yr, 'query': q})
            print(f"{yr} | {cont[:38]} | {title[:58]} | {doi}")
    except Exception as e:
        print(f"QUERY FAIL {q}: {e}")
    time.sleep(0.5)

with open(r'C:\Users\北岸\.zcode\workspace\default\paper-workbench\data\refs\_supplement_results.json', 'w', encoding='utf-8') as f:
    json.dump(OUT, f, ensure_ascii=False, indent=1)
print(f"\nTotal collected: {len(OUT)}")
