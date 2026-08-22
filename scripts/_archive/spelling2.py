# -*- coding: utf-8 -*-
import re, sys, io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

text = open(r'C:\Users\北岸\.zcode\workspace\default\paper-workbench\data/reviews/main_review.txt', encoding='utf-8').read()

print('=== 所有 -ize/-ised/-izing 结尾单词 ===')
hits = []
for m in re.finditer(r'\b[a-zA-Z]+ize[a-z]*\b', text):
    hits.append((m.group(0), text[:m.start()].count('\n') + 1))
if hits:
    for w, line in hits:
        print('  行 %d: %s' % (line, w))
else:
    print('  无')

print()
print('=== 所有 -ise 结尾单词（-ise 词族抽样）===')
hits2 = []
for m in re.finditer(r'\b[a-zA-Z]+ise[a-z]*\b', text):
    hits2.append((m.group(0), text[:m.start()].count('\n') + 1))
seen_w = set()
for w, line in hits2:
    if w not in seen_w:
        seen_w.add(w)
        print('  %s (行 %d)' % (w, line))
