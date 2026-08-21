# -*- coding: utf-8 -*-
import json, sys, io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

for path, label in [(r'C:\Users\北岸\.zcode\workspace\default\paper-workbench\skill-research/ps_search.json', 'papershine'),
                    (r'C:\Users\北岸\.zcode\workspace\default\paper-workbench\skill-research/nw_search.json', 'nature writing skill')]:
    with open(path, encoding='utf-8') as f:
        d = json.load(f)
    print('==== %s total=%s ====' % (label, d['total_count']))
    for it in d['items']:
        desc = (it.get('description') or '').replace('\n', ' ')[:110]
        print('%5d* | %s | %s' % (it['stargazers_count'], it['full_name'], desc))
    print()
