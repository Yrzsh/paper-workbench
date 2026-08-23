# -*- coding: utf-8 -*-
"""runner.py — 工作台执行者抽象层（方案 B：执行者可插拔）。

收到写论文任务时，工作台生成八步任务书（基于 flow.md），派发给指定执行者
（dsh / claude / codex / 任意 MCP 客户端）。核心原则：

  - 谁执行不重要，重要的是子代理必须经工作台 MCP 拿结果
    （检索/门禁/绘图/导出），全程台账留痕。
  - dsh 后端立即可用（复用 dsh_bridge）；claude/codex 后端代码已就绪，
    CLI 安装后即可启用（未装时明确报错，不静默）。

用法:
  from runner import dispatch, build_taskbook, list_executors
  dispatch("dsh", "写一篇关于 X 的综述", project=..., cwd=...)
"""
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

WB = Path(__file__).resolve().parent
LEDGER = WB / "data" / "tool_ledger.jsonl"

# ── 台账（与 workbench_mcp 同一份） ──

def _ledger_append(entry: dict):
    try:
        LEDGER.parent.mkdir(parents=True, exist_ok=True)
        entry["ts"] = time.strftime("%Y-%m-%dT%H:%M:%S") + time.strftime("%z")
        with open(LEDGER, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    except Exception as e:
        sys.stderr.write(f"[runner-ledger] 写入失败: {e}\n")


# ── 执行者检测 ──

def list_executors():
    """返回可用执行者列表（含 availability）。"""
    out = []
    try:
        sys.path.insert(0, str(WB))
        import dsh_bridge
        out.append({"name": "dsh", "available": bool(dsh_bridge.is_available()),
                    "note": "DSH Agent（JSON-RPC）"})
    except Exception:
        out.append({"name": "dsh", "available": False, "note": "DSH 不可用"})
    out.append({"name": "claude", "available": bool(shutil.which("claude")),
                "note": "Claude Code CLI（headless + 工作台 MCP）"})
    out.append({"name": "codex", "available": bool(shutil.which("codex")),
                "note": "OpenAI Codex CLI（工作台 MCP）"})
    return out


# ── 派发（统一接口） ──

def dispatch(executor, task, cwd=None, timeout=1800):
    """按执行者类型派发任务。

    task: 完整指令（含任务书要求）。返回 {ok, text, tool_calls, executor, error?}。
    """
    e = str(executor or "dsh").lower()
    if e == "dsh":
        r = _dispatch_dsh(task, cwd, timeout)
    elif e == "claude":
        r = _dispatch_claude(task, cwd, timeout)
    elif e == "codex":
        r = _dispatch_codex(task, cwd, timeout)
    else:
        r = {"ok": False, "error": f"未知执行者: {executor}（可选 dsh/claude/codex）"}
    # 归一化: dsh_bridge.delegate_task 不返回 ok 键, 用 text 判断
    if r.get("ok") is None:
        r["ok"] = bool(r.get("text"))
    r["executor"] = e
    _ledger_append({"tool": "dispatch", "executor": e, "ok": r.get("ok"),
                    "timeout": timeout, "note": (task or "")[:200]})
    return r


def _dispatch_dsh(task, cwd, timeout):
    try:
        sys.path.insert(0, str(WB))
        import dsh_bridge
    except Exception as ex:
        return {"ok": False, "error": f"dsh_bridge 不可用: {ex}"}
    if not dsh_bridge.is_available():
        return {"ok": False, "error": "DSH Agent 离线（端口 3080 无响应）"}
    return dsh_bridge.delegate_task(task, cwd=cwd, timeout=timeout)


def _dispatch_claude(task, cwd, timeout):
    exe = shutil.which("claude")
    if not exe:
        return {"ok": False, "error": "claude CLI 未安装——本后端待装后启用；现可用 dsh 后端"}
    mcp_cfg = WB / "mcp.json"
    cmd = [exe, "-p", task, "--output-format", "json"]
    if mcp_cfg.exists():
        cmd += ["--mcp-config", str(mcp_cfg)]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8",
                           errors="replace", cwd=cwd or str(WB), timeout=timeout)
        return {"ok": r.returncode == 0, "text": r.stdout + r.stderr, "tool_calls": []}
    except Exception as ex:
        return {"ok": False, "error": f"claude 执行失败: {ex}"}


def _dispatch_codex(task, cwd, timeout):
    exe = shutil.which("codex")
    if not exe:
        return {"ok": False, "error": "codex CLI 未安装——本后端待装后启用；现可用 dsh 后端"}
    cfg = WB / "codex-config.json"
    cmd = [exe, "exec", task] + (["--config", str(cfg)] if cfg.exists() else [])
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8",
                           errors="replace", cwd=cwd or str(WB), timeout=timeout)
        return {"ok": r.returncode == 0, "text": r.stdout + r.stderr, "tool_calls": []}
    except Exception as ex:
        return {"ok": False, "error": f"codex 执行失败: {ex}"}


# ── 任务书生成（基于 flow.md 八步） ──

TASKBOOK_STEPS = [
    {"phase": "journal", "label": "确定期刊", "action": "选定期刊并写入 journal/chosen.md",
     "tools": ["web_search", "literature_search"], "gate": "chosen.md 生成（含 author guidelines）"},
    {"phase": "literature", "label": "检索文献", "action": "多源检索→去重→DOI 核验→生成文献池",
     "tools": ["literature_search", "build_references", "fetch_doi"], "gate": "references.md 达标（条数/近5年/DOI）"},
    {"phase": "framework", "label": "确定框架", "action": "按期刊范文拆解结构→生成逐节框架+图表规划",
     "tools": ["read_skill"], "gate": "outline.md + figures.md 规划完整"},
    {"phase": "contract", "label": "文献↔章节匹配", "action": "generate contract，含引文分配表",
     "tools": ["generate contract"], "gate": "契约锁定（S0 人工检查点）"},
    {"phase": "write", "label": "skill 分段写作", "action": "逐段 generate section（方法论已内联）",
     "tools": ["generate section"], "gate": "段级五件套（机械/引文池/字数/密度/主题句）"},
    {"phase": "logic", "label": "逻辑校验", "action": "generate assemble + 逻辑一致性校验",
     "tools": ["generate assemble"], "gate": "跨章节矛盾 P0 清零"},
    {"phase": "review", "label": "拼装审核", "action": "全量门禁 + 模拟审稿",
     "tools": ["quality_check", "mechanical_fix"], "gate": "P0/P1=0，分数达期刊可投线"},
    {"phase": "submit", "label": "投稿材料", "action": "cover letter + Word 导出",
     "tools": ["export_docx"], "gate": "材料齐备 + process_audit clean"},
]


def build_taskbook(goal, project="", journal="", lang="en", ptype="review"):
    """把写论文指令编排成八步任务书。"""
    return {
        "goal": goal,
        "project": project,
        "journal": journal or "(自动推荐)",
        "lang": lang,
        "type": ptype,
        "protocol": "flow.md 八步编排协议（~/.dsh/papers/workbench/flow.md）",
        "steps": TASKBOOK_STEPS,
    }


def taskbook_prompt(taskbook):
    """把任务书转成派发 prompt（含强制经工作台 MCP 的约束）。"""
    lines = [
        f"# 论文写作任务（工作台派发）",
        f"目标: {taskbook['goal']}",
        f"项目: {taskbook['project'] or '(新建, 先 wb.py init)'}",
        f"期刊: {taskbook['journal']} | 语言: {taskbook['lang']} | 类型: {taskbook['type']}",
        "",
        "## 八步编排（按 flow.md 协议，每步门禁通过才进下一步）",
    ]
    for i, s in enumerate(taskbook["steps"], 1):
        lines.append(
            f"{i}. [{s['phase']}] {s['label']} — {s['action']}"
            f"（工具: {'/'.join(s['tools'])}；门禁: {s['gate']}）")
    lines += [
        "",
        "## 强制约束（必须遵守，否则产出不通过工作台验收）",
        "1. 检索必须走工作台工具 literature_search / build_references / web_search——禁止凭记忆编造文献。",
        "2. 写作走 generate section 分段生成（工作台已内联本节方法论），禁止跳过门禁。",
        "3. 拼装后必须 generate assemble（含逻辑校验）再 quality_check，报告 P0/P1/分数。",
        "4. 图表必须 figure_render、导出必须 export_docx——禁止手写绕过统一管线。",
        "5. 全程工具调用会写入工作台台账（tool_ledger.jsonl），process_audit 可追溯。",
        "",
        "完成后汇报：任务书每步状态、quality_check 分数与 P0/P1 清单、产出文件路径。",
    ]
    return "\n".join(lines)


# ── CLI（可选手动派发） ──

def main():
    import argparse
    ap = argparse.ArgumentParser(prog="runner", description="工作台任务派发")
    ap.add_argument("goal", help="写论文指令")
    ap.add_argument("--executor", default="dsh", help="dsh/claude/codex")
    ap.add_argument("--project", default="", help="项目路径")
    ap.add_argument("--journal", default="", help="目标期刊")
    ap.add_argument("--dry-run", action="store_true", help="只生成任务书不派发")
    ap.add_argument("--list", action="store_true", help="列出可用执行者")
    args = ap.parse_args()
    if args.list:
        for e in list_executors():
            print(f"  {e['name']:<8} {'✓' if e['available'] else '✗'} {e['note']}")
        return
    tb = build_taskbook(args.goal, project=args.project, journal=args.journal)
    prompt = taskbook_prompt(tb)
    if args.dry_run:
        print(prompt)
        return
    print(f"派发到 {args.executor} ...")
    r = dispatch(args.executor, prompt, cwd=args.project or None)
    if not r.get("ok"):
        print(f"✗ {r.get('error')}")
        sys.exit(1)
    text = str(r.get("text", ""))
    print(text[:3000] if text else "（无文本返回）")
    print(f"tool_calls: {len(r.get('tool_calls') or [])}")


if __name__ == "__main__":
    main()
