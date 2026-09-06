#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""litkb.py — 文献学习知识库（Literature Knowledge Base）

定位:
    老师布置文献的"学习中枢"。管理本地 PDF / DOI / arXiv 三通道文献，
    提供全文提取与缓存、SQLite FTS5 全文检索、AI 全文问答（带页码出处）、
    多篇对比、综述草稿、推荐排序。数据完全本地（data/litkb/），隐私安全。

与工作台协同:
    - AI 问答/对比/综述复用 web/ai_client.py（OpenAI 兼容直连；无 API Key 且
      DSH 在线时自动委托 dsh agent），沿用 app_config.json 配置;
    - export 可导出 references.md（```bibtex 块），直接喂给 litmap / refs-fix /
      写作管线，实现"读文献 → 写论文"闭环;
    - Web UI: 见 web/server.py /api/kb/* 与 web/index.html「文献知识库」页。

数据布局 (data/litkb/):
    library.json     文献元数据（id/title/authors/year/journal/doi/arxiv/...）
    pdfs/<id>.pdf    原始 PDF 副本
    texts/<id>.txt   提取的全文文本（缓存）
    index.db         SQLite + FTS5(trigram) 全文索引（文档级 + 段落级）

CLI:
    python litkb.py add <pdf路径|doi:10.xxxx|arxiv:2401.12345> [--tag 标签]
    python litkb.py list [--status s] [--tag t] [--json]
    python litkb.py search <关键词> [--n 10] [--json]
    python litkb.py ask <问题> [--ids id1 id2 ...] [--n-docs 3] [--json]
    python litkb.py compare <id1> <id2> [...]
    python litkb.py review <id...> [--out review-draft.md] [--topic 主题]
    python litkb.py rank <关键词> [--n 10] [--json]
    python litkb.py note <id> --text "笔记"     （--text 缺省则只读显示）
    python litkb.py status [id]
    python litkb.py remove <id>
    python litkb.py export [--out references.md] [--bib-only]

退出码: 0=成功；1=参数/数据错误；2=AI 未配置；3=网络/解析失败。纯标准库 + PyMuPDF。
"""
from __future__ import annotations

import argparse
import json
import re
import sqlite3
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path

ENGINE = Path(__file__).resolve().parent
DATA_DIR = ENGINE / "data" / "litkb"
PDF_DIR = DATA_DIR / "pdfs"
TXT_DIR = DATA_DIR / "texts"
LIBRARY = DATA_DIR / "library.json"
DB_PATH = DATA_DIR / "index.db"

# ai_client 复用：需要引擎根 + web/ 在 sys.path（ai_client 内部 import wb）
sys.path.insert(0, str(ENGINE))
sys.path.insert(0, str(ENGINE / "web"))
try:
    import ai_client  # type: ignore
except Exception:  # pragma: no cover
    ai_client = None

try:
    import fitz  # PyMuPDF
except ImportError:  # pragma: no cover
    fitz = None

try:
    import requests  # type: ignore
except ImportError:  # pragma: no cover
    requests = None

# ─────────────────────────── 基础工具 ───────────────────────────

_CJK_RE = re.compile(r"[\u4e00-\u9fff]")


def _now():
    return datetime.now().strftime("%Y-%m-%dT%H:%M:%S")


def _new_id():
    return "kb%04d" % int(time.time() * 1000 % 10000) + ("%04x" % int(time.time() * 1e6 % 0xFFFF))


def _load_library():
    if LIBRARY.exists():
        try:
            return json.loads(LIBRARY.read_text(encoding="utf-8"))
        except Exception:
            return []
    return []


def _save_library(items):
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    LIBRARY.write_text(json.dumps(items, ensure_ascii=False, indent=1), encoding="utf-8")


def _find_item(items, key):
    """按 id / doi / arxiv 前缀匹配。"""
    k = str(key).strip().lower()
    for it in items:
        if it.get("id") == key:
            return it
        if k and (it.get("doi") or "").lower() == k:
            return it
        if k and (it.get("arxiv") or "").lower() == k:
            return it
    return None


def _clean_doi(s):
    return re.sub(r"^(https?://(dx\.)?doi\.org/|doi:)", "", str(s).strip(), flags=re.I).strip().lower()


def _clean_arxiv(s):
    m = re.search(r"(\d{4}\.\d{4,5})(v\d+)?", str(s))
    return (m.group(1) if m else str(s).strip().lower()).replace("arxiv:", "")


def _http_get(url, timeout=30, headers=None):
    """requests 优先，无 requests 时 urllib 兜底；返回 bytes 或 None。"""
    hdrs = {"User-Agent": "Mozilla/5.0 (paper-workbench litkb)"}
    if headers:
        hdrs.update(headers)
    if requests is not None:
        try:
            r = requests.get(url, timeout=timeout, headers=hdrs)
            if r.status_code >= 400:
                return None
            return r.content
        except Exception:
            return None
    try:
        req = urllib.request.Request(url, headers=hdrs)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.read()
    except Exception:
        return None


def _http_get_text(url, timeout=30):
    b = _http_get(url, timeout=timeout)
    if b is None:
        return None
    for enc in ("utf-8", "gb18030", "latin-1"):
        try:
            return b.decode(enc)
        except Exception:
            continue
    return b.decode("utf-8", errors="replace")


# ─────────────────────────── PDF 全文提取 ───────────────────────────

def extract_pdf_text(pdf_path: Path) -> list[dict]:
    """用 PyMuPDF 逐页提取文本，返回 [{page, text}]。失败抛 RuntimeError。"""
    if fitz is None:
        raise RuntimeError("未安装 PyMuPDF：pip install PyMuPDF")
    doc = fitz.open(str(pdf_path))
    try:
        pages = []
        for pno in range(doc.page_count):
            t = doc[pno].get_text("text") or ""
            t = re.sub(r"[ \t]+", " ", t)
            t = re.sub(r"\n{3,}", "\n\n", t)
            if t.strip():
                pages.append({"page": pno + 1, "text": t.strip()})
        return pages
    finally:
        doc.close()


def _split_paras(pages: list[dict], max_len=550, overlap=80) -> list[dict]:
    """把整页文本切成带页码的重叠段落，供 FTS 定位与 AI 引用。"""
    paras = []
    for pg in pages:
        text = pg["text"]
        # 按空行/段落符粗分
        chunks = re.split(r"\n\s*\n", text)
        buf = ""
        for c in chunks:
            c = c.strip()
            if not c:
                continue
            if len(buf) + len(c) <= max_len:
                buf = (buf + "\n" + c).strip()
            else:
                if buf:
                    paras.append({"page": pg["page"], "text": buf})
                # 超长块直接切
                while len(c) > max_len:
                    paras.append({"page": pg["page"], "text": c[:max_len]})
                    c = c[max_len - overlap:]
                buf = c
        if buf:
            paras.append({"page": pg["page"], "text": buf})
    return paras


# ─────────────────────────── 数据库 / FTS5 ───────────────────────────

def _db():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(str(DB_PATH))
    con.execute("PRAGMA journal_mode=WAL")
    return con


def init_db():
    con = _db()
    con.execute(
        "CREATE TABLE IF NOT EXISTS fts_meta (schema_ver INTEGER)"
    )
    ver = con.execute("SELECT schema_ver FROM fts_meta LIMIT 1").fetchone()
    need_rebuild = ver is None or ver[0] < 2
    con.execute(
        "CREATE VIRTUAL TABLE IF NOT EXISTS fts_doc USING fts5("
        "id UNINDEXED, title, authors, journal, year, abstract, fulltext, tokenize='trigram')"
    )
    con.execute(
        "CREATE VIRTUAL TABLE IF NOT EXISTS fts_para USING fts5("
        "doc_id UNINDEXED, para_no UNINDEXED, page_no UNINDEXED, text, tokenize='trigram')"
    )
    if need_rebuild:
        # 旧 schema（无 fulltext 列）→ 重建表结构
        try:
            cols = [r[1] for r in con.execute("PRAGMA table_info(fts_doc)").fetchall()]
            if "fulltext" not in cols:
                con.execute("DROP TABLE IF EXISTS fts_doc")
                con.execute(
                    "CREATE VIRTUAL TABLE fts_doc USING fts5("
                    "id UNINDEXED, title, authors, journal, year, abstract, fulltext, tokenize='trigram')"
                )
        except sqlite3.OperationalError:
            pass
        con.execute("DELETE FROM fts_meta")
        con.execute("INSERT INTO fts_meta(schema_ver) VALUES(2)")
        # 重建存量文献索引
        for it in _load_library():
            try:
                reindex_item(it)
            except Exception:
                pass
    con.commit()
    con.close()


def reindex_item(it):
    """重建某篇文献的 FTS 索引（先删后插）。文档级含全文截断，段落级供页码定位。"""
    con = _db()
    doc_id = it["id"]
    con.execute("DELETE FROM fts_doc WHERE id=?", (doc_id,))
    con.execute("DELETE FROM fts_para WHERE doc_id=?", (doc_id,))
    fulltext = ""
    txt_path = TXT_DIR / f"{doc_id}.txt"
    if txt_path.exists():
        raw = txt_path.read_text(encoding="utf-8", errors="replace")
        fulltext = re.sub(r"PAGE\s*\d+\s*", " ", raw)[:40000]  # 截断控体积，覆盖引言/方法/结论
    con.execute(
        "INSERT INTO fts_doc(id,title,authors,journal,year,abstract,fulltext) VALUES(?,?,?,?,?,?,?)",
        (
            doc_id,
            it.get("title", ""),
            "; ".join(it.get("authors", [])),
            it.get("journal", ""),
            str(it.get("year", "")),
            it.get("abstract", "") or "",
            fulltext,
        ),
    )
    if txt_path.exists():
        raw = txt_path.read_text(encoding="utf-8", errors="replace")
        pages = []
        for chunk in re.split(r"\n{3,}(?=PAGE \d+|\bPAGE\d+\b)", raw):
            if chunk.strip():
                m = re.search(r"PAGE\s*(\d+)", chunk)
                pages.append({"page": int(m.group(1)) if m else len(pages) + 1,
                              "text": re.sub(r"^PAGE\s*\d+\s*[:：]?\s*", "", chunk, flags=re.I).strip()})
        for pno, para in enumerate(_split_paras(pages)):
            con.execute(
                "INSERT INTO fts_para(doc_id,para_no,page_no,text) VALUES(?,?,?,?)",
                (doc_id, pno, para["page"], para["text"]),
            )
    con.commit()
    con.close()


def save_fulltext(doc_id: str, pages: list[dict]):
    TXT_DIR.mkdir(parents=True, exist_ok=True)
    with (TXT_DIR / f"{doc_id}.txt").open("w", encoding="utf-8") as f:
        for pg in pages:
            f.write(f"PAGE {pg['page']}\n{pg['text']}\n\n")


def _sanitize_match(q):
    """把用户查询转成 trigram 安全短语，过滤过短 token。"""
    toks = re.findall(r"[A-Za-z0-9][A-Za-z0-9\-_.]*|[\u4e00-\u9fff]{3,}", q)
    return [t for t in toks if len(t) >= 3]


def _match_expr(q):
    toks = _sanitize_match(q)
    if not toks:
        return None
    return " AND ".join('"%s"' % t.replace('"', "") for t in toks)


def _like_fallback(table, q, extra_sql="", extra_args=(), limit=20):
    con = _db()
    like = f"%{q}%"
    if table == "fts_doc":
        sql = ("SELECT id,title,authors,journal,year,abstract FROM fts_doc "
               f"WHERE (title LIKE ? OR authors LIKE ? OR abstract LIKE ?) {extra_sql} LIMIT ?")
        rows = con.execute(sql, (like, like, like, *extra_args, limit)).fetchall()
        cols = ["id", "title", "authors", "journal", "year", "abstract"]
    else:
        sql = ("SELECT doc_id,para_no,page_no,text FROM fts_para "
               f"WHERE text LIKE ? {extra_sql} LIMIT ?")
        rows = con.execute(sql, (like, *extra_args, limit)).fetchall()
        cols = ["doc_id", "para_no", "page_no", "text"]
    con.close()
    return [dict(zip(cols, r)) for r in rows]


def search_docs(q, n=10, status=None):
    """文档级检索，返回 [{id,title,authors,journal,year,abstract,score}]（按相关度降序）。"""
    q = (q or "").strip()
    if not q:
        return []
    con = _db()
    expr = _match_expr(q)
    out = []
    if expr:
        try:
            rows = con.execute(
                "SELECT id,title,authors,journal,year,abstract,bm25(fts_doc) AS s "
                "FROM fts_doc WHERE fts_doc MATCH ? ORDER BY s LIMIT ?",
                (expr, max(n * 3, 30)),
            ).fetchall()
            for r in rows:
                out.append({"id": r[0], "title": r[1], "authors": r[2], "journal": r[3],
                            "year": r[4], "abstract": r[5], "score": round(-r[6], 3)})
        except sqlite3.OperationalError:
            out = []
    if not out:
        out = [dict(r) for r in _like_fallback("fts_doc", q, limit=max(n * 3, 30))]
    # 合并 library 状态
    lib = {it["id"]: it for it in _load_library()}
    res = []
    for r in out:
        it = lib.get(r["id"])
        if status and it and it.get("status") != status:
            continue
        r["status"] = (it or {}).get("status", "")
        r["has_fulltext"] = bool(it and it.get("has_fulltext"))
        res.append(r)
    con.close()
    return res[:n]


def search_paras(q, n=10, doc_ids=None):
    """段落级检索，返回 [{doc_id,page_no,text,score}]（供 ask 定位页码）。"""
    q = (q or "").strip()
    if not q:
        return []
    con = _db()
    expr = _match_expr(q)
    extra = ""
    args = []
    if doc_ids:
        ph = ",".join("?" for _ in doc_ids)
        extra = f" AND doc_id IN ({ph})"
        args.extend(doc_ids)
    out = []
    if expr:
        try:
            rows = con.execute(
                "SELECT doc_id,para_no,page_no,text,bm25(fts_para) AS s "
                f"FROM fts_para WHERE fts_para MATCH ? {extra} ORDER BY s LIMIT ?",
                (expr, *args, n * 2),
            ).fetchall()
            out = [{"doc_id": r[0], "page_no": r[2], "text": r[3][:800], "score": round(-r[4], 3)}
                   for r in rows]
        except sqlite3.OperationalError:
            out = []
    if not out:
        rows = _like_fallback("fts_para", q, extra_sql=extra or "", extra_args=doc_ids or (), limit=n * 2)
        out = [{"doc_id": r["doc_id"], "page_no": r["page_no"], "text": r["text"][:800],
                "score": 0.0} for r in rows]
    con.close()
    return out[:n]


# ─────────────────────────── 在线获取 ───────────────────────────

def _arxiv_meta(aid: str) -> dict:
    url = f"http://export.arxiv.org/api/query?id_list={urllib.parse.quote(aid)}"
    xml = _http_get_text(url, timeout=40)
    if not xml:
        raise RuntimeError(f"arXiv API 无响应: {aid}")
    # 只解析第一个 <entry> 块（feed 级 title 是 "arXiv Query: ..." 噪音）
    m = re.search(r"<entry>([\s\S]*?)</entry>", xml)
    if not m:
        raise RuntimeError(f"arXiv 未找到条目: {aid}")
    entry = m.group(1)

    def _f(tag):
        m = re.search(rf"<{tag}[^>]*>(.*?)</{tag}>", entry, re.S)
        return (m.group(1).strip() if m else "") or ""
    title = re.sub(r"\s+", " ", _f("title")).strip()
    if not title:
        raise RuntimeError(f"arXiv 未找到条目: {aid}")
    authors = [re.sub(r"\s+", " ", a).strip() for a in re.findall(r"<name>([^<]+)</name>", entry)]
    year = ""
    m = re.search(r"<published>(\d{4})", entry)
    if m:
        year = m.group(1)
    abstract = re.sub(r"\s+", " ", _f("summary")).strip()
    return {"title": title, "authors": authors, "year": year, "journal": "arXiv",
            "arxiv": aid, "abstract": abstract}


def _download_arxiv_pdf(aid: str, dest: Path) -> bool:
    PDF_DIR.mkdir(parents=True, exist_ok=True)
    for base in ("https://arxiv.org/pdf/", "https://export.arxiv.org/pdf/"):
        b = _http_get(base + aid, timeout=60,
                      headers={"Accept": "application/pdf"})
        if b and b[:4] == b"%PDF":
            dest.write_bytes(b)
            return True
    return False


def _crossref_meta(doi: str) -> dict:
    url = f"https://api.crossref.org/works/{urllib.parse.quote(doi)}"
    data = _http_get(url, timeout=40, headers={"Accept": "application/json"})
    if not data:
        raise RuntimeError(f"CrossRef 无响应: {doi}")
    try:
        msg = json.loads(data.decode("utf-8", errors="replace"))["message"]
    except Exception as e:
        raise RuntimeError(f"CrossRef 解析失败: {e}") from e
    title = (msg.get("title") or [""])[0]
    if not title:
        raise RuntimeError(f"DOI 未找到条目: {doi}")
    authors = []
    for a in msg.get("author", [])[:30]:
        nm = " ".join(x for x in (a.get("given"), a.get("family")) if x)
        if nm:
            authors.append(nm)
    year = ""
    for k in ("published-print", "published-online", "issued", "created"):
        if msg.get(k, {}).get("date-parts"):
            year = str(msg["k"][0]) if False else str(msg.get(k, {}).get("date-parts", [[]])[0][0] or "")
            break
    abstract = re.sub(r"\s+", " ", msg.get("abstract", "") or "").strip()
    journal = (msg.get("container-title") or [""])[0]
    return {"title": title, "authors": authors, "year": year, "journal": journal,
            "doi": doi, "abstract": abstract}


def _try_download_oa_pdf(doi: str, dest: Path) -> bool:
    """尝试经 doi.org 内容协商拿开放获取 PDF；失败返回 False（不报错）。"""
    try:
        b = _http_get("https://doi.org/" + urllib.parse.quote(doi, safe=""),
                      timeout=50, headers={"Accept": "application/pdf"})
        if b and b[:4] == b"%PDF":
            dest.write_bytes(b)
            return True
    except Exception:
        pass
    return False


def add_pdf_file(pdf_path, tags=None) -> dict:
    """本地 PDF 入库。"""
    p = Path(pdf_path)
    if not p.exists():
        raise RuntimeError(f"PDF 文件不存在: {pdf_path}")
    if p.suffix.lower() != ".pdf":
        raise RuntimeError(f"不是 PDF 文件: {p.name}")
    items = _load_library()
    pages = extract_pdf_text(p)
    item = {
        "id": _new_id(),
        "title": p.stem.replace("_", " ").replace("-", " ").strip() or p.name,
        "authors": [],
        "year": "",
        "journal": "",
        "doi": "",
        "arxiv": "",
        "source": "pdf",
        "local_path": str(p),
        "has_fulltext": bool(pages),
        "abstract": "",
        "tags": tags or [],
        "status": "unread",
        "note": "",
        "pages": len(pages),
        "added_at": _now(),
    }
    items.append(item)
    _save_library(items)
    if pages:
        save_fulltext(item["id"], pages)
        reindex_item(item)
    return item


def add_doi(doi, tags=None, download_pdf=True) -> dict:
    """DOI 入库：CrossRef 元数据 + 尝试 OA PDF。"""
    doi = _clean_doi(doi)
    if not doi:
        raise RuntimeError("DOI 为空")
    items = _load_library()
    if _find_item(items, doi):
        raise RuntimeError(f"文献已存在: {doi}")
    meta = _crossref_meta(doi)
    item = {
        "id": _new_id(),
        "title": meta["title"], "authors": meta["authors"], "year": meta["year"],
        "journal": meta["journal"], "doi": doi, "arxiv": "",
        "source": "doi", "local_path": "", "has_fulltext": False,
        "abstract": meta["abstract"], "tags": tags or [], "status": "unread",
        "note": "", "pages": 0, "added_at": _now(),
    }
    if download_pdf:
        PDF_DIR.mkdir(parents=True, exist_ok=True)
        dest = PDF_DIR / f"{item['id']}.pdf"
        if _try_download_oa_pdf(doi, dest):
            try:
                pages = extract_pdf_text(dest)
                if pages:
                    item["has_fulltext"] = True
                    item["local_path"] = str(dest)
                    item["pages"] = len(pages)
                    item["abstract"] = item["abstract"] or " ".join(
                        re.sub(r"\s+", " ", p["text"]) for p in pages[:2])[:1200]
            except Exception:
                pass
    items.append(item)
    _save_library(items)
    reindex_item(item)
    return item


def add_arxiv(aid, tags=None) -> dict:
    """arXiv 入库：API 元数据 + PDF 下载。"""
    aid = _clean_arxiv(aid)
    if not aid:
        raise RuntimeError("arXiv ID 为空")
    items = _load_library()
    if _find_item(items, aid):
        raise RuntimeError(f"文献已存在: {aid}")
    meta = _arxiv_meta(aid)
    item = {
        "id": _new_id(),
        "title": meta["title"], "authors": meta["authors"], "year": meta["year"],
        "journal": meta["journal"], "doi": "", "arxiv": aid,
        "source": "arxiv", "local_path": "", "has_fulltext": False,
        "abstract": meta["abstract"], "tags": tags or [], "status": "unread",
        "note": "", "pages": 0, "added_at": _now(),
    }
    dest = PDF_DIR / f"{item['id']}.pdf"
    if _download_arxiv_pdf(aid, dest):
        try:
            pages = extract_pdf_text(dest)
            if pages:
                item["has_fulltext"] = True
                item["local_path"] = str(dest)
                item["pages"] = len(pages)
                item["abstract"] = item["abstract"] or " ".join(
                    re.sub(r"\s+", " ", p["text"]) for p in pages[:2])[:1200]
        except Exception:
            pass
    items.append(item)
    _save_library(items)
    reindex_item(item)
    return item


# ─────────────────────────── AI 问答 / 对比 / 综述 ───────────────────────────

def _ai_chat(system, user):
    if ai_client is None:
        raise RuntimeError("无法加载 ai_client")
    try:
        return ai_client.chat([{"role": "system", "content": system},
                               {"role": "user", "content": user}])
    except RuntimeError as e:
        if "未配置完整" in str(e):
            raise RuntimeError(f"AI 未配置完整: {e}") from e
        raise


def ask(question, ids=None, n_docs=3) -> dict:
    """全文问答。返回 {answer, refs:[{id,title,page}]}。"""
    q = (question or "").strip()
    if not q:
        raise RuntimeError("问题为空")
    items = _load_library()
    by_id = {it["id"]: it for it in items}
    if ids:
        sel = [by_id.get(i) for i in ids if by_id.get(i)]
        if not sel:
            raise RuntimeError("指定的文献 id 不存在")
    else:
        sel = [by_id[r["id"]] for r in search_docs(q, n=n_docs) if r["id"] in by_id]
        if not sel:
            # 退化为最新若干篇
            sel = sorted(items, key=lambda x: x.get("added_at", ""), reverse=True)[:n_docs]
    if not sel:
        raise RuntimeError("文献库为空，请先 add 文献")
    # 检索相关段落
    paras = search_paras(q, n=10, doc_ids=[it["id"] for it in sel if it.get("has_fulltext")])
    seen = {}
    for p in paras:
        seen.setdefault(p["doc_id"], []).append(p)
    frags = []
    refs = []
    for it in sel:
        pid = it["id"]
        label = it.get("title", pid)[:70]
        if seen.get(pid):
            for p in seen[pid][:3]:
                frags.append(f"[文献: {label} | 页码 p.{p['page_no']}]\n{p['text']}\n")
                refs.append({"id": pid, "title": label, "page": p["page_no"]})
        elif it.get("abstract"):
            frags.append(f"[文献: {label} | 摘要]\n{it['abstract'][:900]}\n")
            refs.append({"id": pid, "title": label, "page": 0})
    if not frags:
        raise RuntimeError("没有可用的文献内容（既无全文也无摘要）")
    system = ("你是科研文献助教。严格基于提供的文献片段回答问题；回答必须标注引用"
              "（如「[标题, p.3]」）；片段没有的信息明确说「文献中未提及」，禁止编造。")
    user = "## 文献片段\n\n" + "\n".join(frags) + "\n## 问题\n" + q + \
           "\n\n请用中文回答（保留原文术语），结论给引用出处。"
    answer = _ai_chat(system, user)
    return {"answer": answer.strip(), "refs": refs[:12]}


def _item_profile(it, max_chars=1500) -> str:
    parts = [f"标题: {it.get('title','')}"]
    if it.get("authors"):
        parts.append("作者: " + ", ".join(it["authors"][:8]))
    if it.get("year"):
        parts.append("年份: " + str(it["year"]))
    if it.get("journal"):
        parts.append("出处: " + str(it["journal"]))
    if it.get("abstract"):
        parts.append("摘要: " + it["abstract"][:max_chars])
    txt = TXT_DIR / f"{it['id']}.txt"
    if txt.exists():
        raw = txt.read_text(encoding="utf-8", errors="replace")
        raw = re.sub(r"PAGE\s*\d+\s*", "", raw)
        # 取开头 15% + 结尾 10% 作为方法/结论近似（长文控制 token）
        seg = raw[:max_chars * 3]
        parts.append("全文节选: " + " ".join(seg.split())[:max_chars * 2])
    return "\n".join(parts)


def compare(ids) -> str:
    """多篇对比 → Markdown。"""
    items = _load_library()
    by_id = {it["id"]: it for it in items}
    sel = [by_id.get(i) for i in ids if by_id.get(i)]
    if len(sel) < 2:
        raise RuntimeError("对比至少需要 2 篇文献（请传 2 个以上 id）")
    if len(sel) > 6:
        sel = sel[:6]
    profiles = "\n\n".join(f"[文献{i + 1}]\n" + _item_profile(it) for i, it in enumerate(sel))
    system = ("你是科研对比分析助手。基于提供的文献资料，输出结构化对比 Markdown："
              "①对比表格（研究问题/方法/数据与实验/主要发现/局限，每行一篇文献，列比特征）；"
              "②关键差异一句话总结；③若存在互补或冲突，指出具体在哪一点。"
              "表格内容必须来自文献资料，资料缺失的格子填「未提及」。")
    user = "## 待对比文献\n\n" + profiles + "\n\n请输出对比分析（中文，保留原文术语）。"
    return _ai_chat(system, user)


def review(ids, topic="", out=None) -> dict:
    """多篇文献综述草稿 → Markdown（可写文件）。"""
    items = _load_library()
    by_id = {it["id"]: it for it in items}
    sel = [by_id.get(i) for i in ids if by_id.get(i)]
    if not sel:
        raise RuntimeError("未找到指定文献")
    if len(sel) > 10:
        sel = sel[:10]
    profiles = "\n\n".join(f"[文献{i + 1}]\n" + _item_profile(it, max_chars=1000)
                           for i, it in enumerate(sel))
    system = ("你是学术综述写作助手。基于给定文献资料生成「文献综述」草稿 Markdown："
              "①引言段（领域背景+综述范围）；②按主题/技术路线组织 2-4 个分类小节"
              "（每篇文献在相关小节中用 [n] 标注，编号与文献序号一致）；"
              "③研究缺口小结。要求：脉络清晰、归类合理、只基于给定资料、禁止编造。")
    t = f"（综述主题：{topic}）" if topic else ""
    user = f"## 待综述文献{t}\n\n" + profiles + "\n\n请输出综述草稿（中文，保留原文术语）。"
    text = _ai_chat(system, user)
    result = {"markdown": text.strip()}
    if out:
        Path(out).parent.mkdir(parents=True, exist_ok=True)
        Path(out).write_text(text.strip(), encoding="utf-8")
        result["file"] = str(Path(out).resolve())
    return result


# ─────────────────────────── 推荐排序 ───────────────────────────

def _year_score(year):
    try:
        y = int(year)
    except Exception:
        return 0.0
    this = datetime.now().year
    if y >= this - 2:
        return 2.0
    if y >= this - 5:
        return 1.0
    return 0.0


def rank(q, n=10) -> list[dict]:
    """按查询相关度 + 年份新鲜度排序文献，输出带理由。"""
    q = (q or "").strip()
    items = _load_library()
    if not q:
        docs = []
    else:
        docs = search_docs(q, n=max(n * 4, 40))
    by_id = {it["id"]: it for it in items}
    ranked = []
    for r in docs:
        it = by_id.get(r["id"])
        if not it:
            continue
        score = r.get("score", 0.0)
        reasons = []
        if r.get("score"):
            reasons.append("全文相关度高")
        ysc = _year_score(it.get("year"))
        if ysc:
            reasons.append(f"{it.get('year')} 年较新")
        title = (it.get("title") or "")
        if q.lower() in title.lower() or any(t.lower() in title.lower() for t in _sanitize_match(q)):
            score += 3
            reasons.append("标题直接命中")
        score += ysc * 2
        ranked.append({
            "id": it["id"], "title": it["title"], "authors": it.get("authors", [])[:3],
            "year": it.get("year", ""), "journal": it.get("journal", ""),
            "score": round(score, 2), "reasons": reasons,
            "status": it.get("status", ""), "has_fulltext": bool(it.get("has_fulltext")),
        })
    ranked.sort(key=lambda x: -x["score"])
    if not ranked:
        # 无全文匹配时按年份 + 标题词频粗排
        kws = _sanitize_match(q)
        for it in sorted(items, key=lambda x: -(int(x.get("year") or 0))):
            title = (it.get("title") or "") + " " + (it.get("abstract") or "")
            hits = sum(1 for k in kws if k.lower() in title.lower())
            if hits:
                ranked.append({
                    "id": it["id"], "title": it["title"], "authors": it.get("authors", [])[:3],
                    "year": it.get("year", ""), "journal": it.get("journal", ""),
                    "score": round(hits + _year_score(it.get("year")) * 2, 2),
                    "reasons": [f"元数据命中 {hits} 处"],
                    "status": it.get("status", ""), "has_fulltext": bool(it.get("has_fulltext")),
                })
    return ranked[:n]


# ─────────────────────────── 导出 ───────────────────────────

def export_bibtex(items) -> str:
    """导出参考文献 BibTeX（供 litmap / refs-fix / 写作管线使用）。"""
    out = []
    for i, it in enumerate(items):
        key = f"litkb{i + 1:02d}"
        t = it.get("title", "Untitled").strip()
        etype = "article"
        fields = []
        if it.get("authors"):
            fields.append("  author = {%s}" % " and ".join(it["authors"]))
        if it.get("year"):
            fields.append(f"  year = {{{it['year']}}}")
        if it.get("journal"):
            fields.append(f"  journal = {{{it['journal']}}}")
        if it.get("doi"):
            fields.append(f"  doi = {{{it['doi']}}}")
        if it.get("arxiv"):
            etype = "misc"
            fields.append(f"  eprint = {{{it['arxiv']}}}")
            fields.append("  archivePrefix = {arXiv}")
        if it.get("abstract"):
            fields.append("  abstract = {%s}" % re.sub(r"[{}]", " ", it["abstract"]))
        out.append(f"@{etype}{{{key},\n  title = {{{t}}},\n" + "\n".join(fields) + "\n}")
    return "\n\n".join(out)


# ─────────────────────────── CLI ───────────────────────────

def _p(it):
    au = ", ".join(it.get("authors", [])[:3]) + (" et al." if len(it.get("authors", [])) > 3 else "")
    ft = "📄全文" if it.get("has_fulltext") else "·元数据"
    return (f"{it['id']}  [{it.get('status','unread')}] {ft}\n"
            f"  {it.get('title','?')}\n"
            f"  {au} | {it.get('year','?')} | {it.get('journal','')} | 入库 {it.get('added_at','')}")


def cmd_add(args):
    src = args.src
    tags = [t.strip() for t in (args.tag or "").split(",") if t.strip()]
    low = src.lower()
    try:
        if low.startswith("doi:") or low.startswith("10."):
            it = add_doi(low, tags=tags)
        elif low.startswith("arxiv:") or re.match(r"^\d{4}\.\d{4,5}", low):
            it = add_arxiv(low, tags=tags)
        elif low.endswith(".pdf"):
            it = add_pdf_file(src, tags=tags)
        else:
            raise RuntimeError("无法识别来源：支持 本地PDF路径 / doi:10.xxx / arxiv:2401.12345")
    except RuntimeError as e:
        print(f"✗ {e}")
        return 1
    print(f"✔ 已入库：\n{_p(it)}")
    return 0


def cmd_list(args):
    items = _load_library()
    if args.status:
        items = [i for i in items if i.get("status") == args.status]
    if args.tag:
        items = [i for i in items if args.tag in (i.get("tags") or [])]
    if args.json:
        print(json.dumps(items, ensure_ascii=False, indent=1))
        return 0
    if not items:
        print("（文献库为空。用 `litkb add <pdf|doi:10.xxx|arxiv:xxx>` 添加）")
        return 0
    print(f"共 {len(items)} 篇：\n")
    for it in sorted(items, key=lambda x: x.get("added_at", ""), reverse=True):
        print(_p(it) + "\n")
    return 0


def cmd_search(args):
    res = search_docs(args.query, n=args.n)
    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=1))
        return 0
    if not res:
        print(f"（无匹配。关键词: {args.query}）")
        return 0
    print(f"「{args.query}」匹配 {len(res)} 篇：\n")
    for i, r in enumerate(res, 1):
        print(f"{i}. [{r['score']}] {r['title']}  ({r['year']} | {r['journal']})  {r['id']}")
    return 0


def cmd_ask(args):
    try:
        r = ask(args.question, ids=args.ids, n_docs=args.n_docs)
    except RuntimeError as e:
        if args.json:
            print(json.dumps({"ok": False, "error": str(e)}, ensure_ascii=False))
        else:
            print(f"✗ {e}")
        return 2 if "AI 未配置" in str(e) else 1
    if args.json:
        print(json.dumps({"ok": True, **r}, ensure_ascii=False))
        return 0
    print(r["answer"])
    if r["refs"]:
        print("\n—— 引用出处 ——")
        for ref in r["refs"]:
            pg = f" p.{ref['page']}" if ref.get("page") else ""
            print(f"  · {ref['title']}{pg}")
    return 0


def cmd_compare(args):
    if not args.ids:
        if args.json:
            print(json.dumps({"ok": False, "error": "请至少传 2 个文献 id"}, ensure_ascii=False))
        else:
            print("✗ 请至少传 2 个文献 id：compare <id1> <id2> ...")
        return 1
    try:
        md = compare(args.ids)
    except RuntimeError as e:
        if args.json:
            print(json.dumps({"ok": False, "error": str(e)}, ensure_ascii=False))
        else:
            print(f"✗ {e}")
        return 2 if "AI 未配置" in str(e) else 1
    if args.json:
        print(json.dumps({"ok": True, "markdown": md}, ensure_ascii=False))
        return 0
    print(md)
    if args.out:
        Path(args.out).write_text(md, encoding="utf-8")
        print(f"\n（已写入 {args.out}）")
    return 0


def cmd_review(args):
    if not args.ids:
        if args.json:
            print(json.dumps({"ok": False, "error": "请至少传 1 个文献 id"}, ensure_ascii=False))
        else:
            print("✗ 请至少传 1 个文献 id：review <id...>")
        return 1
    try:
        r = review(args.ids, topic=args.topic, out=args.out)
    except RuntimeError as e:
        if args.json:
            print(json.dumps({"ok": False, "error": str(e)}, ensure_ascii=False))
        else:
            print(f"✗ {e}")
        return 2 if "AI 未配置" in str(e) else 1
    if args.json:
        print(json.dumps({"ok": True, **r}, ensure_ascii=False))
        return 0
    print(r["markdown"])
    if r.get("file"):
        print(f"\n（已写入 {r['file']}）")
    return 0


def cmd_rank(args):
    res = rank(args.query, n=args.n)
    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=1))
        return 0
    if not res:
        print("（无匹配文献）")
        return 0
    print(f"「{args.query}」推荐阅读顺序：\n")
    for i, r in enumerate(res, 1):
        why = "、".join(r["reasons"]) or "—"
        print(f"{i}. ★{r['score']:.1f}  {r['title']}")
        print(f"   {r['year']} | {r['journal']} | {r['id']} | 理由: {why}")
    return 0


def cmd_note(args):
    items = _load_library()
    it = _find_item(items, args.id)
    if not it:
        print(f"✗ 未找到文献: {args.id}")
        return 1
    if args.text is not None:
        it["note"] = args.text
        _save_library(items)
        print(f"✔ 笔记已保存：{it['id']}")
    else:
        print(it.get("note") or "（无笔记）")
    return 0


def cmd_status(args):
    items = _load_library()
    if args.id:
        it = _find_item(items, args.id)
        if not it:
            print(f"✗ 未找到文献: {args.id}")
            return 1
        print(_p(it))
        if it.get("tags"):
            print("  标签: " + ", ".join(it["tags"]))
        if it.get("note"):
            print("  笔记: " + it["note"])
        print(f"  路径: {it.get('local_path') or '（无本地文件）'}")
        print(f"  全文: {'有 (' + str(it.get('pages')) + ' 页)' if it.get('has_fulltext') else '无'}")
        return 0
    total = len(items)
    ft = sum(1 for i in items if i.get("has_fulltext"))
    pages = sum(i.get("pages", 0) for i in items)
    from collections import Counter
    st = Counter(i.get("status", "unread") for i in items)
    print(f"文献库统计: 共 {total} 篇 | 全文 {ft} 篇 | 累计 {pages} 页")
    print("状态分布: " + ", ".join(f"{k} {v}" for k, v in st.items()) or "无")
    return 0


def cmd_remove(args):
    items = _load_library()
    it = _find_item(items, args.id)
    if not it:
        print(f"✗ 未找到文献: {args.id}")
        return 1
    items = [i for i in items if i["id"] != it["id"]]
    _save_library(items)
    con = _db()
    con.execute("DELETE FROM fts_doc WHERE id=?", (it["id"],))
    con.execute("DELETE FROM fts_para WHERE doc_id=?", (it["id"],))
    con.commit()
    con.close()
    for f in (PDF_DIR / f"{it['id']}.pdf", TXT_DIR / f"{it['id']}.txt"):
        if f.exists():
            f.unlink()
    print(f"✔ 已移除: {it.get('title', it['id'])}")
    return 0


def cmd_export(args):
    items = _load_library()
    if not items:
        print("（文献库为空，无导出内容）")
        return 1
    bib = export_bibtex(items)
    if args.bib_only:
        if args.out:
            Path(args.out).write_text(bib, encoding="utf-8")
            print(f"✔ 已写入 {args.out}（{len(items)} 条）")
        else:
            print(bib)
        return 0
    md = "# 文献库导出（litkb）\n\n```bibtex\n" + bib + "\n```\n"
    if args.out:
        Path(args.out).write_text(md, encoding="utf-8")
        print(f"✔ 已写入 {args.out}（{len(items)} 条，含 BibTeX 块）")
    else:
        print(md)
    return 0


def main():
    init_db()
    ap = argparse.ArgumentParser(prog="litkb", description="文献学习知识库")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("add", help="添加文献（PDF/DOI/arXiv）")
    p.add_argument("src", help="本地PDF路径 / doi:10.xxx / arxiv:2401.12345")
    p.add_argument("--tag", default="", help="逗号分隔标签")
    p.set_defaults(fn=cmd_add)

    p = sub.add_parser("list", help="列出文献")
    p.add_argument("--status", default=None)
    p.add_argument("--tag", default=None)
    p.add_argument("--json", action="store_true")
    p.set_defaults(fn=cmd_list)

    p = sub.add_parser("search", help="全文检索")
    p.add_argument("query")
    p.add_argument("--n", type=int, default=10)
    p.add_argument("--json", action="store_true")
    p.set_defaults(fn=cmd_search)

    p = sub.add_parser("ask", help="全文 AI 问答")
    p.add_argument("question")
    p.add_argument("--ids", nargs="*", default=None)
    p.add_argument("--n-docs", type=int, default=3)
    p.add_argument("--json", action="store_true")
    p.set_defaults(fn=cmd_ask)

    p = sub.add_parser("compare", help="多篇对比")
    p.add_argument("ids", nargs="*")
    p.add_argument("--out", default=None)
    p.add_argument("--json", action="store_true")
    p.set_defaults(fn=cmd_compare)

    p = sub.add_parser("review", help="综述草稿")
    p.add_argument("ids", nargs="*")
    p.add_argument("--topic", default="")
    p.add_argument("--out", default=None)
    p.add_argument("--json", action="store_true")
    p.set_defaults(fn=cmd_review)

    p = sub.add_parser("rank", help="推荐排序")
    p.add_argument("query")
    p.add_argument("--n", type=int, default=10)
    p.add_argument("--json", action="store_true")
    p.set_defaults(fn=cmd_rank)

    p = sub.add_parser("note", help="文献笔记")
    p.add_argument("id")
    p.add_argument("--text", default=None)
    p.set_defaults(fn=cmd_note)

    p = sub.add_parser("status", help="库状态/文献详情")
    p.add_argument("id", nargs="?", default=None)
    p.set_defaults(fn=cmd_status)

    p = sub.add_parser("remove", help="移除文献")
    p.add_argument("id")
    p.set_defaults(fn=cmd_remove)

    p = sub.add_parser("export", help="导出参考文献")
    p.add_argument("--out", default=None)
    p.add_argument("--bib-only", action="store_true")
    p.set_defaults(fn=cmd_export)

    args = ap.parse_args()
    sys.exit(args.fn(args))


if __name__ == "__main__":
    main()
