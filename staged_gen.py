# -*- coding: utf-8 -*-
"""staged_gen.py — 分批生成管线（第一期骨架，2026-08-22）

设计见《分批生成方案》：契约先行 + 分段生成 + 段间门禁。

目录约定（项目内）：
    draft/contract.md          契约（范围/大纲/图表契约/引文分配/术语表）
    draft/gen_state.json       段级状态（done/pending/failed + 历史）
    draft/gen-log.md           迭代日志
    draft/sections/NN-slug.md  各段产物
    manuscript/main.md         拼装结果（gen-assemble）

CLI（经 wb.py generate 子命令暴露）：
    init      初始化 draft/ 结构与状态
    contract  生成契约（--ai 走 AI；默认模板填空）；已有契约时不覆盖
    section   生成一段（--sid；--dry-run 只出 prompt；--accept 跳过门禁直收）
    status    段级状态摘要
    assemble  拼装已接受段落 → manuscript/main.md（先备份）
"""
from __future__ import annotations

import datetime
import json
import re
import sys
from pathlib import Path

ENGINE = Path(__file__).resolve().parent
CONTRACT_TEMPLATE = ENGINE / "templates" / "draft-contract.md"
PLACEHOLDER = "【填写】"


# ─────────────────────────── 路径与状态 ───────────────────────────

def draft_dir(proj):
    return Path(proj) / "draft"


def _paths(proj):
    d = draft_dir(proj)
    return {
        "draft": d,
        "contract": d / "contract.md",
        "state": d / "gen_state.json",
        "log": d / "gen-log.md",
        "sections": d / "sections",
    }


def _now():
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")


def load_gen_state(proj):
    p = _paths(proj)["state"]
    if not p.exists():
        return None
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return None


def save_gen_state(proj, st):
    st["updated"] = _now()
    p = _paths(proj)["state"]
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(st, ensure_ascii=False, indent=2), encoding="utf-8")


def append_log(proj, what):
    p = _paths(proj)["log"]
    p.parent.mkdir(parents=True, exist_ok=True)
    line = f"- {_now()} | {what}\n"
    if p.exists():
        with open(p, "a", encoding="utf-8") as f:
            f.write(line)
    else:
        p.write_text("# 分批生成迭代日志（gen-log）\n\n" + line, encoding="utf-8")


# ─────────────────────────── init / contract ───────────────────────────

def gen_init(proj, force=False):
    ps = _paths(proj)
    existed = ps["state"].exists()
    if existed and not force:
        return {"ok": False, "msg": f"已初始化过（{ps['state']}），--force 重置"}
    ps["sections"].mkdir(parents=True, exist_ok=True)
    st = {"created": _now(), "updated": _now(), "contract_locked": False, "sections": {}}
    save_gen_state(proj, st)
    append_log(proj, "gen-init")
    return {"ok": True, "msg": f"已初始化 {ps['draft']}"}


def gen_contract(proj, use_ai=False, project_state=None):
    """生成 draft/contract.md。默认模板预填项目信息；--ai 委托 AI 起草再落盘。"""
    ps = _paths(proj)
    if ps["contract"].exists():
        return {"ok": False, "msg": f"契约已存在: {ps['contract']}（直接编辑它；删除后可重建）"}
    ps["draft"].mkdir(parents=True, exist_ok=True)
    tpl = CONTRACT_TEMPLATE.read_text(encoding="utf-8") if CONTRACT_TEMPLATE.exists() else "# 生成契约（模板缺失）\n"
    topic = (project_state or {}).get("topic", "")
    journal = (project_state or {}).get("journal", "")
    lang = (project_state or {}).get("lang", "en")
    tpl = tpl.replace("【项目名称】", topic or PLACEHOLDER)
    tpl = tpl.replace("【目标期刊】", journal or PLACEHOLDER)
    tpl = tpl.replace("【写作语言】", "英文" if lang == "en" else ("中文" if lang == "zh" else lang))
    # 有文献库时，预填引文分配表骨架
    refs = _load_ref_keys(proj)
    if refs:
        rows = "\n".join(f"| {r} | {PLACEHOLDER} | {PLACEHOLDER} |" for r in refs)
        tpl = tpl.replace("【引文分配行：| ref编号 | 分配章节 | 支撑要点 |】", rows)
    if use_ai:
        text = _ai_draft_contract(proj, tpl, project_state)
        if text:
            tpl = text
    ps["contract"].write_text(tpl, encoding="utf-8")
    append_log(proj, f"gen-contract ({'ai' if use_ai else 'template'}; refs={len(refs)})")
    return {"ok": True, "msg": f"契约已生成: {ps['contract']}（请人工补全并锁定——S0 检查点）"}


def _load_ref_keys(proj):
    """从 framework/references.md 提取文献键（ref1..refN）。"""
    try:
        import toolbox
        ref_file = Path(proj) / "framework" / "references.md"
        if not ref_file.exists():
            return []
        text = ref_file.read_text(encoding="utf-8", errors="replace")
        m = re.search(r"```bibtex\s*(.*?)```", text, re.S)
        entries = toolbox.parse_bibtex(m.group(1) if m else text)
        return [e.get("id") for e in entries if e.get("id")]
    except Exception:
        return []


def _ai_draft_contract(proj, tpl, project_state):
    """委托 AI 基于模板与项目已有产物起草契约；任何失败返回 None（回退模板）。"""
    try:
        sys.path.insert(0, str(ENGINE / "web"))
        import ai_client
        context_parts = [f"## 契约模板（按此结构填充，保留全部章节标题）\n{tpl[:6000]}"]
        for rel in ("framework/outline.md", "framework/figures.md", "journal/chosen.md"):
            p = Path(proj) / rel
            if p.exists():
                context_parts.append(f"## 项目已有产物: {rel}\n{p.read_text(encoding='utf-8', errors='replace')[:3000]}")
        prompt = (
            "你是论文写作规划助手。请基于契约模板与项目已有产物，把契约中的【填写】占位全部做实：\n"
            "- 章节大纲：从 outline 提取，给出每节字数预算（总和符合期刊篇幅）\n"
            "- 图表契约：从 figures/outline 提取，给出编号/标题/插入章节/数据来源；表格标注生成方式=程序化渲染，图片标注类型(示意图/数据图)\n"
            "- 引文分配：把每条文献分配到支撑的章节（一条可分配多节，用分号分隔）\n"
            "- 术语表：从正文/大纲中提取物种与关键术语的命名规约\n"
            "只输出完整契约 Markdown，不要解释。\n\n" + "\n\n".join(context_parts)
        )
        resp = ai_client.chat([{"role": "user", "content": prompt}])
        text = (resp or "").strip() if isinstance(resp, str) else ""
        return text if len(text) > 400 else None
    except Exception:
        return None


# ─────────────────────────── 契约解析 ───────────────────────────

def parse_contract(text):
    """解析契约 → {scope, sections, figures, citations, glossary, locked}"""
    def _section(name):
        m = re.search(r"##\s*" + name + r"([\s\S]*?)(?=\n##\s|\Z)", text)
        return m.group(1).strip() if m else ""

    out = {"scope": _section("1\\. 范围声明"),
           "figures": _parse_table_rows(_section("3\\. 图表契约")),
           "citations": {},
           "glossary": _section("5\\. 术语表"),
           "locked": ("契约状态：已锁定" in text)}
    # 章节大纲：表格行 | id | 标题 | 字数 | 要点 |
    secs = []
    for row in _parse_table_rows(_section("2\\. 章节大纲")):
        if len(row) >= 3 and row[0].strip():
            budget = re.search(r"(\d+)", row[2])
            secs.append({"sid": row[0].strip(), "title": row[1].strip(),
                         "budget": int(budget.group(1)) if budget else 0,
                         "points": row[3].strip() if len(row) > 3 else ""})
    out["sections"] = secs
    # 引文分配：| refX | 章节(可多个,分号) | 要点 |
    for row in _parse_table_rows(_section("4\\. 引文分配")):
        if len(row) >= 2 and row[0].strip():
            key = row[0].strip().strip("`")
            assigned = [s.strip() for s in re.split(r"[;；]", row[1]) if s.strip()]
            out["citations"][key] = assigned
    return out


def _parse_table_rows(md):
    """提取 Markdown 表格数据行（跳过表头与分隔行）。"""
    rows = []
    for ln in md.splitlines():
        s = ln.strip()
        if not s.startswith("|"):
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
            continue  # 分隔行
        rows.append(cells)
    if rows and all(re.fullmatch(r":?-{2,}:?", c) for c in rows[0] if c):
        rows = rows[1:]
    # 第一行视为表头
    return rows[1:] if len(rows) > 1 else []


# ─────────────────────────── 段级 prompt ───────────────────────────

def build_section_prompt(contract, section, prev_summary, assigned_refs_detail, lang="en", extra_constraints=""):
    """段级 prompt 构建器。契约 + 前文摘要 + 分配文献 + 段级约束。"""
    lang_note = "请用英文写作（英式拼写）。" if lang == "en" else ("请用中文写作。" if lang == "zh" else "")
    lines = [
        "你正在分段撰写一篇学术论文的一个章节。严格遵守以下契约与约束，只输出本章节正文（含必要的 ### 小节标题），不要输出其他章节、摘要或解释。",
        "",
        f"## 目标章节: {section['sid']} {section['title']}",
        f"字数预算: 约 {section['budget']} 词（±20%）",
        f"本节要点: {section.get('points') or '（见契约大纲）'}",
        "",
        "## 范围声明（契约，不得超出）",
        contract.get("scope") or "（契约未填）",
        "",
        "## 图表契约（只可按下表引用，编号不得改动）",
    ]
    for f in contract.get("figures", []):
        lines.append("- " + " | ".join(f[:5]))
    lines += ["", "## 术语规约"]
    lines.append(contract.get("glossary") or "（无）")
    lines += ["", "## 前文摘要（仅用于衔接，不得重复其内容）"]
    lines.append(prev_summary or "（本节为开篇章节）")
    lines += [
        "",
        "## 本节可用文献（只允许引用此池内编号；每个事实性陈述必须带引用编号）",
    ]
    if assigned_refs_detail:
        lines.extend(assigned_refs_detail)
    else:
        lines.append("（本节无分配文献——只写方法/过渡性内容，不得做文献支撑的事实声称）")
    lines += [
        "",
        "## 写作约束（严格）",
        f"1. {lang_note}学术语调：使用 hedging 语言（may, suggest, appear to），禁止绝对化表述（proves, guarantees, always）。",
        "2. 禁止 AI 套话：in recent years / plays a crucial role / it is worth noting that / delve / landscape / a testament to。",
        "3. 表格不得手写排版：如需表格，用标准管道表（| 列 | 列 |），表头用 **加粗**。",
        "4. 图片位置用独立一行 ![Figure N. 图注](figures/文件名) 按契约插入，不得把图堆到文末。",
        "5. 引用编号置于句末标点外，格式 (1, 2, 4–6)。",
        "6. 每段一个主题句 + 支撑证据 + 衔接；段长 ≤250 词。",
    ]
    if extra_constraints:
        lines.append("7. " + extra_constraints)
    return "\n".join(lines)


def _prev_summary(proj, contract, current_sid):
    """取前一已完成段的产物尾部摘要（≤200 词）。"""
    sids = [s["sid"] for s in contract.get("sections", [])]
    if current_sid not in sids or sids.index(current_sid) == 0:
        return ""
    prev_sid = sids[sids.index(current_sid) - 1]
    st = load_gen_state(proj) or {}
    info = (st.get("sections") or {}).get(prev_sid, {})
    f = _paths(proj)["sections"] / info.get("file", "")
    if not (f and f.exists()):
        return ""
    text = f.read_text(encoding="utf-8", errors="replace")
    words = text.split()
    return " ".join(words[-200:])


def _assigned_refs_detail(proj, contract, sid):
    """分配给本段的文献明细行（编号 + 题名 + 年份）。"""
    try:
        import toolbox
        ref_file = Path(proj) / "framework" / "references.md"
        text = ref_file.read_text(encoding="utf-8", errors="replace")
        m = re.search(r"```bibtex\s*(.*?)```", text, re.S)
        entries = {e.get("id"): e for e in toolbox.parse_bibtex(m.group(1) if m else text)}
    except Exception:
        entries = {}
    pool, seen = [], set()
    for key, sids in contract.get("citations", {}).items():
        if sid in sids and key not in seen:
            seen.add(key)
            e = entries.get(key, {})
            num = re.sub(r"\D", "", key) or key
            pool.append(f"- [{num}] {e.get('author', '?')[:50]} ({e.get('year', '?')}). {e.get('title', '?')[:100]}")
    return pool


# ─────────────────────────── 段级门禁 ───────────────────────────

def _extract_cited_numbers(text):
    nums = set()
    for m in re.finditer(r"[\[\(]([^\]\)\n]{1,120})[\]\)]", text):
        inner = m.group(1)
        if re.search(r"[A-Za-z\u4e00-\u9fff]", re.sub(r"(?:Figure|Table|Figs?\.?|Tables?|Supplementary|and|et\s+al)", " ", inner, flags=re.I)):
            continue  # 含文字 → 非纯引用组
        for tok in re.finditer(r"(\d{1,3})(?:\s*[–\-]{1,2}\s*(\d{1,3}))?", inner):
            a = int(tok.group(1))
            b = int(tok.group(2)) if tok.group(2) else a
            if 1 <= a <= 999 and b <= 999:
                nums.update(range(a, b + 1))
    return nums


def gate_section(proj, contract, section, text):
    """段级门禁 → (issues, passed)。issues 为 [{severity, type, msg}]。"""
    issues = []
    # 1) 占位符（沿用 toolbox mechanical_check，取其 P0/P1）
    try:
        import toolbox
        for it in toolbox.mechanical_check(text):
            if it.get("severity") in ("P0", "P1"):
                issues.append({"severity": it["severity"], "type": it.get("type"), "msg": it.get("msg")})
    except Exception:
        pass
    # 2) 引文范围：本段引用 ⊆ 分配池
    cited = _extract_cited_numbers(text)
    allowed = set()
    for key, sids in contract.get("citations", {}).items():
        if section["sid"] in sids:
            num = re.sub(r"\D", "", key)
            if num.isdigit():
                allowed.add(int(num))
    out_of_pool = sorted(cited - allowed) if allowed else sorted(cited)
    if out_of_pool:
        issues.append({"severity": "P1", "type": "citation_out_of_pool",
                       "msg": f"引用编号 {out_of_pool[:12]} 不在本节分配池（{len(allowed)} 条）内——幻觉引用嫌疑"})
    # 3) 字数预算 ±20%
    wc = len(re.findall(r"[A-Za-z][A-Za-z'\-]*|\d+", text))
    budget = section.get("budget") or 0
    if budget and not (budget * 0.8 <= wc <= budget * 1.2):
        issues.append({"severity": "P2", "type": "word_budget",
                       "msg": f"字数 {wc} 超出预算 {budget} 的 ±20%"})
    passed = not any(i["severity"] in ("P0", "P1") for i in issues)
    return issues, passed


# ─────────────────────────── section 主流程 ───────────────────────────

def _strip_code_fence(t):
    t = t.strip()
    m = re.match(r"^```(?:markdown|md)?\s*\n([\s\S]*?)\n```$", t)
    return m.group(1) if m else t


def gen_section(proj, sid, dry_run=False, accept=False, retry=1):
    st = load_gen_state(proj)
    if st is None:
        return {"ok": False, "msg": "未初始化：先运行 generate init"}
    cp = _paths(proj)["contract"]
    if not cp.exists():
        return {"ok": False, "msg": "缺少契约：先运行 generate contract 并人工锁定"}
    contract = parse_contract(cp.read_text(encoding="utf-8"))
    sec = next((s for s in contract["sections"] if s["sid"] == sid), None)
    if sec is None:
        return {"ok": False, "msg": f"契约章节大纲中无 {sid}；现有: {[s['sid'] for s in contract['sections']]}"}
    if not contract["locked"] and not (dry_run or accept):
        return {"ok": False, "msg": "契约未锁定（把契约中『契约状态：待锁定』改为『已锁定』再继续）——S0 人工检查点不可跳过"}

    prompt = build_section_prompt(
        contract, sec, _prev_summary(proj, contract, sid),
        _assigned_refs_detail(proj, contract, sid))
    if dry_run:
        return {"ok": True, "msg": "dry-run prompt", "prompt": prompt}

    sys.path.insert(0, str(ENGINE / "web"))
    try:
        import ai_client
    except Exception as e:
        return {"ok": False, "msg": f"ai_client 不可用: {e}"}

    attempts = 0
    issues, text = [], ""
    while attempts <= retry:
        resp = ai_client.chat([{"role": "user", "content": prompt}])
        text = _strip_code_fence(str(resp or ""))
        if len(text.strip()) < 200:
            issues = [{"severity": "P0", "type": "empty_output", "msg": "模型输出为空/过短"}]
        else:
            issues, passed = gate_section(proj, contract, sec, text)
            if passed or accept:
                break
        attempts += 1
        if attempts <= retry:
            prompt += ("\n\n## 上一轮未通过门禁，请修正后重写本节（保留正确部分）：\n- "
                       + "\n- ".join(i["msg"] for i in issues))

    accepted = accept or not any(i["severity"] in ("P0", "P1") for i in issues)
    fname = f"{sid}-{re.sub(r'[^A-Za-z0-9]+', '-', sec['title']).strip('-')[:40].lower()}.md"
    if accepted:
        f = _paths(proj)["sections"] / fname
        f.write_text(text, encoding="utf-8")
    st.setdefault("sections", {})[sid] = {
        "status": "done" if accepted else "failed",
        "file": fname if accepted else "",
        "attempts": attempts + 1,
        "issues": issues,
        "ts": _now(),
    }
    save_gen_state(proj, st)
    append_log(proj, f"gen-section {sid}: {'accepted' if accepted else 'FAILED'} (尝试 {attempts + 1} 次; 问题 {len(issues)})")
    return {"ok": accepted, "msg": f"{sid} {'已接受 → ' + fname if accepted else '未通过门禁'}",
            "issues": issues, "file": fname if accepted else ""}


# ─────────────────────────── status / assemble ───────────────────────────

def gen_status(proj):
    st = load_gen_state(proj)
    if st is None:
        return {"ok": False, "msg": "未初始化"}
    cp = _paths(proj)["contract"]
    contract = parse_contract(cp.read_text(encoding="utf-8")) if cp.exists() else {"sections": [], "locked": False}
    rows = []
    for s in contract.get("sections", []):
        info = (st.get("sections") or {}).get(s["sid"], {})
        rows.append({"sid": s["sid"], "title": s["title"],
                     "status": info.get("status", "pending"),
                     "attempts": info.get("attempts", 0),
                     "file": info.get("file", "")})
    return {"ok": True, "locked": contract.get("locked", False), "rows": rows}


def gen_assemble(proj):
    st = load_gen_state(proj)
    if st is None:
        return {"ok": False, "msg": "未初始化"}
    cp = _paths(proj)["contract"]
    if not cp.exists():
        return {"ok": False, "msg": "缺少契约"}
    contract = parse_contract(cp.read_text(encoding="utf-8"))
    parts, missing = [], []
    for s in contract.get("sections", []):
        info = (st.get("sections") or {}).get(s["sid"], {})
        if info.get("status") != "done":
            missing.append(s["sid"])
            continue
        f = _paths(proj)["sections"] / info.get("file", "")
        if f.exists():
            parts.append(f.read_text(encoding="utf-8").strip())
    if missing:
        return {"ok": False, "msg": f"尚有段落未完成: {missing}（全部接受后才拼装）"}
    main = Path(proj) / "manuscript" / "main.md"
    if main.exists():
        bak = main.with_name(f"main.md.bak-{datetime.date.today():%Y%m%d}-assemble")
        if not bak.exists():
            bak.write_text(main.read_text(encoding="utf-8"), encoding="utf-8")
    main.parent.mkdir(parents=True, exist_ok=True)
    main.write_text("\n\n".join(parts) + "\n", encoding="utf-8")
    append_log(proj, f"gen-assemble: {len(parts)} 段 → manuscript/main.md")
    return {"ok": True, "msg": f"已拼装 {len(parts)} 段 → {main}（旧版已备份）"}
