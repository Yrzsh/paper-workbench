# -*- coding: utf-8 -*-
"""C: 摘要/意义声明字数统计 + 格式细节核查"""
import re, sys, io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

import sys as _sys
SRC = _sys.argv[1] if len(_sys.argv) > 1 else r'C:\Users\北岸\.zcode\workspace\default\paper-workbench\data\reviews\main_review.txt'
text = open(SRC, encoding='utf-8').read()
lines = text.split('\n')

def wc(s):
    return len([w for w in s.split() if w.strip()])

# 提取 Abstract（"Abstract" 之后到 "Keywords" 之前）
abstract = ''
for i, l in enumerate(lines):
    if l.strip() == 'Abstract':
        j = i + 1
        buf = []
        while j < len(lines) and not lines[j].strip().startswith('Keywords'):
            buf.append(lines[j].strip())
            j += 1
        abstract = ' '.join(buf).strip()
        break

print('=== 字数统计 ===')
print('Abstract 词数: %d (CRIB 限制 250)' % wc(abstract))
print()

# Statement of Significance
sig = ''
for i, l in enumerate(lines):
    if 'Statement of Significance' in l:
        j = i + 1
        buf = []
        while j < len(lines) and lines[j].strip() and not lines[j].strip().startswith('1.'):
            buf.append(lines[j].strip())
            j += 1
        sig = ' '.join(buf).strip()
        break
print('Statement of Significance 词数: %d (限制 100)' % wc(sig))
print()

# 关键词
kw_line = [l for l in lines if l.strip().startswith('Keywords')]
print('关键词行:', kw_line[0][:200] if kw_line else '未找到')
print()

# 格式检查
print('=== 格式细节核查 ===')
# 0. 正文段（排除 References 列表，避免年份括号/列表序号污染引用统计）
body = text.split('References')[0]
# 1. 引用格式：圆括号 vs 方括号
paren_cites = re.findall(r'\([\d\s,\u2013-]{2,}\)', body)
bracket_cites = re.findall(r'\[[\d\s,\u2013-]{2,}\]', body)
print('1. 正文圆括号引用 (1-3, 9) 出现: %d 次 | 方括号引用: %d 次' % (len(paren_cites), len(bracket_cites)))

# 2. -ise/-ize 拼写一致性
ise = len(re.findall(r'\boptimis\w*\b|\bstandardis\w*\b|\bcharacteris\w*\b|\bvisualis\w*\b|\bcategoris\w*\b', text))
ize = len(re.findall(r'\boptimiz\w*\b|\bstandardiz\w*\b|\bcharacteriz\w*\b|\bvisualiz\w*\b|\bcategoriz\w*\b', text))
print('2. -ise 拼写: %d 处 | -ize 拼写: %d 处' % (ise, ize))

# 3. 占位符统计
for ph in ['[COMPLETE', '[Insert', 'TODO', 'XXX', 'placeholder']:
    n = len(re.findall(re.escape(ph), text, re.I))
    if n:
        print('3. 占位符 "%s": %d 处' % (ph, n))

# 4. 全角/半角 & 特殊字符
fullwidth = len(re.findall(r'[\uff00-\uffef]', text))
print('4. 全角字符: %d 个 (英文稿件应为 0)' % fullwidth)

# 5. 连字/断词
print('5. 数字表达式抽查:', re.findall(r'\d+(?:\.\d+)?\s*[x\u00d7]\s*10\^?\d+', text))

# 6. 每段引用是否都有对应 (统计正文引用点数量)
cite_markers = re.findall(r'\([^)]*[\d\u2013-]+[^)]*\)', body)
print('6. 正文引用点数量: %d' % len(cite_markers))
