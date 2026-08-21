# -*- coding: utf-8 -*-
"""B: 精准语言润色（基于 A 版）—— 只改语言，不动内容/数据/引用"""
import sys, io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

src = r'C:\Users\北岸\.zcode\workspace\default\paper-workbench\data/reviews/main_review_A_revised.txt'
dst = r'C:\Users\北岸\.zcode\workspace\default\paper-workbench\data/reviews/main_review_AB_final.txt'

text = open(src, encoding='utf-8').read()
changes = []

# P1. "bacterial-derived" -> "bacterially derived"（副词修饰分词，语法修正）
old = 'bacterial-derived tryptophan'
new = 'bacterially derived tryptophan'
if old in text:
    text = text.replace(old, new)
    changes.append('P1 语法: "bacterial-derived tryptophan" -> "bacterially derived tryptophan" (§3.3.1)')
else:
    changes.append('!! P1 未找到')

# P2. "increased blastospore-to-hypha transition" -> "promoted blastospore-to-hypha transition"（动词搭配更自然）
old = 'increased blastospore-to-hypha transition'
new = 'promoted blastospore-to-hypha transition'
if old in text:
    text = text.replace(old, new)
    changes.append('P2 搭配: "increased blastospore-to-hypha transition" -> "promoted blastospore-to-hypha transition" (§3.3.1)')
else:
    changes.append('!! P2 未找到')

# P3. "Deletion of OsMep2, OsCph1, and OsPes1 directly linked selected genes to" 
#      -> "Deletion of OsMep2, OsCph1, and OsPes1 established direct links between these genes and"
old = 'Deletion of OsMep2, OsCph1, and OsPes1 directly linked selected genes to polarised growth, sporulation, and pathogenicity in O. sinensis.'
new = 'Deletion of OsMep2, OsCph1, and OsPes1 established direct links between these genes and polarised growth, sporulation, and pathogenicity in O. sinensis.'
if old in text:
    text = text.replace(old, new)
    changes.append('P3 表达: "directly linked selected genes to" -> "established direct links between these genes and" (§3.4.3)')
else:
    changes.append('!! P3 未找到')

# P4. "long development" -> "prolonged development"（与前面 life cycle 避免重复，更精确）
old = 'environmental pressure, long development, and limited availability'
new = 'environmental pressure, prolonged development, and limited availability'
if old in text:
    text = text.replace(old, new)
    changes.append('P4 措辞: "long development" -> "prolonged development" (§1.1)')
else:
    changes.append('!! P4 未找到')

with open(dst, 'w', encoding='utf-8') as f:
    f.write(text)

print('已生成: %s' % dst)
print()
for c in changes:
    print(' -', c)
print()
print('（注：仅 3-4 处精准微调；稿件英文质量高，不做大规模改写）')
