# -*- coding: utf-8 -*-
import io, re

text = io.open('C:/Users/北岸/.zcode/workspace/default/paper-workbench/data/paper_rewriting_output/final_paper/main.tex', encoding='utf-8').read()
lines = text.split('\n')

# strip comments
text_nc = re.sub(r'(?<!\\)%.*', '', text)
stack = []
for i, ch in enumerate(text_nc):
    if ch == '{':
        stack.append(i)
    elif ch == '}':
        if stack:
            stack.pop()
        else:
            print('EXTRA } at char', i)

def linenum(pos):
    return text_nc.count('\n', 0, pos) + 1

print('unbalanced opens:', len(stack))
for pos in stack[-15:]:
    line = linenum(pos)
    start = max(0, pos - 60)
    print(f'  line {line}: ...{text_nc[start:pos+1]}')
