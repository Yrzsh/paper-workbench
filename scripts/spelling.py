# -*- coding: utf-8 -*-
import re, sys, io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

import sys as _sys
SRC = _sys.argv[1] if len(_sys.argv) > 1 else r'C:\Users\北岸\.zcode\workspace\default\paper-workbench\data\reviews\main_review.txt'
text = open(SRC, encoding='utf-8').read()

print('=== 所有 iz/ise 词族出现情况 ===')
pairs = ['optimise/optimize', 'standardise/standardize', 'characterise/characterize',
         'visualise/visualize', 'categorise/categorize', 'analyse/analyze',
         'organise/organize', 'prioritise/prioritize', 'recognise/recognize',
         'minimise/minimize', 'maximise/maximize', 'emphasise/emphasize',
         'specialise/specialize', 'utilise/utilize', 'summarise/summarize']

for pair in pairs:
    ise, ize = pair.split('/')
    n_ise = len(re.findall(r'\b' + ise + r'[a-z]*\b', text))
    n_ize = len(re.findall(r'\b' + ize + r'[a-z]*\b', text))
    if n_ise or n_ize:
        print('%-28s -ise: %2d   -ize: %2d' % (pair, n_ise, n_ize))
        if n_ize:
            for m in re.finditer(r'\b' + ize + r'[a-z]*\b', text):
                line = text[:m.start()].count('\n') + 1
                print('      -> 行 %d: ...%s...' % (line, text[max(0,m.start()-60):m.end()+60].replace('\n',' ')))
