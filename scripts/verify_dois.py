# -*- coding: utf-8 -*-
"""用 Crossref API 验证 DOI 真实性与标题/期刊匹配度"""
import json, sys, io, time, urllib.request, urllib.error

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

dois = [l.strip() for l in open(r'C:\Users\北岸\.zcode\workspace\default\paper-workbench\data/refs/dois.txt', encoding='utf-8') if l.strip()]

results = []
for i, doi in enumerate(dois):
    url = 'https://api.crossref.org/works/' + urllib.request.quote(doi)
    req = urllib.request.Request(url, headers={'User-Agent': 'citation-audit/1.0 (mailto:test@example.com)'})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            data = json.loads(r.read().decode('utf-8'))['message']
            title = (data.get('title') or [''])[0]
            container = (data.get('container-title') or [''])[0]
            year = None
            for k in ('published-print', 'published-online', 'issued'):
                if data.get(k) and data[k].get('date-parts'):
                    year = data[k]['date-parts'][0][0]
                    break
            authors = data.get('author', [])
            first_author = (authors[0].get('family', '') if authors else '')
            results.append((doi, 'OK', year, first_author, container, title))
    except urllib.error.HTTPError as e:
        results.append((doi, 'HTTP %d' % e.code, '', '', '', ''))
    except Exception as e:
        results.append((doi, 'ERR: %s' % e, '', '', '', ''))
    time.sleep(0.35)  # 限速

with open(r'C:\Users\北岸\.zcode\workspace\default\paper-workbench\data/refs/crossref_results.json', 'w', encoding='utf-8') as f:
    json.dump(results, f, ensure_ascii=False, indent=1)

ok = sum(1 for r in results if r[1] == 'OK')
print('DOI 总数: %d | 验证成功: %d | 失败: %d' % (len(results), ok, len(results) - ok))
print()
for r in results:
    status = r[1]
    if status == 'OK':
        print('OK   %s' % r[0])
        print('      %s | %s (%s) | %s' % (r[2], r[4], r[3], r[5][:90]))
    else:
        print('FAIL %s -> %s' % (r[0], status))
