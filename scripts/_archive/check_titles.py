# -*- coding: utf-8 -*-
import sys, io
from docx import Document

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

doc = Document(r'D:\桌面\综述\期刊要求\重订稿\重订稿_投稿前修订_NLM引用版.docx')
paras = [p.text for p in doc.paragraphs if p.text.strip()]

print('=== 表格标题段落（应含 Table 1.-4.）===')
for p in paras:
    if p.strip().startswith('Table ') or p.strip().startswith('Figure Captions'):
        print('  ✓', p.strip()[:80])

print()
print('=== 文档最后 10 段（图注区）===')
for p in paras[-10:]:
    print('  ', p.strip()[:80])
