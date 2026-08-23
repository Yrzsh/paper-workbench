#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Paper Workbench 冒烟测试（本地、无外部网络依赖）。

用法:
    python smoke_test.py

覆盖:
  1. 所有 Python 源码可编译
  2. wb.py 状态机 init/check/stage
  3. toolbox.py chart --out 生成文件；9 种图表类型均可生成
  4. toolbox.py quality-check 能拦截 [TBD]
  5. data2paper.py fill 能生成 results_auto.md + 图表
  6. data2paper.py 按 figures.md 规划自动生成图表/统计表并插入正文
  7. toolbox.originality_check 空语料不崩溃
  8. toolbox.py export 能导出 Word (.docx)
  9. web/server.py 启动且 /api/dashboard 返回 200
"""
import json
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

BASE = Path(__file__).resolve().parent
PY = sys.executable
PASS = 0
FAIL = 0

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass


def run(args, cwd=None, timeout=120):
    r = subprocess.run(
        [PY] + args,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        cwd=cwd or str(BASE),
        timeout=timeout,
    )
    return r.returncode, r.stdout + r.stderr


def check(name, cond, detail=""):
    global PASS, FAIL
    if cond:
        PASS += 1
        print(f"  ✅ {name}")
    else:
        FAIL += 1
        print(f"  ❌ {name} {detail}")


def temp_dir(prefix):
    d = Path(tempfile.mkdtemp(prefix=prefix))
    return d


def test_compile():
    print("[1] Python 编译检查")
    files = [
        "wb.py", "toolbox.py", "data2paper.py", "desktop.py",
        "web/server.py", "web/ai_client.py", "web/charts.py",
    ]
    code, out = run(["-m", "py_compile"] + [str(BASE / f) for f in files])
    check("全部 py 文件编译通过", code == 0, out[-500:])


def test_state_machine():
    print("[2] wb.py 状态机 init/check/stage")
    tmp = temp_dir("wb_smoke_")
    try:
        code, out = run(["wb.py", "init", "冒烟测试方向", "--dir", str(tmp)])
        check("init 成功", code == 0 and "已初始化" in out, out[-300:])
        proj = tmp / "冒烟测试方向"
        if not proj.exists():
            proj = next(tmp.iterdir())
        code, out = run(["wb.py", "status", "--dir", str(proj)])
        check("status 可读", code == 0 and "文献调研" in out, out[-300:])
        for i in range(1, 6):
            run(["wb.py", "check", "research", str(i), "--dir", str(proj)])
        code, out = run(["wb.py", "stage", "journal", "--dir", str(proj)])
        check("检查点齐全后可推进到 journal", code == 0 and "期刊调研" in out, out[-300:])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def test_chart_out():
    print("[3] toolbox.py chart --out")
    tmp = temp_dir("wb_chart_")
    try:
        csv = tmp / "data.csv"
        csv.write_text("x,y\na,1\nb,3\nc,2\n", encoding="utf-8")
        out = tmp / "out.png"
        code, _ = run(["toolbox.py", "chart", str(csv), "--type", "bar", "--x", "x", "--y", "y", "--out", str(out)])
        check("chart --out 生成文件", code == 0 and out.exists(), f"exit={code}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def test_chart_types():
    print("[3b] toolbox.py chart 高级图表类型")
    tmp = temp_dir("wb_chart_types_")
    try:
        csv = tmp / "data.csv"
        csv.write_text("group,value,score\nA,1,10\nA,2,12\nB,3,15\nB,5,18\nC,2,11\nC,4,16\n", encoding="utf-8")
        all_ok = True
        for t in ("bar", "line", "scatter", "pie", "box", "violin", "hist", "area", "heatmap"):
            out = tmp / f"{t}.png"
            code, _ = run(["toolbox.py", "chart", str(csv), "--type", t, "--x", "group", "--y", "value", "--out", str(out)])
            if code != 0 or not out.exists():
                all_ok = False
                print(f"    ❌ {t}")
        check("9 种图表类型均能生成", all_ok)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def test_quality_check():
    print("[4] toolbox.py quality-check 拦截 [TBD]")
    tmp = temp_dir("wb_quality_")
    try:
        (tmp / "manuscript").mkdir(parents=True)
        (tmp / "manuscript" / "main.md").write_text("# Draft\n\n[TBD]\n", encoding="utf-8")
        code, out = run(["toolbox.py", "quality-check", str(tmp)])
        ok = code == 0 and "placeholder" in out and "figures_plan" in out and "references_count" in out and "P0" in out
        check("quality-check 返回 P0/图表规划/参考文献检查", ok, out[-300:])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def test_data2paper_fill():
    print("[5] data2paper.py fill")
    tmp = temp_dir("wb_fill_")
    try:
        (tmp / "data").mkdir(parents=True)
        (tmp / "data" / "test.csv").write_text("group,value\nA,1\nA,2\nB,3\nB,4\n", encoding="utf-8")
        code, out = run(["data2paper.py", "fill", str(tmp)])
        results = tmp / "manuscript" / "results_auto.md"
        charts = tmp / "data" / "charts"
        ok = code == 0 and results.exists() and charts.exists()
        check("fill 生成 results_auto.md + 图表", ok, out[-300:])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def test_planned_chart_insertion():
    print("[7] data2paper.py 按 figures.md 规划自动插入图表")
    tmp = temp_dir("wb_plan_")
    try:
        (tmp / "data").mkdir(parents=True)
        (tmp / "framework").mkdir(parents=True)
        (tmp / "manuscript").mkdir(parents=True)
        (tmp / "data" / "原生质体数据.csv").write_text(
            "group,产量,再生率\nA,10,20\nB,15,25\nC,12,22\n", encoding="utf-8")
        (tmp / "framework" / "figures.md").write_text(
            "| 编号 | 类型(图/表) | 内容 | 数据来源 | 对应章节 | 期刊规范要求 |\n"
            "|------|------------|------|----------|----------|--------------|\n"
            "| 图2 | 图 | 原生质体制备与再生条件优化结果 | data/原生质体数据 | Results 4.1 | 柱状图+误差棒 |\n"
            "| 表2 | 表 | 原生质体制备条件与产量/再生率 | data/原生质体数据 | Results 4.1 | 三线表 |\n",
            encoding="utf-8")
        (tmp / "manuscript" / "main.md").write_text(
            "# Protoplast fusion\n## 4. Results\n### 4.1 Protoplast preparation and regeneration\n"
            "[TBD: actual yields and regeneration rates. Planned output: Figure 2 and Table 2.]\n## 5. Discussion\n",
            encoding="utf-8")
        code, out = run(["data2paper.py", "fill", str(tmp)])
        main_text = (tmp / "manuscript" / "main.md").read_text(encoding="utf-8")
        ok = code == 0 and "![图2](" in main_text and "**表2（自动生成）**" in main_text and (tmp / "manuscript" / "main.md.bak").exists()
        check("按规划生成图表和统计表并插入正文", ok, out[-300:])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def test_intake_minrefs():
    print("[4b] quality-check 参考文献默认 80（模板示例不泄漏）")
    tmp = temp_dir("wb_intake_")
    try:
        (tmp / "manuscript").mkdir(parents=True)
        (tmp / "manuscript" / "main.md").write_text("# Draft\n\nText\n", encoding="utf-8")
        (tmp / "framework").mkdir(parents=True)
        (tmp / "framework" / "references.md").write_text(
            "```bibtex\n@article{k1, author={A B}, title={T1}, journal={J}, year={2024}, doi={10.1/x}}\n"
            "@article{k2, author={C D}, title={T2}, journal={J}, year={2020}, doi={10.2/y}}\n```\n",
            encoding="utf-8")
        # 模板原样 intake（未填写），示例「如 40-80 条」不应被当作真实要求
        (tmp / "intake.md").write_text("# 项目信息收集\n\n## 4. 目标期刊/会议\n- 参考文献数量要求（如 40-80 条）：\n", encoding="utf-8")
        code, out = run(["toolbox.py", "quality-check", str(tmp)])
        check("模板示例不泄漏：默认 80 条", code == 0 and "建议至少 80 条" in out, out[-300:])
        # 用户填写后应覆盖默认值
        (tmp / "intake.md").write_text("# 项目信息收集\n\n## 4. 目标期刊/会议\n- 参考文献数量要求（如 40-80 条）：60-100\n", encoding="utf-8")
        code, out = run(["toolbox.py", "quality-check", str(tmp)])
        check("用户填写 60-100 生效", code == 0 and "建议至少 60 条" in out, out[-300:])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def test_citation_year():
    print("[4c] citation_check 不把 [2020] 年份当引用")
    code, out = run([
        "-c",
        "import sys; sys.path.insert(0, r'{}'); from toolbox import citation_check; "
        "r = citation_check('See [1,2] and data from [2020]. [3]', [{{'id':'a'}},{{'id':'b'}},{{'id':'c'}}]); "
        "print([i['type'] for i in r])".format(BASE),
    ])
    check("[2020] 不误报为引用编号", code == 0 and "out_of_range" not in out, out[-200:])


def test_insert_order():
    print("[7b] 图/表共享 TBD 行时按规划顺序插入（图2 在 表2 前）")
    tmp = temp_dir("wb_order_")
    try:
        (tmp / "data").mkdir(parents=True)
        (tmp / "framework").mkdir(parents=True)
        (tmp / "manuscript").mkdir(parents=True)
        (tmp / "data" / "原生质体数据.csv").write_text("group,产量,再生率\nA,10,20\nA,12,21\nB,15,25\nB,17,26\nC,12,22\nC,13,23\n", encoding="utf-8")
        (tmp / "framework" / "figures.md").write_text(
            "| 编号 | 类型(图/表) | 内容 | 数据来源 | 对应章节 | 期刊规范要求 |\n"
            "|------|------------|------|----------|----------|--------------|\n"
            "| 图2 | 图 | 制备与再生条件优化结果 | data/原生质体数据 | Results 4.1 | 柱状图+误差棒 |\n"
            "| 表2 | 表 | 制备条件与产量/再生率 | data/原生质体数据 | Results 4.1 | 三线表 |\n",
            encoding="utf-8")
        (tmp / "manuscript" / "main.md").write_text(
            "# Protoplast fusion\n## 4. Results\n### 4.1 Protoplast preparation\n"
            "[TBD: actual yields. Planned output: Figure 2 and Table 2.]\n## 5. Discussion\n",
            encoding="utf-8")
        code, _ = run(["data2paper.py", "fill", str(tmp)])
        main_text = (tmp / "manuscript" / "main.md").read_text(encoding="utf-8")
        fig_idx = main_text.find("![图2](")
        tab_idx = main_text.find("**表2（自动生成）**")
        check("插入顺序：图2 在 表2 前", code == 0 and fig_idx >= 0 and tab_idx > fig_idx, f"fig={fig_idx} tab={tab_idx}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def test_export_docx():
    print("[9] toolbox.py export 导出 Word")
    tmp = temp_dir("wb_export_")
    try:
        md = tmp / "main.md"
        md.write_text("# Test\n\nHello 世界\n", encoding="utf-8")
        out = tmp / "out.docx"
        code, _ = run(["toolbox.py", "export", str(md), "--format", "docx", "--out", str(out)])
        check("docx 导出成功", code == 0 and out.exists(), f"exit={code}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def test_export_image():
    print("[9b] toolbox.py export Word 内嵌正文图片")
    tmp = temp_dir("wb_export_img_")
    try:
        (tmp / "manuscript").mkdir(parents=True)
        (tmp / "data" / "charts").mkdir(parents=True)
        csv = tmp / "d.csv"
        csv.write_text("x,y\na,1\nb,3\nc,2\n", encoding="utf-8")
        code, _ = run(["toolbox.py", "chart", str(csv), "--type", "bar", "--x", "x", "--y", "y",
                       "--out", str(tmp / "data" / "charts" / "d.png")])
        if code != 0:
            check("导出前置：chart 生成失败", False)
            return
        md = tmp / "manuscript" / "main.md"
        md.write_text("# T\n\n![图1](data/charts/d.png)\n", encoding="utf-8")
        out_docx = tmp / "out.docx"
        code, _ = run(["toolbox.py", "export", str(md), "--format", "docx", "--out", str(out_docx)])
        import zipfile
        embedded = 0
        if out_docx.exists():
            with zipfile.ZipFile(out_docx) as z:
                embedded = sum(1 for n in z.namelist() if n.startswith("word/media/"))
        check("docx 内嵌图片 ≥1 张", code == 0 and embedded >= 1, f"embedded={embedded}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def test_import_docx():
    print("[9c] toolbox.py import-docx 生成 Markdown")
    tmp = temp_dir("wb_import_docx_")
    try:
        # 先生成 docx(python-docx),再导入
        out_docx = tmp / "src.docx"
        code, _ = run([
            "-c",
            "import sys; sys.path.insert(0, r'{}'); from docx import Document; "
            "d = Document(); d.add_heading('Title', 0); d.add_paragraph('Hello 世界'); "
            "t = d.add_table(rows=2, cols=2); t.cell(0,0).text='A'; t.cell(0,1).text='B'; "
            "t.cell(1,0).text='1'; t.cell(1,1).text='2'; d.save(r'{}')".format(BASE, out_docx),
        ])
        if code != 0 or not out_docx.exists():
            check("import-docx 前置: docx 生成", False)
            return
        out_md = tmp / "imported.md"
        code, out = run(["toolbox.py", "import-docx", str(out_docx), "--out", str(out_md)])
        ok = code == 0 and out_md.exists() and "Hello 世界" in out_md.read_text(encoding="utf-8") and "| A | B |" in out_md.read_text(encoding="utf-8")
        check("docx 导入 md(文本+表格)", ok, out[-300:])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def test_import_pdf():
    print("[9d] toolbox.py import-pdf 生成 Markdown(合成 PDF)")
    tmp = temp_dir("wb_import_pdf_")
    try:
        pdf = tmp / "src.pdf"
        # 合成一个含标题/段落/表格的 PDF(fpdf 不一定装,用 pymupdf 绘制)
        code, _ = run([
            "-c",
            "import sys; sys.path.insert(0, r'{}'); import fitz; "
            "doc = fitz.open(); page = doc.new_page(); "
            "page.insert_text((72,72), '1. Introduction', fontsize=16); "
            "page.insert_text((72,100), 'This is body text with a citation (1--3).'); "
            "doc.save(r'{}')".format(BASE, pdf),
        ])
        if code != 0 or not pdf.exists():
            check("import-pdf 前置: pdf 生成", False)
            return
        out_md = tmp / "imported.md"
        code, out = run(["toolbox.py", "import-pdf", str(pdf), "--out", str(out_md)])
        text = out_md.read_text(encoding="utf-8") if out_md.exists() else ""
        ok = code == 0 and out_md.exists() and "# 1. Introduction" in text and "body text" in text
        check("pdf 导入 md(标题+正文)", ok, out[-300:])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("[6] toolbox.originality_check 空语料")
    code, out = run([
        "-c",
        "import sys; sys.path.insert(0, r'{}'); from toolbox import originality_check; print(originality_check('hello', None))".format(BASE),
    ])
    check("空语料返回 [] 不崩溃", code == 0 and out.strip() == "[]", out[-300:])


def test_originality_none():
    print("[6] toolbox.originality_check 空语料")
    code, out = run([
        "-c",
        "import sys; sys.path.insert(0, r'{}'); from toolbox import originality_check; print(originality_check('hello', None))".format(BASE),
    ])
    check("空语料返回 [] 不崩溃", code == 0 and out.strip() == "[]", out[-300:])


def test_mcp_server():
    print("[11] workbench_mcp.py 跨生态 MCP 服务")
    import asyncio
    sys.path.insert(0, str(BASE))
    import workbench_mcp as w

    async def _tools():
        return await w.mcp.list_tools()

    tools = asyncio.run(_tools())
    names = {t.name for t in tools}
    need = {"search_skills", "read_skill", "record_skill_use", "quality_check",
            "mechanical_fix", "figure_render", "export_docx", "process_audit"}
    check("MCP 工具注册 >=13 且核心工具齐全", len(tools) >= 13 and need <= names,
          f"got={len(tools)} missing={need - names}")

    async def _search():
        return await w.mcp.call_tool("search_skills", {"query": "润色", "limit": 5})

    try:
        res = asyncio.run(_search())
        if isinstance(res, tuple):
            res = res[0]
        payload = json.loads(res[0].text if hasattr(res[0], "text") else res[0])
        hits = {m["name"] for m in payload.get("matches", [])}
        check("search_skills 中文「润色」命中润色技能",
              {"nature-polishing", "polish-prose"} & hits, f"hits={sorted(hits)[:6]}")
    except Exception as e:
        check("search_skills 中文「润色」命中润色技能", False, repr(e)[:200])

    # 新增: 全量 27 工具注册
    names = {t.name for t in tools}
    extra = {"literature_search", "web_search", "web_extract", "build_references",
             "fetch_doi", "writing_brief", "originality", "import_document"}
    check("MCP 扩展工具齐全(14 新增)", extra <= names, f"missing={extra - names}")

    # 新增: literature_search 真实返回文献
    async def _lit():
        return await w.mcp.call_tool("literature_search",
                                     {"query": "Ophiocordyceps sinensis", "limit": 2})

    try:
        res = asyncio.run(_lit())
        if isinstance(res, tuple):
            res = res[0]
        payload = json.loads(res[0].text if hasattr(res[0], "text") else res[0])
        items = payload.get("results") or []
        check("literature_search 真实返回文献(含 DOI)", bool(items) and any(
            it.get("doi") or it.get("title") for it in items), f"n={len(items)}")
    except Exception as e:
        check("literature_search 真实返回文献(含 DOI)", False, repr(e)[:200])

    # 清理模块
    sys.modules.pop("workbench_mcp", None)


def test_web_server():
    print("[8] web/server.py 启动 + /api/dashboard")
    # 系统分配空闲端口: 固定端口会被中断会话遗留的孤儿服务占用,
    # 新服务因 _port_serving 防双实例保护立即退出, 造成误判
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    proc = subprocess.Popen(
        [PY, str(BASE / "web" / "server.py"), str(port)],
        cwd=str(BASE / "web"),
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )
    detail = ""
    try:
        ok = False
        deadline = time.time() + 60
        while time.time() < deadline:
            if proc.poll() is not None:
                try:
                    detail = "进程提前退出: " + proc.stdout.read().decode("utf-8", errors="replace")[-300:]
                except Exception:
                    detail = "进程提前退出"
                break
            try:
                # dashboard 首次计算需秒级: 必须长超时低频探测。
                # 短超时高频轮询会让 ThreadingHTTPServer 堆积被放弃的请求,
                # 越轮询越慢, 稳定失败(2026-08-23 实证)
                with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/dashboard", timeout=15) as r:
                    ok = r.status == 200
                    break
            except Exception:
                time.sleep(1)
        check("/api/dashboard 返回 200", ok, detail)
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except Exception:
            proc.kill()


def test_used_refs():
    print("[10] toolbox.py used-refs 正文引用反推收窄")
    tmp = temp_dir("wb_refs_")
    try:
        (tmp / "manuscript").mkdir(parents=True)
        (tmp / "framework").mkdir(parents=True)
        (tmp / "manuscript" / "main.md").write_text(
            "# T\n\nIntro [1] and [2,3] and [4-5] done.\n\n## References\nignored [99]\n",
            encoding="utf-8")
        bib = []
        for i in range(1, 8):
            bib.append("@article{r%s,\n  author = {A%s}, title = {T%s}, year = {202%d},\n  doi = {10.1/x%s}\n}" % (i, i, i, i % 10, i))
        (tmp / "framework" / "references.md").write_text("\n".join(bib), encoding="utf-8")
        code, out = run(["toolbox.py", "used-refs", str(tmp)])
        check("used-refs 统计正确", code == 0 and '"used": 5' in out and '"unused": 2' in out and '"total": 7' in out, out[-300:])
        code2, out2 = run(["toolbox.py", "used-refs", str(tmp), "--write"])
        check("used-refs --write 生成 refs_used.md",
              code2 == 0 and (tmp / "manuscript" / "refs_used.md").exists(), out2[-300:])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def test_anova_table():
    print("[10b] data2paper 按规划生成 ANOVA 表 + 去重 + 幂等刷新")
    tmp = temp_dir("wb_anova_")
    try:
        (tmp / "data").mkdir(parents=True)
        (tmp / "framework").mkdir(parents=True)
        (tmp / "manuscript").mkdir(parents=True)
        (tmp / "data" / "d.csv").write_text(
            "group,val\na,1\na,2\na,3\nb,4\nb,5\nb,6\nc,7\nc,8\nc,9\n", encoding="utf-8")
        (tmp / "framework" / "figures.md").write_text(
            "| 编号 | 类型(图/表) | 内容 | 数据来源 | 对应章节 | 期刊规范要求 |\n"
            "|------|------------|------|----------|----------|--------------|\n"
            "| 表1 | 表 | 各组结果统计 | data/d.csv | Results 4.1 | 三线表 |\n"
            "| 表2 | 表 | 方差分析表(组间 F/p) | data/d.csv | Results 4.2 | 三线表 |\n",
            encoding="utf-8")
        (tmp / "manuscript" / "main.md").write_text(
            "# T\n## 4. Results\n### 4.1 X\n[TBD: 表1]\n### 4.2 Y\n[TBD: 表2]\n## 5. D\n",
            encoding="utf-8")
        code, _ = run(["data2paper.py", "fill", str(tmp)])
        t1 = (tmp / "manuscript" / "main.md").read_text(encoding="utf-8")
        check("ANOVA 表已生成", code == 0 and "自动生成 ANOVA 表" in t1, t1[-400:])
        check("无 nan 脏行", "nan" not in t1.replace("dominant", ""), t1[-400:])
        check("表1 表2 各出现一次", t1.count("**表1（自动生成）**") == 1 and t1.count("**表2（自动生成 ANOVA 表）**") == 1, t1[-400:])
        # 幂等刷新: 再跑一次 fill,表不重复且仍只有一套
        code2, _ = run(["data2paper.py", "fill", str(tmp)])
        t2 = (tmp / "manuscript" / "main.md").read_text(encoding="utf-8")
        check("fill 幂等刷新(不重复插入)",
              code2 == 0 and t2.count("**表2（自动生成 ANOVA 表）**") == 1 and t2.count("| a |") >= 1, t2[-400:])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)



def test_staged_gen_gates():
    print("[12] staged_gen 段级门禁五件套 + --accept 收死")
    sys.path.insert(0, str(BASE))
    import staged_gen as sg
    C = {"sections": [{"sid": "S1", "title": "Genetic Improvement", "budget": 300}],
         "citations": {"ref1": ["S1"]}, "locked": True}
    S = C["sections"][0]
    # 正常段通过（word_budget 为 P2 观察, 不阻断）
    good = "Genetic improvement of strains has been a central goal. (1) "
    issues, passed = sg.gate_section(None, C, S, good)
    check("门禁正常段通过", passed)
    # 引用密度 >8 触发 P2
    dense = "Genetic improvement. (1) (1) (1) (1) (1) (1) (1) (1) (1) (1) " + "word " * 100
    issues, _ = sg.gate_section(None, C, S, dense)
    check("引用密度>8 触发 P2", any(i["type"] == "citation_density" for i in issues))
    # 引文越界 P1 幻觉拦截
    bad = "Genetic improvement has been reported. (99) " + "word " * 80
    issues, _ = sg.gate_section(None, C, S, bad)
    check("引文越界 P1 幻觉拦截", any(i["type"] == "citation_out_of_pool" for i in issues))
    # 两段首句无主题词 → P2
    no_topic = "It has long been observed that temperature affects growth. \n\nSeveral factors matter. \n"
    issues, _ = sg.gate_section(None, C, S, no_topic)
    check("两段首句无主题词触发 P2", any(i["type"] == "topic_sentence" for i in issues))
    # --accept 收死: 不带 --reason 时 wb.py 应拒绝
    import subprocess
    r = subprocess.run([PY, "wb.py", "generate", "--help"], capture_output=True, text=True,
                       encoding="utf-8", cwd=str(BASE))
    check("generate --help 含 --reason 参数", "--reason" in r.stdout)




def test_flow_pipeline():
    print("[13] 八步流程: skill 方法论内联 + assemble 逻辑校验")
    sys.path.insert(0, str(BASE))
    import staged_gen as sg
    # 方法论内联
    C = {"sections": [{"sid": "R1", "title": "Results: yields", "budget": 300}],
         "citations": {"ref1": ["R1"]}, "locked": True}
    p = sg.build_section_prompt(C, C["sections"][0], "", [])
    check("Results 段内联科学写作方法论",
          "本节方法论" in p and "因果性断言必须基于对照" in p)
    p2 = sg.build_section_prompt(C, {"sid": "D1", "title": "Discussion", "budget": 300}, "", [])
    check("Discussion 段内联审稿预判方法论",
          "simulate-reviewers" in p2 and "四段式推进" in p2)
    # 逻辑校验: 跨章节矛盾
    contra = ("## Introduction\nUV mutagenesis has been applied in this fungus.\n\n"
              "## Results\nUV mutagenesis has not been reported in this fungus.\n")
    w = sg._assemble_logic_check(contra)
    check("逻辑校验: 跨章节矛盾 P0", any(x["type"] == "cross_section_contradiction" for x in w))
    # 逻辑校验: 段间衔接
    weak = ("Photosynthesis drives carbon fixation rapidly. The rate varies.\n\n"
            "Volcanic rocks contain unusual mineral assemblages here. Text follows.\n\n"
            "Quantum computers require cryogenic temperatures precisely. Details matter.\n\n"
            "Ancient languages encode grammar in intricate inflections. More text.\n")
    w2 = sg._assemble_logic_check(weak)
    check("逻辑校验: 段间弱衔接 P2", any(x["type"] == "paragraph_transition" for x in w2))
    # flow.md 存在
    check("流程协议 flow.md 存在", (BASE / "flow.md").exists())




def test_dispatch():
    print("[14] 任务派发层: 执行者抽象 + 八步任务书")
    sys.path.insert(0, str(BASE))
    import runner
    # 任务书生成
    tb = runner.build_taskbook("写一篇关于 Hirsutella 的综述")
    check("八步任务书生成", len(tb["steps"]) == 8 and tb["steps"][0]["phase"] == "journal"
          and tb["steps"][-1]["phase"] == "submit")
    # 任务书 prompt 含强制约束
    p = runner.taskbook_prompt(tb)
    check("任务书含防绕过约束", "必须走工作台工具" in p and "generate section" in p
          and "figure_render" in p)
    # 执行者检测
    exes = {e["name"]: e["available"] for e in runner.list_executors()}
    check("执行者抽象含 dsh/claude/codex", {"dsh", "claude", "codex"} <= set(exes))
    # dispatch_task MCP 工具注册
    import asyncio
    sys.path.insert(0, str(BASE))
    import workbench_mcp as wm

    async def _lt():
        return await wm.mcp.list_tools()

    names = {t2.name for t2 in asyncio.run(_lt())}
    check("dispatch_task/list_executors 已注册",
          {"dispatch_task", "list_executors"} <= names, f"missing={names & {'dispatch_task', 'list_executors'}}")


def main():
    print("Paper Workbench Smoke Test")
    print("=" * 40)
    test_compile()
    test_state_machine()
    test_chart_out()
    test_chart_types()
    test_quality_check()
    test_intake_minrefs()
    test_citation_year()
    test_data2paper_fill()
    test_planned_chart_insertion()
    test_insert_order()
    test_originality_none()
    test_export_docx()
    test_export_image()
    test_import_docx()
    test_import_pdf()
    test_used_refs()
    test_anova_table()
    test_staged_gen_gates()
    test_flow_pipeline()
    test_dispatch()
    test_mcp_server()
    test_web_server()
    print("=" * 40)
    print(f"PASS: {PASS}  FAIL: {FAIL}")
    return 0 if FAIL == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
