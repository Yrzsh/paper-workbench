# -*- coding: utf-8 -*-
import io, re

import sys as _sys
_BIB = _sys.argv[1] if len(_sys.argv) > 2 else r'C:\Users\北岸\.zcode\workspace\default\paper-workbench\data\paper_rewriting_output\final_paper\references.bib'
_TEX = _sys.argv[2] if len(_sys.argv) > 2 else r'C:\Users\北岸\.zcode\workspace\default\paper-workbench\data\paper_rewriting_output\final_paper\main.tex'
bib = io.open(_BIB, encoding='utf-8').read()
keys = re.findall(r'@article\{([A-Z0-9]+),', bib)

tex = io.open(_TEX, encoding='utf-8').read()
cites = re.findall(r'\\cite\{([^}]+)\}', tex)
used = set()
for c in cites:
    for k in c.split(','):
        used.add(k.strip())

missing = used - set(keys)
unused = set(keys) - used
report = []
report.append('bib entries: %d' % len(keys))
report.append('used in tex (%d): %s' % (len(used), ', '.join(sorted(used))))
report.append('MISSING in bib: %s' % (', '.join(sorted(missing)) if missing else 'NONE'))
report.append('in bib but unused: %s' % (', '.join(sorted(unused)) if unused else 'NONE'))
io.open(r'C:\Users\北岸\.zcode\workspace\default\paper-workbench\data\refs\_citecheck.txt', 'w', encoding='utf-8').write('\n'.join(report))
print('done')
