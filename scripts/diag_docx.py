# -*- coding: utf-8 -*-
import zipfile, os, sys, io, re

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

p = r'D:\桌面\综述\期刊要求\重订稿\重订稿_投稿前修订_NLM引用版.docx'
print('文件存在:', os.path.exists(p))
print('文件大小:', os.path.getsize(p))

with zipfile.ZipFile(p) as z:
    names = z.namelist()
    print('zip 内文件数:', len(names))
    xml = z.read('word/document.xml').decode('utf-8', errors='replace')
    print('document.xml 大小:', len(xml))
    print('段落 <w:p> 数:', xml.count('<w:p>'))
    print('文本 <w:t> 数:', xml.count('<w:t>'))
    # 提取可见文本量
    text = re.sub(r'<[^>]+>', '', xml)
    text = re.sub(r'\s+', ' ', text)
    print('可见文本字符数:', len(text))
    print()
    print('开头 300 字符:')
    print(text[:300])
