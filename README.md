**中文** | [English](README_EN.md)

# Paper Workbench

[![CI](https://github.com/Yrzsh/paper-workbench/actions/workflows/ci.yml/badge.svg)](https://github.com/Yrzsh/paper-workbench/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)
[![Release](https://img.shields.io/badge/release-v2.1.0-blue)](https://github.com/Yrzsh/paper-workbench/releases/tag/v2.1.0)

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

### 核心机制（v2.1.0）

| 机制 | 做什么 |
|---|---|
| **三级证据凭据** | 检查点勾选附凭据并分档：机验（验证器通过 + 结果哈希）> 人判（作者署名确认）> 快照（产物哈希）。`doctor` 输出凭据构成，系统不假装"勾了=对了" |
| **机验绑定表** | `checklists/checkers.json` 声明关键检查点的验证器；勾选必须先过 checker，`--force` 越权则凭据诚实记录失败 |
| **五档引用核验** | Crossref → OpenAlex → arXiv 三源级联，逐字段比对，裁决分 Exact / Minor / Major / Hallucinated / Pending；网络故障进挂起队列而非静默放过 |
| **统计配置冻结** | `statistics-plan.md` 配置冻结区哈希登记，分析执行后回改未升版即拦截——封死"换方法挑显著结果"的通道 |
| **引用-论断支撑工单** | 摘要/结论区每条带引用的论断生成工单（附来源摘要），由作者或**与写作异源的模型**逐条裁决；不支撑（unsupported）直接拦截投稿 |
| **审查流水线** | review 阶段 8 步：Claim 审计 / 引用核验 / 统计审计 / 三视角模拟审稿 / 结构审计 / 润色 / 格式 preflight / 原创性，问题按 P0/P1/P2 分级，P0/P1 未清零不得 submit |
| **防绕过台账** | 所有工具调用落账（`data/tool_ledger.jsonl`），`process_audit` 用修改时间比对暴露"绕过工具链的直接修改" |
| **反防御性写作技能** | v2.1.0 内置 `skills/anti-defensive-writing/SKILL.md`（同步接入 `quality_rules.md` 与 `skill_routing.md`），以「只删姿态，不删事实；主张强度不得超过证据」剔除 D1–D9 防御性写法 |

> 实测记录见 [v2.0.0 Release 页](https://github.com/Yrzsh/paper-workbench/releases/tag/v2.0.0) 与 [v2.1.0 更新日志](CHANGELOG.md)：真实项目 87 条参考文献
> 经升级后核验抓出 5 处年份/期刊级字段偏差——这类错误曾以 "verified ✅" 状态漏过人工评审。

## 开始使用

### 最快的方式：让 AI 助手替你装、替你干

如果你电脑上有能执行命令的本地 AI 助手（Claude Code / Codex / Cursor / Qoder / TRAE 等），
把下面这段**原样复制**发给它，剩下的它来做（把题目换成你的）：

```text
帮我安装并上手 Paper Workbench（开源论文写作流水线，纯 Python 标准库核心）：
1. 下载 https://github.com/Yrzsh/paper-workbench （有 git 就 clone，没有就 Download ZIP 解压）；
2. 确认 python --version 是 3.10 以上，没有就装一个并加入 PATH；
3. 在解压目录里运行 python smoke_test.py，应显示 PASS: 136  FAIL: 0；
4. 运行 python register_mcp.py，把工作台工具注册到你的 MCP 环境；
5. 用题目初始化项目：python wb.py init "我的论文题目"，然后按 python wb.py next 的指引
   逐阶段推进：文献调研 → 定期刊 → 搭框架 → 写作 → 审查 → 投稿。
   遇到阶段门禁要求人确认的节点（核心贡献确认、数据来源确认、审查裁决）停下来问我；
   不许代我确认，不许用 --force 绕门禁，每个检查点勾选必须真实完成并带证据凭据。
```

之后日常使用同理：你只要说"继续推进我那篇论文"，AI 会通过 MCP 工具干活，
每一步都留台账（`process_audit` 能查出它有没有照着流程做）；
你只需要在三个节点做决定：**确认贡献 · 提供数据 · 裁决审查意见**。

### 自己动手：四步跑通（零基础版）

没有本地 AI 助手、或想先亲手摸一遍？跟着下面四步走。

### 第 1 步 · 安装 Python（只需一次）

1. 打开 https://www.python.org/downloads/ ，点击下载黄色按钮安装最新版 Python
2. 安装第一屏**务必勾选 `Add python.exe to PATH`**，再点 Install
3. 验证：按键盘 `Win + R`，输入 `cmd` 回车，在黑色窗口里输入 `python --version` 回车——
   显示 `Python 3.1x.x` 即成功

### 第 2 步 · 下载工作台

点本页右上角绿色 **`<> Code`** 按钮 → **`Download ZIP`**，把压缩包解压到任意位置
（例如 `D:\paper-workbench`）。

### 第 3 步 · 进入解压目录（免敲 cd 的技巧）

打开解压出来的文件夹，点一下窗口顶部的**地址栏**，把里面的路径删掉、输入 `cmd` 后回车——
黑色终端就直接在这个目录里打开了。

### 第 4 步 · 跑起第一个论文项目

在终端里逐行输入下面两条命令（每输一条按一次回车；把"我的第一篇论文"换成你的题目）：

```
python wb.py init "我的第一篇论文"
python wb.py next
```

`next` 会告诉你现在该做什么。整个流程共六个阶段：**文献调研 → 定期刊 → 搭框架 → 写作 → 审查 → 投稿**。
每完成阶段清单上的一件事就勾选一项（如 `python wb.py check research 1`），
全部勾完推进阶段：`python wb.py stage journal`——材料不齐时它会拦住你并说明缺什么；
任何时候输入 `python wb.py doctor` 都是一次全面体检。

### 用起来的三种方式（可混用）

| 方式 | 适合谁 | 怎么开始 |
|---|---|---|
| **AI 助手** | 有 MCP 兼容 agent 的人 | 运行一次 `python register_mcp.py`，之后对 AI 说"帮我推进论文"即可；AI 全程走工作台工具，动作有台账 |
| **网页界面** | 想用鼠标的人 | 双击 **`web\start-workbench.bat`**，浏览器打开 `http://127.0.0.1:8123`：建项目、勾检查点、看稿件、跑质检全在页面上；也可双击 **`启动桌面版.bat`** 用独立窗口 |
| **命令行** | 习惯终端的人 | `python wb.py --help` 起步，全部能力 CLI 可达 |

三条路共用同一套状态机与门禁——AI 不能因为你看不见命令就糊弄你，
检查点没有真实证据凭据就推不动，这是这个工具的设计底线。

### 出错了怎么办

| 现象 | 解决 |
|---|---|
| `'python' 不是内部或外部命令` | 安装 Python 时没勾 Add to PATH，重新安装并勾选 |
| 引用核验/检索显示 `Pending` 或超时 | 本机网络访问不到国外学术接口，不影响其他功能，可稍后重跑 |
| 想确认一切正常 | 终端运行 `python smoke_test.py`，看到 `PASS: 136  FAIL: 0` 即安装完好 |

项目本身就是你的一个文件夹：`research/ journal/ framework/ data/ manuscript/ review/ submit/`
外加 `STATE.md`（人类可读进度，每个检查点标注凭据等级）。数据全程留在本机，工作台不上传任何内容。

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

- 冒烟回归：`python smoke_test.py`（离线 136 项检查：编译、状态机、凭据、门禁异常注入、引用裁决、冻结漂移、工单、Web/MCP 起服），并通过 [GitHub Actions CI](https://github.com/Yrzsh/paper-workbench/actions/workflows/ci.yml) 在 Linux 与 Windows（Python 3.10–3.12）自动验证
- 流程协议权威源：`flow.md`；写作宪法：`constitution/`（生成时注入，含验证者诚实律）；
  质量准则：`quality_rules.md`；技能路由：`skill_routing.md`；经验沉淀：`lessons.md`
- 约定：历史快照一律 `git commit`（禁 .bak）；一次性脚本进 `scripts/_archive/`；
  新工具优先独立模块，经 `wb.py`/`toolbox.py` 注册薄委托
- 社区与安全规范：[变更日志](CHANGELOG.md) · [贡献指南](CONTRIBUTING.md) · [行为准则](CODE_OF_CONDUCT.md) · [安全策略](SECURITY.md)

## License

[MIT](LICENSE)
