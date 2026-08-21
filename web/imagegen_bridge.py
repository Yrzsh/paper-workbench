#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""科研绘图桥接模块 — 通过 OpenAI 兼容的图片生成 API 生成科研插图。

配置(app_config.json 的 "image" 段):
  {
    "image": {
      "base_url": "https://api.openai.com/v1",   # 或可灵/通义/本地SD等兼容端点
      "api_key": "sk-xxx",
      "model": "gpt-image-1",                     # gpt-image-1 / dall-e-3 / 其他兼容
      "size": "1024x1024",                        # 1024x1024 / 1024x1792 / 1792x1024 ...
      "quality": "high",                          # standard / high (部分模型支持)
      "timeout": 120
    }
  }

支持两种返回: data[].b64_json(直接给图) 与 data[].url(需下载)。
环境变量 PAPER_WORKBENCH_IMAGE_KEY 可作 api_key 兜底。
"""
import base64
import hashlib
import json
import os
import time
import urllib.request
import urllib.error
from pathlib import Path

CONFIG_PATH = Path(__file__).resolve().parent.parent / "app_config.json"
ENV_IMAGE_KEY = "PAPER_WORKBENCH_IMAGE_KEY"

DEFAULT_IMAGE = {
    "enabled": True,
    "base_url": "",
    "api_key": "",
    "model": "",
    "size": "1024x1024",
    "quality": "high",
    "timeout": 120,
}

# 生图 API 重试上限（网络异常/5xx 才重试；4xx 配置类错误不重试）
MAX_RETRIES = 2

# AI 生图披露声明（回填图注时附在引用后，供 charts 混合路由使用）
DISCLOSURE = "Illustration generated with an AI image model."


class ImageGenUnavailable(Exception):
    """生图能力不可用：开关关闭或 API 未配置（调用方应走降级链）。"""


class ImageGenError(Exception):
    """生图调用失败：API 报错/响应无法解析/落盘失败等。"""


def build_image_prompt(key_visual):
    """关键视觉描述 + 学术插图风格约束，构造生图提示词。"""
    kv = (key_visual or "").strip().rstrip(".。")
    if not kv:
        raise ImageGenError("关键视觉为空，无法构造生图提示词")
    return (
        f"{kv}. "
        "White background, clean vector-style scientific illustration, "
        "no text/watermark, colorblind-safe palette."
    )


def load_config():
    if CONFIG_PATH.exists():
        try:
            cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
            img = dict(DEFAULT_IMAGE)
            img.update(cfg.get("image", {}) or {})
            return cfg, img
        except Exception:
            pass
    return {}, dict(DEFAULT_IMAGE)


def save_image_settings(base_url=None, api_key=None, model=None, size=None, quality=None):
    cfg, img = load_config()
    if base_url is not None:
        img["base_url"] = str(base_url).strip().rstrip("/")
    if api_key:  # 留空表示不修改
        img["api_key"] = str(api_key).strip()
    if model is not None:
        img["model"] = str(model).strip()
    if size is not None:
        img["size"] = str(size).strip()
    if quality is not None:
        img["quality"] = str(quality).strip()
    cfg["image"] = img
    CONFIG_PATH.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")
    return img


def get_image_settings():
    _, img = load_config()
    api_key_set = bool(img.get("api_key")) or bool(os.environ.get(ENV_IMAGE_KEY, "").strip())
    return {
        "base_url": img.get("base_url", ""),
        "model": img.get("model", ""),
        "size": img.get("size", "1024x1024"),
        "quality": img.get("quality", "high"),
        "api_key_set": api_key_set,
    }


def generate_image(prompt, size=None, quality=None, reference_path=None, timeout=None):
    """文生图(或带参考图的图生图)。reference_path 为本地图片路径时走多模态生图(部分端点支持)。

    返回 {"ok": True, "image_b64": "...", "format": "png", "model": "...", "time": ...}
    或 {"ok": False, "error": "..."}
    """
    _, img = load_config()
    base_url = (img.get("base_url") or "").strip().rstrip("/")
    api_key = (img.get("api_key") or "").strip()
    if not api_key:
        api_key = os.environ.get(ENV_IMAGE_KEY, "").strip()
    model = (img.get("model") or "").strip()
    if not base_url or not api_key or not model:
        return {"ok": False, "error": "未配置图片生成 API(base_url/api_key/model)，请在「科研绘图」设置中填写"}
    if not prompt or not prompt.strip():
        return {"ok": False, "error": "提示词不能为空"}
    timeout = timeout or int(img.get("timeout", 120))
    size = size or img.get("size", "1024x1024")
    quality = quality or img.get("quality", "high")

    # 构造请求体: 兼容 OpenAI /images/generations 格式
    payload = {
        "model": model,
        "prompt": prompt.strip(),
        "size": size,
        "n": 1,
        "response_format": "b64_json",
    }
    if quality:
        payload["quality"] = quality

    url = base_url + "/images/generations"
    result = None
    for attempt in range(MAX_RETRIES + 1):
        result = _request_image_once(url, api_key, payload, timeout)
        if result.get("ok"):
            return result
        code = result.get("http_code")
        transient = bool(result.get("transient")) or (code is not None and code >= 500)
        if not transient or attempt >= MAX_RETRIES:
            break
        time.sleep(1.0 * (attempt + 1))  # 递增退避后重试
    return result


def _request_image_once(url, api_key, payload, timeout):
    """单次请求 /images/generations 并解析 b64_json/url，返回与 generate_image 同构 dict。"""
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "Authorization": "Bearer " + api_key},
        method="POST",
    )
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            data = json.loads(r.read().decode("utf-8", errors="replace"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")[:300]
        return {"ok": False, "error": f"图片 API HTTP {e.code}: {body}", "http_code": e.code}
    except Exception as e:
        return {"ok": False, "error": f"图片 API 调用失败: {e}", "transient": True}

    # 解析返回: data[].b64_json 或 data[].url
    items = data.get("data") or []
    if not items:
        err = data.get("error") or data.get("message") or "空响应"
        return {"ok": False, "error": f"图片 API 返回异常: {err}"}
    item = items[0]
    b64 = item.get("b64_json")
    if b64:
        return {"ok": True, "image_b64": b64, "format": "png", "model": payload.get("model", ""), "time": round(time.time() - t0, 1)}
    img_url = item.get("url")
    if img_url:
        try:
            with urllib.request.urlopen(img_url, timeout=timeout) as r:
                raw = r.read()
            ext = "png" if "png" in (r.headers.get("Content-Type") or "") else "jpg"
            return {"ok": True, "image_b64": base64.b64encode(raw).decode("ascii"),
                    "format": ext, "model": payload.get("model", ""), "time": round(time.time() - t0, 1)}
        except Exception as e:
            return {"ok": False, "error": f"下载生成图片失败: {e}", "transient": True}
    return {"ok": False, "error": "图片 API 返回中没有 b64_json 或 url 字段"}


def save_figure(project_dir, image_b64, fmt, name=None):
    """把生成图保存到项目 data/figures/, 返回相对路径。"""
    out_dir = Path(project_dir) / "data" / "figures"
    out_dir.mkdir(parents=True, exist_ok=True)
    ext = "png" if fmt == "png" else "jpg"
    fname = name or f"ai_figure_{int(time.time())}.{ext}"
    if not fname.endswith("." + ext):
        fname += "." + ext
    target = out_dir / fname
    target.write_bytes(base64.b64decode(image_b64))
    return str(target.relative_to(Path(project_dir))) if target.is_relative_to(Path(project_dir)) else str(target)


def is_image_gen_configured():
    """判断生图是否可用：开关开启且 base_url/api_key/model 齐备（key 可用环境变量兜底）。"""
    _, img = load_config()
    if not img.get("enabled", True):
        return False
    api_key = (img.get("api_key") or "").strip() or os.environ.get(ENV_IMAGE_KEY, "").strip()
    return bool((img.get("base_url") or "").strip()) and bool(api_key) and bool((img.get("model") or "").strip())


def cache_key_for(key_visual):
    """关键视觉内容哈希（sha1 前 8 位），作为生图产物文件名去重键。"""
    return hashlib.sha1((key_visual or "").strip().encode("utf-8")).hexdigest()[:8]


# 生图产物支持格式（扩展名 → 魔数校验：头字节 + 最小完整长度）
SUPPORTED_IMAGE_FORMATS = ("png", "jpg", "webp")
_IMAGE_MAGIC = {
    "png": (b"\x89PNG\r\n\x1a\n", 8),
    "jpg": (b"\xff\xd8\xff", 4),
    "webp": (b"RIFF", 12),  # RIFF????WEBP，头 12 字节
}


def _image_file_intact(path):
    """按扩展名校验图片文件完整性：魔数齐备且长度达标；残缺文件删除返回 False。"""
    path = Path(path)
    try:
        if not path.exists():
            return False
        if path.stat().st_size <= 0:
            raise ValueError("空文件")
        magic, need = _IMAGE_MAGIC.get(path.suffix.lstrip(".").lower(), (None, 0))
        if magic is None:
            return False
        head = path.read_bytes()[:max(need, 12)]
        if len(head) < need or not head.startswith(magic):
            raise ValueError("魔数不符")
        if path.suffix.lower() == ".webp" and head[8:12] != b"WEBP":
            raise ValueError("非 WEBP 容器")
        return True
    except Exception:
        try:
            path.unlink()  # 残缺/损坏缓存：删除以便重取
        except OSError:
            pass
        return False


def find_cached_figure_image(figures_dir, cache_key):
    """按 cache_key 在 figures_dir 查找完整缓存产物（任一支持扩展名），返回 Path 或 None。"""
    d = Path(figures_dir)
    if not d.exists():
        return None
    for ext in SUPPORTED_IMAGE_FORMATS:
        p = d / ("fig_imagegen_%s.%s" % (cache_key, ext))
        if p.exists() and _image_file_intact(p):
            return p
    return None


def clear_cached_figure_image(figures_dir, cache_key):
    """删除该 cache_key 的全部缓存产物（所有支持扩展名）。"""
    d = Path(figures_dir)
    if not d.exists():
        return
    for ext in SUPPORTED_IMAGE_FORMATS:
        p = d / ("fig_imagegen_%s.%s" % (cache_key, ext))
        if p.exists():
            try:
                p.unlink()
            except OSError:
                pass


def generate_figure_image(prompt, out_dir, cache_key):
    """图表混合路由生图入口：sha1 内容哈希缓存去重 + 落盘 fig_imagegen_<cache_key>.<ext>。

    - 完整缓存（png/jpg/webp 任一，魔数校验通过）存在时直接复用（不调 API）；
      残缺/损坏缓存自动删除并重取；
    - 扩展名按 API 返回 format 决定（png/jpg，其余归 jpg；webp 仅兼容复用旧产物）；
    - 落盘原子化：临时文件 + os.replace；
    - 开关关闭或 API 未配置 → 抛 ImageGenUnavailable；其余失败 → 抛 ImageGenError。

    返回 {"file": 绝对路径, "cached": bool, "model": ...}。
    """
    _, img = load_config()
    if not img.get("enabled", True):
        raise ImageGenUnavailable("生图开关已关闭（image.enabled=false）")
    base_url = (img.get("base_url") or "").strip().rstrip("/")
    api_key = (img.get("api_key") or "").strip() or os.environ.get(ENV_IMAGE_KEY, "").strip()
    model = (img.get("model") or "").strip()
    if not base_url or not api_key or not model:
        raise ImageGenUnavailable("生图 API 未配置（base_url/api_key/model 缺失）")
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    cached = find_cached_figure_image(out_dir, cache_key)  # 完整性校验内置，残缺自动清理
    if cached is not None:
        return {"file": str(cached), "cached": True, "model": model}
    result = generate_image(build_image_prompt(prompt))  # generate_image 内部含重试上限
    if not result.get("ok"):
        raise ImageGenError(result.get("error", "生图失败"))
    fmt = str(result.get("format") or "png").lower()
    ext = fmt if fmt in ("png", "jpg", "webp") else "jpg"
    target = out_dir / f"fig_imagegen_{cache_key}.{ext}"
    tmp = out_dir / (target.name + ".tmp")
    try:
        tmp.write_bytes(base64.b64decode(result["image_b64"]))
        os.replace(tmp, target)  # 原子替换，避免半写状态被当缓存复用
    except Exception as e:
        try:
            tmp.unlink()
        except OSError:
            pass
        raise ImageGenError(f"生图落盘失败: {e}") from e
    return {"file": str(target), "cached": False, "model": result.get("model", "")}
