# -*- coding: utf-8 -*-
"""Append C034/C035/C048 BibTeX from CrossRef."""
import io, time, re, urllib.request, urllib.parse, sys

DOIS = {
    'C034': '10.1186/s12864-020-07209-2',
    'C035': '10.1186/s12864-024-10785-2',
    'C048': '10.1080/07388551.2025.2495280',
}
H = {'User-Agent': 'PaperSpineBib/1.0 (mailto:student@example.edu)'}

def clean(b):
    b = re.sub(r'<i>', '\\textit{', b)
    b = re.sub(r'</i>', '}', b)
    b = re.sub(r'<[^>]+>', '', b)
    return b

entries = []
for k, d in DOIS.items():
    try:
        url = 'https://api.crossref.org/works/' + urllib.parse.quote(d) + '/transform/application/x-bibtex'
        req = urllib.request.Request(url, headers=H)
        raw = urllib.request.urlopen(req, timeout=30).read().decode('utf-8')
        b = clean(raw).strip()
        b = re.sub(r'@\w+\{[^,]+', '@article{' + k, b, count=1)
        entries.append(b)
        print('OK', k, len(b), file=sys.stderr)
    except Exception as e:
        print('FAIL', k, repr(e), file=sys.stderr)
    time.sleep(0.4)

with io.open('C:/Users/北岸/.zcode/workspace/default/paper-workbench/data/paper_rewriting_output/final_paper/references.bib', 'a', encoding='utf-8') as f:
    f.write('\n\n' + '\n\n'.join(entries) + '\n')

print('appended:', len(entries))
