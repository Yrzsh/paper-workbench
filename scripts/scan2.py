# -*- coding: utf-8 -*-
"""精确定位：引用前最近的非空格字符"""
import re, sys, io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

text = open(r'C:\Users\北岸\.zcode\workspace\default\paper-workbench\data/reviews/main_review_AB_final.txt', encoding='utf-8').read()
body = text.split('References')[0]

ref_re = re.compile(r'\(((?:[\d\s,\u2013\u2014;]|Supplementary Table S\d+)+)\)')

move_need = []   # 句点在括号前，需移动
ok_done = []     # 括号后已有句点（或非句末）
other = []       # 其他情况

for m in ref_re.finditer(body):
    num = m.group(1)
    # 括号前最近的非空格字符
    j = m.start() - 1
    while j >= 0 and body[j] in ' \t':
        j -= 1
    ch_before = body[j] if j >= 0 else ''
    # 括号后下一个非空格字符
    k = m.end()
    while k < len(body) and body[k] in ' \t':
        k += 1
    ch_after = body[k] if k < len(body) else '<END>'
    line = body[:m.start()].count('\n') + 1

    if ch_before == '.':
        move_need.append((line, ch_after, num[:35]))
    else:
        other.append((line, ch_before, ch_after, num[:35]))

print('需移动句点的引用: %d 处' % len(move_need))
print()
for line, ch_after, num in move_need:
    print('  行 %d 后接%r | %s' % (line, ch_after, num))

print()
print('=== 其他（无需移动或需人工检查）===')
for line, ch_before, ch_after, num in other:
    print('  行 %d 前%r 后%r | %s' % (line, ch_before, ch_after, num))
