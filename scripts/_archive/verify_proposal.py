# -*- coding: utf-8 -*-
import sys, io
from docx import Document

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

doc = Document(r'D:\桌面\综述\期刊要求\重订稿\CRIB选题预申请_整理版.docx')
paras = [p.text for p in doc.paragraphs if p.text.strip()]

print('段落数:', len(paras))
full = '\n'.join(paras)
print('总字符数:', len(full))
print()

# 结构完整性检查
checks = [
    ('提案标题', 'Topic Proposal for Pre-Approval' in full),
    ('暂定标题', 'Strain Improvement of Hirsutella sinensis' in full),
    ('标题词数标注', '12 of 15 words' in full),
    ('作者占位', 'COMPLETE BEFORE SENDING' in full),
    ('摘要(222词标注)', '222 of 250 words' in full),
    ('重要性声明(85词标注)', '85 of 100 words' in full),
    ('Rationale', 'Rationale, scope, and distinction' in full),
    ('拟议章节', 'Proposed main sections' in full),
    ('近期文献(8条)', '8 of 5-10' in full),
    ('文献条数', len([l for l in paras if l.startswith(('1. ', '2. ', '3. ', '4. ', '5. ', '6. ', '7. ', '8. '))])),
    ('主要图说明', 'Proposed major figure' in full),
    ('作者专长', 'Author expertise' in full),
]
for label, v in checks:
    print(('✓' if v else '✗'), label, '' if isinstance(v, bool) else '(%d 条)' % v)

print()
print('=== 8 条文献年份核对（应为 2024-2026）===')
for l in paras:
    if l[:2] in ('1.', '2.', '3.', '4.', '5.', '6.', '7.', '8.'):
        import re
        year = re.search(r'(\d{4});', l)
        print('  ', l[:70], '| 年份:', year.group(1) if year else '?')
