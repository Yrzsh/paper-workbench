# 中文文献录入（CNKI / 万方 → BibTeX）

> 工作台未直连 CNKI/万方，中文文献通过「导出题录 → 转换 → 合并」三步进入参考文献清单。

## 步骤

1. **CNKI 导出**：在知网检索结果勾选文献 → 导出与分析 → 导出文献 → 选择 **GB/T 7714-2015** 格式 → 复制/下载文本。
2. **转换**：
   ```bash
   python toolbox.py cn2bib 题录.txt --out 中文文献.bib
   ```
   （或 `python toolbox.py cn2bib 题录.txt` 直接查看转换结果）
3. **合并进项目**：把生成的中文文献块追加到 `framework/references.md` 的 ```bibtex 代码块内，
   或用 `python toolbox.py build-refs "检索词" --append framework/references.md` 时保留已有条目。

## 支持的类型标记

| 标记 | 类型 | BibTeX 条目类型 |
|------|------|----------------|
| [J] | 期刊论文 | @article（自动提取 卷/期/页） |
| [D] | 学位论文 | @phdthesis（学校 → school） |
| [M] | 专著 | @book（出版社 → publisher） |
| [C]/[R] | 会议/报告 | @misc（说明 → note） |

## 示例（CNKI GB/T 7714 导出格式）

```
[1] 张三, 李四. 原生质体融合技术研究进展[J]. 菌物学报, 2021, 40(5): 1234-1245.
[2] 王五. 真菌育种的分子手段研究[D]. 北京: 中国农业科学院, 2019.
[3] 赵六. 食用菌育种综述[M]. 中国农业出版社, 2015.
```

转换后每条自动生成 BibTeX（author 用 and 连接、保留卷期页），**仍需人工核验**：
- [ ] 作者/年份/期刊名是否正确
- [ ] 卷/期/页码是否完整
- [ ] 如文献有 DOI 请补上（便于 verify-bib 核验与 format-refs 格式化）
