# -*- coding: utf-8 -*-
import zipfile, re, sys, io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

p = r'D:\桌面\综述\期刊要求\重订稿\重订稿_投稿前修订_NLM引用版.docx'
with zipfile.ZipFile(p) as z:
    xml = z.read('word/document.xml').decode('utf-8', errors='replace')

# 检查异常属性
print('=== 异常属性检查 ===')
print('vanish 出现:', xml.count('vanish'))
print('white 颜色:', len(re.findall(r'w:val="FFFFFF"', xml)))
print('无内容段落(空 <w:p/>):', xml.count('<w:p/>'))
print('w:ins 修订插入:', xml.count('<w:ins'))
print('w:del 修订删除:', xml.count('<w:del'))
print('sectPr 分节:', xml.count('<w:sectPr'))
print('br page break:', xml.count('w:type="page"'))
print()

# 检查 Normal 样式
try:
    styles = z.read('word/styles.xml').decode('utf-8', errors='replace')
    m = re.search(r'<w:style [^>]*w:styleId="Normal".*?</w:style>', styles, re.S)
    if m:
        print('Normal 样式定义:', m.group(0)[:400])
    else:
        print('Normal 样式: 未找到显式定义')
except Exception as e:
    print('styles.xml 读取失败:', e)

print()
# 检查 document.xml 里第一个段落
first_p = re.search(r'<w:p>.*?</w:p>', xml, re.S)
if first_p:
    print('第一段 XML:', first_p.group(0)[:500])
