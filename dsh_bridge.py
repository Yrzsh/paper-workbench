#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""DSH Bridge — 将论文工作台 Web UI 桥接到 DSH Agent。

通过 DSH 的 JSON-RPC API 创建会话、发送提示、轮询响应,
使工作台的 AI 任务能够利用 Agent 的技能系统和工具编排能力。
"""
import json
import os
import time
import uuid
import urllib.request
import urllib.error

DSH_URL = "http://127.0.0.1:3080"
DEFAULT_PRESET = "evolution"
DEFAULT_TIMEOUT = 300
POLL_INTERVAL = 3
# 复用会话的缓存文件（dsh 无 session.close RPC，每次新建会话会累积孤儿）
_SESSION_CACHE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".dsh_workbench_session")


def _rpc(method, payload, timeout=30):
    """发送 JSON-RPC 请求到 DSH,返回 result.value。"""
    body = json.dumps({
        "type": "client-request",
        "rpcId": str(uuid.uuid4()),
        "method": method,
        "payload": payload,
    }).encode("utf-8")
    req = urllib.request.Request(
        "%s/api/%s" % (DSH_URL, method),
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read()
            data = json.loads(raw.decode("utf-8"))
    except urllib.error.URLError as e:
        raise RuntimeError("DSH 不可达 (%s): %s" % (DSH_URL, e))
    except Exception as e:
        raise RuntimeError("DSH 请求异常: %s" % e)

    result = data.get("result", {})
    if not result.get("ok"):
        err = result.get("error", {})
        raise RuntimeError("DSH 错误 [%s]: %s" % (
            err.get("code", "?"),
            err.get("message", str(data)),
        ))
    return result.get("value")


def is_available():
    """检查 DSH 是否在运行。"""
    try:
        _rpc("host.describe", {}, timeout=5)
        return True
    except Exception:
        return False


def host_info():
    """获取 DSH 主机信息。"""
    return _rpc("host.describe", {}, timeout=5)


def list_presets():
    """列出可用的 Agent 预设。"""
    val = _rpc("agentPreset.list", {}, timeout=10)
    return [p.get("id") or p.get("name", "") for p in val.get("presets", [])]


def create_session(preset=DEFAULT_PRESET, cwd=None):
    """创建新的 DSH Agent 会话,返回 sessionId。"""
    payload = {"agentPreset": preset}
    if cwd:
        payload["cwd"] = cwd
    val = _rpc("session.create", payload, timeout=15)
    return val.get("sessionId", "")


def send_prompt(session_id, text):
    """向会话发送文本提示。"""
    return _rpc("session.prompt", {
        "sessionId": session_id,
        "mode": "queue",
        "content": [{"type": "text", "text": text}],
        "clientTimeZone": "Asia/Shanghai",
    }, timeout=15)


def get_history(session_id, max_messages=100):
    """获取会话事件历史。"""
    return _rpc("session.history", {
        "sessionId": session_id,
        "maxMessages": max_messages,
    }, timeout=15)


def _extract_text(events):
    """从事件列表中提取 assistant 的文本回复。"""
    texts = []
    tool_calls = []
    for e in events:
        ev = e.get("event", e)
        et = ev.get("type", "")

        if et == "assistant/message":
            content = ev.get("data", {}).get("message", {}).get("content", [])
            for block in content:
                if block.get("type") == "text" and block.get("text"):
                    texts.append(block["text"])

        elif et == "tool/call":
            data = ev.get("data", {})
            tool_calls.append({
                "tool": data.get("name", "?"),
                "status": data.get("status", "?"),
            })

        elif et == "tool/result":
            data = ev.get("data", {})
            result_text = data.get("result", "")
            if isinstance(result_text, str) and len(result_text) > 200:
                result_text = result_text[:200] + "..."
            if tool_calls:
                tool_calls[-1]["result_preview"] = result_text

    return {
        "text": "\n".join(texts) if texts else "",
        "tool_calls": tool_calls,
    }


def _is_turn_complete(events):
    """检查最新的 turn 是否已完成。"""
    for e in reversed(events):
        ev = e.get("event", e)
        if ev.get("type") == "turn/end":
            reason = ev.get("data", {}).get("reason", {}).get("kind", "")
            return reason in ("completed", "cancelled", "error")
    return False


def _get_max_seq(events):
    """获取事件列表中的最大 seq。"""
    return max((e.get("event", e).get("seq", 0) for e in events), default=0)


def _session_running(session_id):
    """通过 session.list 轻量检查会话是否仍在运行。"""
    items = list_sessions()
    for s in items:
        if s.get("sessionId") == session_id:
            return s.get("running", False)
    return False


def wait_for_response(session_id, timeout=DEFAULT_TIMEOUT, poll_interval=POLL_INTERVAL, since_seq=0):
    """轮询会话状态直到 turn 完成,返回响应文本和工具调用记录。

    优化:先用 session.list 轻量轮询 running 字段,
    仅在 running 变为 false 时才拉取完整历史提取结果。
    since_seq>0 时只提取 seq 大于它的事件(复用会话时隔离本轮响应)。
    """
    def _recent(events):
        if since_seq:
            return [e for e in events if e.get("event", e).get("seq", 0) > since_seq]
        return events

    deadline = time.time() + timeout

    while time.time() < deadline:
        time.sleep(poll_interval)
        try:
            if _session_running(session_id):
                continue
            # running=false,拉取完整历史
            hist = get_history(session_id, max_messages=200)
            events = _recent(hist.get("events", []))
            if not events:
                return {"text": "", "tool_calls": []}
            result = _extract_text(events)
            return result
        except Exception:
            continue

    # 超时:仍尝试拉取已有结果
    try:
        hist = get_history(session_id, max_messages=200)
        events = _recent(hist.get("events", []))
        result = _extract_text(events)
        if result["text"] or result["tool_calls"]:
            result["timeout"] = True
            return result
    except Exception:
        pass
    return {
        "text": "(超时: Agent 在 %ds 内未完成)" % timeout,
        "tool_calls": [],
        "timeout": True,
    }


def _get_or_create_session(preset=DEFAULT_PRESET, cwd=None):
    """复用一个长期会话,避免每次委托都新建导致孤儿会话堆积(dsh 无 session.close RPC)。
    缓存 session_id 到本地文件;若缓存的会话已不存在(dsh 重启等)则新建并更新缓存。"""
    sid = ""
    try:
        if os.path.exists(_SESSION_CACHE_FILE):
            with open(_SESSION_CACHE_FILE, encoding="utf-8") as f:
                sid = f.read().strip()
    except Exception:
        sid = ""
    if sid:
        try:
            for s in list_sessions():
                if s.get("sessionId") == sid:
                    return sid
        except Exception:
            pass
    sid = create_session(preset=preset, cwd=cwd)
    try:
        with open(_SESSION_CACHE_FILE, "w", encoding="utf-8") as f:
            f.write(sid)
    except Exception:
        pass
    return sid


def delegate_task(instruction, cwd=None, preset=DEFAULT_PRESET, timeout=DEFAULT_TIMEOUT):
    """端到端委托:复用会话→记录 seq 边界→发送提示→只提取本轮响应。"""
    session_id = _get_or_create_session(preset=preset, cwd=cwd)
    # 发送前记录最大 seq,复用会话时只提取本轮新产生的事件
    since_seq = 0
    try:
        hist = get_history(session_id, max_messages=200)
        since_seq = _get_max_seq(hist.get("events", []))
    except Exception:
        since_seq = 0
    send_prompt(session_id, instruction)
    result = wait_for_response(session_id, timeout=timeout, since_seq=since_seq)
    result["sessionId"] = session_id
    return result


def list_sessions():
    """列出当前所有会话。"""
    val = _rpc("session.list", {}, timeout=10)
    items = val.get("items", [])
    out = []
    for s in items:
        out.append({
            "sessionId": s.get("sessionId", ""),
            "running": s.get("running", False),
            "preset": s.get("agentPreset", ""),
            "cwd": s.get("cwd", ""),
        })
    return out
