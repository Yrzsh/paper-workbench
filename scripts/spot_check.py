# -*- coding: utf-8 -*-
"""抽查无 DOI 参考文献的真实性"""
import json, sys, io, time, urllib.request, urllib.parse, urllib.error

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# (正文中的引用编号, 检索词)
queries = {
    33: 'immune defenses ghost moth Hepialus xiaojinensis Ophiocordyceps sinensis infection',
    41: 'two novel glycoside hydrolase family 18 chitinases Hirsutella sinensis',
    49: 'Agrobacterium tumefaciens-mediated transformation insertional mutagenesis medicinal fungus Cordyceps militaris',
    48: 'Genome sequence of the insect pathogenic fungus Cordyceps militaris valued traditional Chinese medicine',
}

for refno, q in queries.items():
    url = 'https://api.crossref.org/works?rows=3&query.bibliographic=' + urllib.parse.quote(q)
    req = urllib.request.Request(url, headers={'User-Agent': 'audit/1.0 (mailto:t@e.com)'})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            d = json.loads(r.read().decode('utf-8'))
        items = d.get('message', {}).get('items', [])
        print('=== Ref %d ===' % refno)
        for it in items:
            print('  DOI: %s | %s | %s | %s' % (
                it.get('DOI'),
                (it.get('container-title') or [''])[0][:45],
                it.get('issued', {}).get('date-parts', [''])[0][0],
                (it.get('title') or [''])[0][:80]))
    except Exception as e:
        print('Ref %d ERR: %s' % (refno, e))
    time.sleep(0.3)
