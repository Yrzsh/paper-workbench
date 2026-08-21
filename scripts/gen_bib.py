# -*- coding: utf-8 -*-
"""Regenerate references.bib: fix key replacement + strip HTML tags."""
import io, time, re, urllib.request, urllib.parse

DOIS = {
    'C030': '10.1080/07388551.2018.1531820', 'C031': '10.1080/21501203.2018.1442132',
    'C032': '10.1016/j.scitotenv.2020.142548', 'C076': '10.3389/fphar.2024.1428216',
    'C004': '10.1007/s10482-025-02172-y', 'C039': '10.3390/foods12142796',
    'C038': '10.3897/mycokeys.127.173361', 'C040': '10.3389/fimmu.2022.977528',
    'C074': '10.3897/imafungus.17.171084', 'C005': '10.1007/s00449-021-02611-w',
    'C015': '10.1155/2017/2520347', 'C029': '10.3389/fmicb.2018.01157',
    'C007': '10.3390/cimb46090629', 'C008': '10.1007/s11274-021-03084-5',
    'C009': '10.1007/s11274-020-02835-0', 'C020': '10.1007/s11274-009-0162-8',
    'C071': '10.3389/fmicb.2023.1280420', 'C001': '10.3390/jof9111072',
    'C025': '10.1007/s00253-011-3693-5', 'C006': '10.1007/s10529-020-02958-2',
    'C027': '10.3390/jof12020132', 'C073': '10.3390/jof11030219',
    'C013': '10.1186/s13568-020-01039-x', 'C014': '10.1128/genomea.00606-16',
    'C068': '10.1093/gbe/evaa112', 'C021': '10.36036/mr.29.2.2020.116254',
    'C022': '10.1615/intjmedmushr.v7.i12.250', 'C023': '10.1093/jimb/kuaf037',
    'C003': '10.1186/s12934-024-02343-y', 'C016': '10.1007/s10068-014-0062-z',
    'C018': '10.1016/j.ijbiomac.2024.131198', 'C052': '10.1007/s12010-016-2020-0',
    'C056': '10.1371/journal.pone.0284486', 'C011': '10.1371/journal.pone.0270776',
    'C012': '10.3390/biology13080632', 'C017': '10.1016/j.ijbiomac.2016.08.002',
    'C043': '10.1186/s12866-026-04944-6', 'C033': '10.1186/s12864-015-1269-y',
    'C060': '10.3389/fmicb.2026.1818098',
}

HEADERS = {'User-Agent': 'PaperSpineBib/1.0 (mailto:student@example.edu)'}

def clean(bib):
    # strip HTML tags: <i> -> \textit{, </i> -> }
    bib = re.sub(r'<i>', r'\\textit{', bib)
    bib = re.sub(r'</i>', r'}', bib)
    bib = re.sub(r'<[^>]+>', '', bib)  # any remaining tags
    return bib

def fetch_bibtex(doi):
    url = 'https://api.crossref.org/works/' + urllib.parse.quote(doi) + '/transform/application/x-bibtex'
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode('utf-8')

BIB, FAILS = [], []
for key, doi in DOIS.items():
    try:
        bib = clean(fetch_bibtex(doi)).strip()
        # replace citation key with regex (works for single-line and multi-line)
        bib = re.sub(r'@\w+\{[^,]+', '@article{' + key, bib, count=1)
        BIB.append(bib)
        print(f"OK {key} ({len(bib)} chars)")
    except Exception as e:
        FAILS.append((key, doi, str(e)))
        print(f"FAIL {key} {doi}: {e}")
    time.sleep(0.4)

with open('C:/Users/北岸/.zcode/workspace/default/paper-workbench/data/paper_rewriting_output/final_paper/references.bib', 'w', encoding='utf-8') as f:
    f.write('% Generated via CrossRef API from verified citation_support_bank.md subset\n')
    f.write('% Keys correspond to Candidate IDs in citation_support_bank.md\n\n')
    f.write('\n\n'.join(BIB))
    f.write('\n')

print(f"\nOK: {len(BIB)}/{len(DOIS)}, FAILS: {FAILS}")
