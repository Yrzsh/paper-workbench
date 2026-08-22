# -*- coding: utf-8 -*-
"""NLM 引用格式修正：引用移到句尾标点之后（35 处）"""
import re, sys, io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

src = r'C:\Users\北岸\.zcode\workspace\default\paper-workbench\data/reviews/main_review_AB_final.txt'
dst = r'C:\Users\北岸\.zcode\workspace\default\paper-workbench\data/reviews/main_review_final_NLM.txt'

text = open(src, encoding='utf-8').read()
body, rest = text.split('References', 1)

# 匹配：句点 + 空格 + (数字引用/补充表引用)
pattern = re.compile(r'\.\s*(\((?:\d[\d\s,\u2013\u2014;]*|Supplementary Table S\d+)\))')

count = 0
def repl(m):
    global count
    count += 1
    return ' %s.' % m.group(1)

new_body = pattern.sub(repl, body)

# 手工修正 2 处含字母的复合引用
fixes = [
    ('. (21\u201324, 27\u201334, 70\u201372, 81, 87; Supplementary Table S4)', ' (21\u201324, 27\u201334, 70\u201372, 81, 87; Supplementary Table S4).'),
    ('. (15, 16; Supplementary Table S5)', ' (15, 16; Supplementary Table S5).'),
]
for old, new in fixes:
    if old in new_body:
        new_body = new_body.replace(old, new)
        count += 1
    else:
        print('!! 未找到:', old)
print('替换引用数:', count)

with open(dst, 'w', encoding='utf-8') as f:
    f.write(new_body + 'References' + rest)

# 验证：重新扫描是否还有句点在括号前
print()
print('=== 验证 ===')
body2 = new_body
ref_re = re.compile(r'\(((?:[\d\s,\u2013\u2014;]|Supplementary Table S\d+)+)\)')
still = 0
for m in ref_re.finditer(body2):
    j = m.start() - 1
    while j >= 0 and body2[j] in ' \t':
        j -= 1
    if j >= 0 and body2[j] == '.':
        still += 1
        line = body2[:m.start()].count('\n') + 1
        print('  仍需处理 行%d: %s' % (line, m.group(1)[:30]))
print('剩余未修正:', still)

# 检查括号后是否有句点（应 35+1=36 处括号后跟句点或句点换行）
after_ok = 0
for m in ref_re.finditer(body2):
    k = m.end()
    while k < len(body2) and body2[k] in ' \t':
        k += 1
    if k < len(body2) and body2[k] == '.':
        after_ok += 1
print('括号后直接跟句点的引用数:', after_ok)
print('已生成: %s' % dst)
