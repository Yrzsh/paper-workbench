# -*- coding: utf-8 -*-
"""CLI 通道工具台账补账（2026-09-07）。

背景: tool_ledger.jsonl 此前只在 MCP 通道记录, wb.py/toolbox.py/integration_qc.py
的 CLI 直调不落账, process_audit 的防绕过机制对 CLI 路径存在盲区（本项目实测）。
本模块让 CLI 关键动作统一落账; 台账失败不阻塞主流程。
"""
import json
from datetime import datetime
from pathlib import Path

_LEDGER = Path(__file__).parent / "data" / "tool_ledger.jsonl"


def log(tool, detail="", project=""):
    try:
        _LEDGER.parent.mkdir(parents=True, exist_ok=True)
        rec = {
            "ts": datetime.now().astimezone().isoformat(timespec="seconds"),
            "tool": tool,
            "channel": "cli",
        }
        if detail:
            rec["detail"] = str(detail)[:200]
        if project:
            rec["project"] = str(project)
        with _LEDGER.open("a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    except Exception:
        pass  # 台账失败不阻塞主流程
