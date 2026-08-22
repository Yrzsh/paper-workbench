# -*- coding: utf-8 -*-
import json, sys, io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

with open(r'C:\Users\北岸\.zcode\workspace\default\paper-workbench\journal-research/cr41.json', encoding='utf-8') as f:
    d = json.load(f)
items = d.get('message', {}).get('items', [])
print('命中', len(items))
for it in items:
    print('DOI:', it.get('DOI'))
    print('  title:', (it.get('title') or [''])[0][:110])
    print('  container:', (it.get('container-title') or [''])[0])
    print('  year:', it.get('issued', {}).get('date-parts'))
