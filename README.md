# Paper Workbench

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)
[![Release](https://img.shields.io/badge/release-v2.0.0-blue)](https://github.com/Yrzsh/paper-workbench/releases/tag/v2.0.0)
![Tests](https://img.shields.io/badge/smoke%20tests-135%2F135-brightgreen)

**AI 干体力活，机器把守验证，关键判断留给人。**
*AI does the legwork; deterministic gates enforce integrity; judgment stays with humans.*

一个本地运行、零依赖（纯 Python 标准库核心）的学术论文写作与审查流水线引擎：
六阶段状态机驱动文献调研 → 选题 → 框架 → 写作 → 八步审查 → 投稿的全流程，
内置防学术造假的机器门禁——**每个"已完成"都必须有证据，每份证据自报效力等级**。

## 它解决什么问题

用 LLM 写论文的真实风险不是"写得差"，而是**假完成**：勾满检查点、编好引用、
换配置刷出显著性——研究表明纯提示词约束下 agent 的假完成率可达 100%。
Paper Workbench 的答案是把属性分成两类分别对待：

- **机器可判定的**（引用真实性、字段匹配、数据回链、配置漂移、产物完整性）→ 交给确定性代码，做成硬门禁；
- **需要判断的**（新意、结论分寸、方法适切性）→ 诚实交给人，但把人的判断成本压到最低（机器备证据、开工单、把关填写完整性）。

### 核心机制（v2.0.0）

| 机制 | 做什么 |
|---|---|
| **三级证据凭据** | 检查点勾选附凭据并分档：机验（验证器通过 + 结果哈希）> 人判（作者署名确认）> 快照（产物哈希）。`doctor` 输出凭据构成，系统不假装"勾了=对了" |
| **机验绑定表** | `checklists/checkers.json` 声明关键检查点的验证器；勾选必须先过 checker，`--force` 越权则凭据诚实记录失败 |
| **五档引用核验** | Crossref → OpenAlex → arXiv 三源级联，逐字段比对，裁决分 Exact / Minor / Major / Hallucinated / Pending；网络故障进挂起队列而非静默放过 |
| **统计配置冻结** | `statistics-plan.md` 配置冻结区哈希登记，分析执行后回改未升版即拦截——封死"换方法挑显著结果"的通道 |
| **引用-论断支撑工单** | 摘要/结论区每条带引用的论断生成工单（附来源摘要），由作者或**与写作异源的模型**逐条裁决；不支撑（unsupported）直接拦截投稿 |
| **审查流水线** | review 阶段 8 步：Claim 审计 / 引用核验 / 统计审计 / 三视角模拟审稿 / 结构审计 / 润色 / 格式 preflight / 原创性，问题按 P0/P1/P2 分级，P0/P1 未清零不得 submit |
| **防绕过台账** | 所有工具调用落账（`data/tool_ledger.jsonl`），`process_audit` 用修改时间比对暴露"绕过工具链的直接修改" |

> 实测记录见 v2.0.0 Release 页：真实项目 87 条参考文献
> 经升级后核验抓出 5 处年份/期刊级字段偏差——这类错误曾以 "verified ✅" 状态漏过人工评审。

## 快速开始

要求 Python 3.10+，核心零第三方依赖（图例/导出等可选增强见下文）。

```bash
python wb.py init "基于原生质体融合技术的优良菌株选育" --journal "Applied Microbiology and Biotechnology"
python wb.py next            # 当前阶段该做什么
python wb.py check research 1   # 完成一项勾一项（自动附证据凭据）
python wb.py stage journal   # 产物+检查点+凭据齐备才能推进（--force 越权必留痕）
python wb.py doctor          # 健康诊断：缺什么、什么陈旧、凭据构成一目了然
python smoke_test.py         # 135 项回归自测
```

项目就是一个目录：`research/ journal/ framework/ data/ manuscript/ review/ submit/` 加
`state.json`（状态机）与 `STATE.md`（人类可读进度+凭据标注）。

## 流水线

```
research → journal → framework → draft → review → submit
   │任一阶段迁移都过门禁：产物存在 + 检查点勾选 + 证据凭据一致 + 阶段专用检查器
   │framework: 贡献确认（无确认不写正文）  draft: 数据账本 SOURCES.md
   │review:    8 步审查 + 统计冻结校验      submit: 质量门禁 + 支撑工单 + 引用核验清零
```

## 工具体系

**CLI 三件套**（所有能力均可纯命令行使用）：

```bash
python wb.py      <init|status|next|stage|check|doctor|summary|review-book|review-auto|rebuttal|litmap|import|generate …>
python toolbox.py <search|fetch|verify-bib|used-refs|quality-check|contribution-check|stats-freeze|stats-check|
                   audit-stats|originality|lang-check|export|chart|figure|cn2bib|data2paper …>
python support_check.py <build|verify>   # 引用-论断支撑工单（裁决完整性机验）
```

**Web 桌面端**（本地 UI + HTTP API）：项目管理、检查点勾选、质量诊断（问题定位+一键修复+稿件内红色高亮）、
CSV 数据分析与 9 类图表、分批生成面板、AI 助手与工具箱模式（函数调用式自动调 6 个真实工具）。

```bash
python web/server.py        # 默认 http://127.0.0.1:8123 ，或双击 web/start-workbench.bat
python desktop.py           # pywebview 桌面窗口（可选）
```

**MCP 服务**（跨 agent 生态）：`workbench_mcp.py` 将全部工具与技能检索封装为标准 MCP（stdio），
`python register_mcp.py` 一键注册到本机 Qoder/Cursor/Codex 等客户端；调用全程落台账。

**绘图三路**（可选增强，缺依赖自动降级）：数据图表走 matplotlib/NPG 配色，示意图走
python-pptx + PowerPoint COM 导出，Origin 桥接为可选路径。参考文献格式化（CSL，
vancouver/T&F-NLM 内置，首次使用自动下载样式）由 `refs_pipeline.py` 提供。

**分批生成**：`generate contract → section/parallel → abstract → assemble`——契约先行、
段级门禁、摘要后置（防止先射箭后画靶）、依赖图分波并行、失败降级单体路径。

## 诚实的限制

- 机器验证"这句话有没有证据"，不宣判"这是否有新意"——后者永远需要你和审稿人；
- 模拟审稿与支撑工单的裁决质量取决于裁决者；本项目的宪法条款要求审查者与生成者模型异源，
  且实测表明 LLM 裁判对证据核验类缺陷检出率有限，机验凭据因此只承诺"把关完整性与可追溯"；
- 语义级"引用是否支撑论断"当前为工单+人工/异源裁决模式，全自动版在路线图上；
- DSH 委托、Origin 桥接、pywebview 为个人环境可选组件，缺失时全部功能自动降级，仓库文档不依赖它们。

## 开发与维护

- 冒烟回归：`python smoke_test.py`（编译、状态机、凭据、门禁异常注入、引用裁决、冻结漂移、工单、Web/MCP 起服）
- 流程协议权威源：`flow.md`；写作宪法：`constitution/`（生成时注入，含验证者诚实律）；
  质量准则：`quality_rules.md`；经验沉淀：`lessons.md`
- 约定：历史快照一律 `git commit`（禁 .bak）；一次性脚本进 `scripts/_archive/`；
  新工具优先独立模块，经 `wb.py`/`toolbox.py` 注册薄委托

## License

[MIT](LICENSE)
