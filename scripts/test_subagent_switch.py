# -*- coding: utf-8 -*-
"""test_subagent_switch.py — --via subagent 开关最小自测（mock 派发, 无真实网络）。

用法: python scripts/test_subagent_switch.py
覆盖:
  1. 子代理路径: 派发成功 → 去代码围栏 → 过门禁 → 落盘 + gen_state 条目 + 派发台账;
  2. 门禁失败重试: 重新派发且任务卡尾部附「上一轮未通过门禁」清单（不累积）;
  3. dsh 离线: 明确报错提示回退（不静默）;
  4. 开关关闭回归: wb.py generate section --dry-run 在默认与 --via normal 下输出一致,
     且不含子代理路径独有的「输出协议」（证明旧路径不变）。
"""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

WB = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(WB))

CONTRACT = """# 生成契约

契约状态：已锁定

## 1. 范围声明
测试范围：黑曲霉细胞工厂综述。

## 2. 章节大纲
| id | 标题 | 字数 | 要点 |
|---|---|---|---|
| S1 | Industrial Cell Factory | 300 | 代谢基础/发酵控制/展望 |

## 3. 图表契约
| 编号 | 类型 | 标题 | 图注 | 插入章节 | 数据来源 |
|---|---|---|---|---|---|

## 4. 引文分配
| ref编号 | 分配章节 | 支撑要点 |
|---|---|---|
| ref1 | S1 | 支撑全部要点 |

## 5. 术语表
Aspergillus niger 首次出现给全称。
"""

GOOD_TEXT = """### Metabolic Foundations

The industrial cell factory of Aspergillus niger may owe its dominance to a flexible carbon flux that appears to channel sugars toward organic acid secretion rather than biomass accumulation (1). Reported titers suggest that overflow metabolism is not a passive leak but a regulated response to nitrogen limitation, and the observed shifts in respiratory activity support this view (1). Such findings indicate that the factory phenotype emerges from coordinated gene expression rather than from single bottleneck enzymes, and comparative transcriptomics may help to disentangle these contributions (1).

### Fermentation Control

Industrial operation of the cell factory depends on morphology control, because pellet formation may limit oxygen transfer and thus acid yield (1). Data from stirred bioreactors suggest that moderate agitation appears to balance shear stress against mixing efficiency, and dissolved oxygen cascades may stabilise production across scales (1). These observations indicate that process parameters should be tuned as a system, and the factory concept therefore extends from strain engineering to bioreactor design (1).

### Outlook for Engineering

Future improvements of the industrial factory strain may combine promoter engineering with adaptive laboratory evolution, and early results suggest additive gains rather than single transformative edits (1). The cell factory framework also appears transferable to related acids, which suggests a broader design space than previously assumed (1). Cautious validation remains necessary, because laboratory observations may not extrapolate to industrial conditions, and staged scale-up studies will be required before firm conclusions can be drawn (1).
"""

# 故意引用池外编号 (99) → 门禁 P1, 触发重试
BAD_TEXT = GOOD_TEXT.replace("(1).", "(99).", 1)


def make_project(base):
    """最小项目夹具: state.json + 已锁定契约 + gen_state。"""
    proj = Path(base)
    (proj / "draft" / "sections").mkdir(parents=True)
    (proj / "state.json").write_text(json.dumps({"topic": "测试", "lang": "en"}), encoding="utf-8")
    (proj / "draft" / "contract.md").write_text(CONTRACT, encoding="utf-8")
    (proj / "draft" / "gen_state.json").write_text(json.dumps(
        {"created": "2026-08-23T00:00:00", "updated": "2026-08-23T00:00:00",
         "contract_locked": True, "sections": {}}, ensure_ascii=False), encoding="utf-8")
    return proj


def read_dispatch_log(proj):
    f = Path(proj) / "draft" / "orchestration" / "dispatch-log.jsonl"
    return [json.loads(ln) for ln in f.read_text(encoding="utf-8").splitlines() if ln.strip()] if f.exists() else []


def test_ok_path(monkey_dispatch):
    """1. 派发成功 → 过门禁 → 落盘/状态/台账。"""
    import runner, subagent_writer
    calls = []

    def fake(executor, task, cwd=None, timeout=900):
        calls.append({"executor": executor, "task": task, "cwd": cwd, "timeout": timeout})
        return {"ok": True, "text": "```markdown\n" + GOOD_TEXT + "\n```"}  # 顺带验证围栏剥离

    monkey_dispatch(runner, fake)
    with tempfile.TemporaryDirectory() as td:
        proj = make_project(td)
        r = subagent_writer.gen_section_via_subagent(str(proj), "S1", timeout=60, retry=1)
        assert r["ok"] and r["status"] == "done" and r["gate_passed"], f"envelope 异常: {r}"
        assert r["file"].startswith("S1-") and r["file"].endswith(".md"), f"文件命名异常: {r['file']}"
        assert (proj / "draft" / "sections" / r["file"]).exists(), "正文未落盘"
        assert calls and calls[0]["executor"] == "dsh" and calls[0]["timeout"] == 60
        assert "## 输出协议" in calls[0]["task"], "任务卡缺少输出协议"
        st = json.loads((proj / "draft" / "gen_state.json").read_text(encoding="utf-8"))
        e = st["sections"]["S1"]
        assert e["status"] == "done" and e["file"] == r["file"] and "ts" in e and "issues" in e
        log = read_dispatch_log(proj)
        assert len(log) == 1 and log[0]["ok"] is True and {"sid", "attempt", "elapsed", "words", "issues_n"} <= set(log[0])
    print("✔ test_ok_path")


def test_retry_path(monkey_dispatch):
    """2. 首轮门禁失败 → 重新派发附问题清单 → 次轮通过。"""
    import runner, subagent_writer
    calls = []
    seq = [BAD_TEXT, GOOD_TEXT]

    def fake(executor, task, cwd=None, timeout=900):
        calls.append(task)
        return {"ok": True, "text": seq[min(len(calls) - 1, len(seq) - 1)]}

    monkey_dispatch(runner, fake)
    with tempfile.TemporaryDirectory() as td:
        proj = make_project(td)
        r = subagent_writer.gen_section_via_subagent(str(proj), "S1", timeout=60, retry=1)
        assert len(calls) == 2, f"应派发 2 次, 实际 {len(calls)}"
        assert "上一轮未通过门禁" in calls[1], "重试任务卡未附问题清单"
        assert "上一轮未通过门禁" not in calls[0]
        assert calls[1].count("## 上一轮未通过门禁") == 1, "问题清单不应累积"
        assert r["ok"] and r["status"] == "done", f"重试后应通过: {r}"
        log = read_dispatch_log(proj)
        assert len(log) == 2 and log[0]["ok"] is False and log[1]["ok"] is True
        st = json.loads((proj / "draft" / "gen_state.json").read_text(encoding="utf-8"))
        assert st["sections"]["S1"]["attempts"] == 2
    print("✔ test_retry_path")


def test_offline(monkey_dispatch):
    """3. dsh 离线 → 明确报错提示回退, 不静默。"""
    import runner, subagent_writer

    def fake(executor, task, cwd=None, timeout=900):
        return {"ok": False, "error": "DSH Agent 离线（端口 3080 无响应）"}

    monkey_dispatch(runner, fake)
    with tempfile.TemporaryDirectory() as td:
        proj = make_project(td)
        r = subagent_writer.gen_section_via_subagent(str(proj), "S1", timeout=60, retry=1)
        assert not r["ok"] and r["status"] == "failed"
        assert "回退" in r["msg"] and "离线" in r["msg"], f"报错信息不足: {r['msg']}"
        log = read_dispatch_log(proj)
        assert len(log) == 1 and log[0]["ok"] is False
    print("✔ test_offline")


def test_switch_off_regression():
    """4. 开关关闭（默认）与 --via normal 的 dry-run 输出一致, 且不含子代理独有内容。"""
    with tempfile.TemporaryDirectory() as td:
        proj = make_project(td)
        outs = []
        for extra in ([], ["--via", "normal"]):
            p = subprocess.run([sys.executable, str(WB / "wb.py"), "generate", "section",
                                "--sid", "S1", "--dry-run", "--dir", str(proj)] + extra,
                               capture_output=True, text=True, encoding="utf-8", errors="replace")
            assert p.returncode == 0, f"dry-run 失败: {p.stderr}"
            outs.append(p.stdout)
        assert outs[0] == outs[1], "默认路径与 --via normal 输出不一致"
        assert "## 输出协议" not in outs[0], "旧路径混入了子代理输出协议"
        assert "## 目标章节: S1" in outs[0]
    print("✔ test_switch_off_regression")


def main():
    def monkey_dispatch(runner_mod, fake):
        runner_mod.dispatch = fake

    test_ok_path(monkey_dispatch)
    test_retry_path(monkey_dispatch)
    test_offline(monkey_dispatch)
    test_switch_off_regression()
    print("\n全部自测通过 ✓")


if __name__ == "__main__":
    main()
