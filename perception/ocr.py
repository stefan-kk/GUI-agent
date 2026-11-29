"""OCR 封装：当前引擎为 EasyOCR（本机选型结论）。"""

from __future__ import annotations

import time
from functools import lru_cache
from pathlib import Path

import easyocr
import numpy as np
from PIL import Image

from perception.schema import BBox, OCRItem

# 默认不强制缩放，优先保证坐标与文字质量。
# 4K 密集 IDE 全屏常 >2s；1080p 级区域 / 简洁界面可满足 NFR-102。需要加速时可传入 max_long_side。
DEFAULT_MAX_LONG_SIDE = None


@lru_cache(maxsize=1)
def get_reader(langs: tuple[str, ...] = ("ch_sim", "en"), gpu: bool = True) -> easyocr.Reader:
    """懒加载并缓存 Reader（首次会较慢，后续复用）。"""
    return easyocr.Reader(list(langs), gpu=gpu, verbose=False)


def _quad_to_bbox(quad, scale_x: float = 1.0, scale_y: float = 1.0) -> BBox:
    xs = [float(p[0]) * scale_x for p in quad]
    ys = [float(p[1]) * scale_y for p in quad]
    return BBox(int(min(xs)), int(min(ys)), int(max(xs)), int(max(ys)))


def _prepare_array(
    image: str | Path | Image.Image | np.ndarray,
    max_long_side: int | None,
) -> tuple[np.ndarray, float, float, tuple[int, int]]:
    """返回 (送入 OCR 的数组, scale_x, scale_y, 原图宽高)。scale 用于把框映射回原图像素。"""
    if isinstance(image, Image.Image):
        pil = image.convert("RGB")
    elif isinstance(image, (str, Path)):
        pil = Image.open(image).convert("RGB")
    else:
        pil = Image.fromarray(image).convert("RGB")

    orig_w, orig_h = pil.size
    if max_long_side is None or max(orig_w, orig_h) <= max_long_side:
        return np.array(pil), 1.0, 1.0, (orig_w, orig_h)

    scale = max_long_side / float(max(orig_w, orig_h))
    new_w = max(1, int(orig_w * scale))
    new_h = max(1, int(orig_h * scale))
    resized = pil.resize((new_w, new_h), Image.Resampling.BILINEAR)
    scale_x = orig_w / float(new_w)
    scale_y = orig_h / float(new_h)
    return np.array(resized), scale_x, scale_y, (orig_w, orig_h)


def run_ocr(
    image: str | Path | Image.Image | np.ndarray,
    *,
    min_confidence: float = 0.0,
    gpu: bool = True,
    max_long_side: int | None = DEFAULT_MAX_LONG_SIDE,
) -> tuple[list[OCRItem], float]:
    """对图片做 OCR，返回条目列表与耗时毫秒。

    坐标始终映射到**原图像素**。``max_long_side`` 控制送入模型前的最长边缩放。
    """
    reader = get_reader(gpu=gpu)
    arr, scale_x, scale_y, _ = _prepare_array(image, max_long_side)

    t0 = time.perf_counter()
    raw = reader.readtext(arr)
    elapsed_ms = (time.perf_counter() - t0) * 1000.0

    items: list[OCRItem] = []
    for quad, text, conf in raw:
        conf_f = float(conf)
        if conf_f < min_confidence:
            continue
        text_s = str(text).strip()
        if not text_s:
            continue
        items.append(
            OCRItem(
                text=text_s,
                bbox=_quad_to_bbox(quad, scale_x, scale_y),
                confidence=conf_f,
            )
        )
    return items, elapsed_ms
