# -*- coding: utf-8 -*-
import json, sys, io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

with open(r'C:\Users\北岸\.zcode\workspace\default\paper-workbench\data/refs/crossref_lo.json', encoding='utf-8') as f:
    d = json.load(f)
items = d.get('message', {}).get('items', [])
print('命中', len(items))
for it in items:
    print('---')
    print('DOI:', it.get('DOI'))
    print('title:', (it.get('title') or [''])[0])
    print('container:', (it.get('container-title') or [''])[0])
    au = it.get('author', [])
    print('author:', '; '.join(a.get('family','') for a in au[:4]))
    print('year:', it.get('issued', {}).get('date-parts'))
