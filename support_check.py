#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""引用-论断支撑工单（M3 / N2b 最小实现，2026-09-07）。

红线 2.2「引用真实但不支撑论断」（张冠李戴/摘要冒充全文）的最小 mechanize：
  build  — 从 摘要/结论 区提取"带引用的论断句"，抓 OpenAlex 来源摘要 → 生成工单 review/citation-support.md
  verify — 机器只把关裁决完整性与硬规则（未填 P1 / partial+unsupported 缺证据句 P1 /
           摘要待补 P1 / 裁决人未填 P1 / unsupported 出现在摘结区 P0），不代替判断。
判断-验证分离：裁决由作者本人或"与写作异源的模型"完成（宪法 M4 条款）；机器负责"别漏活儿"。
依据：CiteAudit(arXiv:2602.23452) claim→evidence→judgment 流水线；REFLECT(arXiv:2605.19196)
LLM 裁判对证据核验检出率 <55%，故判断层必须人审或异源+复核。

用法（纯标准库，依赖同目录 toolbox）:
    python support_check.py build  --dir <proj> [--no-fetch]
    python support_check.py verify --dir <proj>
"""
import argparse
import json
import re
import sys
from datetime import datetime
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

sys.path.insert(0, str(Path(__file__).resolve().parent))

SEC_HEAD = re.compile(r"(?i)^(abstract|摘要|conclusion|结论)")
CITE_M = re.compile(r"\[([^\]]+)\]")


def _find_project(start=None):
    cur = Path(start or Path.cwd()).resolve()
    for d in [cur] + list(cur.parents):
        if (d / "state.json").exists():
            return d
    print("✗ 未找到论文项目（缺 state.json），用 --dir 指定")
    raise SystemExit(1)


def _load_entries(proj):
    import toolbox
    ref_file = proj / "framework" / "references.md"
    if not ref_file.exists():
        return []
    rt = ref_file.read_text(encoding="utf-8", errors="replace")
    m = re.search(r"```bibtex\s*(.*?)```", rt, re.S)
    parsed = toolbox.parse_bibtex(m.group(1) if m else rt)
    return [] if (parsed and "error" in parsed[0]) else parsed


def claim_sections(text):
    """返回 [(小节标题, 小节正文)]，只取摘要/结论区。"""
    out, cur, buf = [], None, []
    for ln in text.splitlines():
        m = re.match(r"^#{1,4}\s+(.*)$", ln)
        if m:
            if cur and buf:
                out.append((cur, "\n".join(buf)))
            t = m.group(1).strip()
            cur = t if SEC_HEAD.match(t) else None
            buf = []
        elif cur is not None:
            buf.append(ln)
    if cur and buf:
        out.append((cur, "\n".join(buf)))
    return out


def sentences(block):
    for para in block.split("\n\n"):
        para = para.strip()
        if not para or para.startswith("|"):
            continue
        for s in re.split(r"(?<=[.。!?！？])\s+", para.replace("\n", " ")):
            s = s.strip()
            if len(s) >= 20:
                yield s


def extract_cites(sentence, entries):
    """句内引用 → bib key 列表。支持 [@k1;@k2] / 数字 [3] [3,4] [3-5]（按 references 顺序 1-based）。"""
    known = [e.get("id", "") for e in entries]
    pos = {k: i + 1 for i, k in enumerate(known)}
    keys = []
    for m in CITE_M.finditer(sentence):
        inner = m.group(1).strip()
        if inner.startswith("@"):
            for k in re.split(r"[;；,，]\s*", inner.lstrip("@")):
                k2 = k.strip().lstrip("@").strip()
                if k2 in known:
                    keys.append(k2)
        elif re.fullmatch(r"\d{1,3}(?:\s*[-–—,，、]\s*\d{1,3})*", inner):
            for part in re.split(r"[,，、]", inner):
                part = part.strip()
                mm = re.fullmatch(r"(\d{1,3})\s*[-–—]\s*(\d{1,3})", part)
                if mm:
                    for i in range(int(mm.group(1)), int(mm.group(2)) + 1):
                        if 1 <= i <= len(entries):
                            keys.append(known[i - 1])
                elif part.isdigit() and 1 <= int(part) <= len(entries):
                    keys.append(known[int(part) - 1])
    out = []
    for k in keys:
        if k not in out:
            out.append(k)
    return out


def _oa_record(doi, timeout=20):
    import toolbox
    url = "https://api.openalex.org/works/doi:{}?mailto=research@example.com".format(
        __import__("urllib.parse", fromlist=["quote"]).quote(doi))
    try:
        return toolbox._safe_http_json(url, timeout=timeout, retries=2)
    except Exception:
        return None


def _inv_to_text(inv):
    if not inv:
        return ""
    pairs = [(p, w) for w, ps in inv.items() for p in ps]
    return " ".join(w for _, w in sorted(pairs))


def _cell(s, maxlen=200):
    s = re.sub(r"\s+", " ", str(s or "")).replace("|", "∣").strip()
    return (s[:maxlen] + "…") if len(s) > maxlen else (s or "-")


def build(project_dir, fetch=True, out_path=None):
    """生成支撑工单（不代填裁决）。"""
    proj = Path(project_dir)
    main_md = proj / "manuscript" / "main.md"
    if not main_md.exists():
        raise FileNotFoundError("缺 manuscript/main.md")
    text = main_md.read_text(encoding="utf-8", errors="replace")
    entries = _load_entries(proj)
    byid = {e.get("id", ""): e for e in entries}
    claims = []
    for title, block in claim_sections(text):
        for sent in sentences(block):
            keys = extract_cites(sent, entries)
            if keys:
                claims.append({"section": title, "sent": sent, "keys": keys})
    now = datetime.now().astimezone().isoformat(timespec="seconds")
    lines = [
        "# 引用-论断支撑工单（citation-support）",
        "",
        "> 生成: {} ｜ 带引用论断: {} 条 ｜ 工具: support_check.py build{}".format(
            now, len(claims), "（--no-fetch，摘要待补）" if not fetch else ""),
        "> 裁决规则（M4 验证者异源）：裁决人须为作者本人或**与写作执行者不同家族的模型**，并如实填末列。",
        "> supported=来源确实支撑该论断；partial=部分支撑/限定不同；unsupported=张冠李戴或不支撑。",
        "> partial/unsupported 必须给证据句回链（出处段落 + 原文短句）；机器 verify 只查完整性，不代替判断。",
        "",
        "| # | 区 | claim(原句) | 引用键 | DOI ∥ 来源摘要(OpenAlex) | 裁决 | 证据句回链 | 裁决人/模型 |",
        "|---|----|-------------|--------|--------------------------|------|-----------|------------|",
    ]
    for i, c in enumerate(claims, 1):
        srcs = []
        for k in c["keys"][:3]:
            e = byid.get(k) or {}
            doi = (e.get("doi") or "").strip()
            if not doi:
                srcs.append("待补(无DOI)")
                continue
            ab = ""
            if fetch:
                rec = _oa_record(doi)
                if rec:
                    ab = _inv_to_text(rec.get("abstract_inverted_index"))
            srcs.append(("doi:" + doi + " ∥ " + (ab or "待补(抓取失败)")) if True else "待补")
        lines.append("| {} | {} | {} | {} | {} | ⬜ supported / partial / unsupported | ⬜ | ⬜ |".format(
            i, _cell(c["section"], 24), _cell(c["sent"], 180), _cell("; ".join(c["keys"]), 80),
            _cell(" ／ ".join(srcs), 320)))
    if not claims:
        lines.append("| - | - | （摘要/结论区未发现带引用的论断句） | - | - | - | - | - |")
    out = Path(out_path) if out_path else proj / "review" / "citation-support.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    try:
        import ledger
        ledger.log("support_check.build", "claims={}".format(len(claims)), str(proj))
    except Exception:
        pass
    print("✔ 工单已生成: {} （{} 条待裁决）".format(out, len(claims)))
    print("  下一步：作者/异源模型逐条填「裁决/证据句回链/裁决人」，再运行 support_check.py verify")
    return len(claims)


def verify(project_dir):
    """机器把关：只判完整性与硬规则，不做语义裁决。"""
    proj = Path(project_dir)
    f = proj / "review" / "citation-support.md"
    if not f.exists():
        return [{"severity": "P1", "type": "workbook_missing",
                 "msg": "缺 review/citation-support.md：运行 python support_check.py build --dir <proj> 生成并裁决"}]
    issues = []
    for ln in f.read_text(encoding="utf-8", errors="replace").splitlines():
        s = ln.strip()
        if not s.startswith("|"):
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if len(cells) < 8 or not cells[0].isdigit():
            continue
        _idx, section, sent, _keys, src, verdict, evi, judge = cells[:8]
        loc = "{}区「{}」".format(_cell(section, 12), _cell(sent, 40))
        v = verdict.lower()
        unfilled = ("⬜" in verdict) or not re.search(r"supported|partial|unsupported", v)
        if unfilled:
            issues.append({"severity": "P1", "type": "verdict_unfilled", "msg": "裁决未填: " + loc})
        unsup = (not unfilled) and "unsupported" in v
        part = (not unfilled) and (not unsup) and "partial" in v
        if unsup:
            issues.append({"severity": "P0", "type": "unsupported_claim",
                           "msg": "摘/结区论断被裁为不支撑（张冠李戴），必须改论断或换引用: " + loc})
        if (unsup or part) and ("⬜" in evi or len(evi) < 3):
            issues.append({"severity": "P1", "type": "evidence_missing",
                           "msg": "partial/unsupported 缺证据句回链: " + loc})
        if "待补" in src:
            issues.append({"severity": "P1", "type": "abstract_pending",
                           "msg": "来源摘要未补齐: " + loc})
        if "⬜" in judge or not judge:
            issues.append({"severity": "P1", "type": "judge_unfilled", "msg": "裁决人/模型未填: " + loc})
    return issues


def main():
    ap = argparse.ArgumentParser(description="引用-论断支撑工单（M3）")
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build", help="生成工单（摘要/结论区带引用论断 + 来源摘要）")
    b.add_argument("--dir", default=None, help="论文项目目录")
    b.add_argument("--no-fetch", action="store_true", help="不联网抓摘要（生成待补占位）")
    v = sub.add_parser("verify", help="校验裁决完整性（机器只查形式，不代判断）")
    v.add_argument("--dir", default=None, help="论文项目目录")
    args = ap.parse_args()
    proj = Path(args.dir).resolve() if args.dir else _find_project()
    if args.cmd == "build":
        build(proj, fetch=not args.no_fetch)
    else:
        res = verify(proj)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        if any(x.get("severity") in ("P0", "P1") for x in res):
            raise SystemExit(1)


if __name__ == "__main__":
    main()
