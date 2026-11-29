"""感知流水线：截图 → OCR → 统一 JSON → 可选画框。"""

from __future__ import annotations

import json
import time
from pathlib import Path

from PIL import Image

from perception.ocr import DEFAULT_MAX_LONG_SIDE, run_ocr
from perception.schema import PerceptionResult
from perception.screenshot import capture_screen
from perception.visualize import draw_ocr_boxes


def perceive_image(
    image_path: str | Path,
    *,
    engine: str = "easyocr",
    min_confidence: float = 0.0,
    draw_path: str | Path | None = None,
    screenshot_ms: float = 0.0,
    max_long_side: int | None = DEFAULT_MAX_LONG_SIDE,
) -> PerceptionResult:
    """对已有图片做 OCR，返回统一结果；可选输出画框图。"""
    if engine != "easyocr":
        raise ValueError(f"当前仅支持 easyocr，收到: {engine}")

    path = Path(image_path)
    with Image.open(path) as im:
        width, height = im.size

    items, ocr_ms = run_ocr(
        path, min_confidence=min_confidence, max_long_side=max_long_side
    )
    total_ms = screenshot_ms + ocr_ms

    result = PerceptionResult(
        image_path=str(path.resolve()),
        width=width,
        height=height,
        engine=engine,
        items=items,
        screenshot_ms=screenshot_ms,
        ocr_ms=ocr_ms,
        total_ms=total_ms,
    )

    if draw_path is not None:
        draw_ocr_boxes(path, items, draw_path)

    return result


def perceive_screen(
    output_dir: str | Path = "outputs",
    *,
    stem: str | None = None,
    min_confidence: float = 0.0,
    draw: bool = True,
    max_long_side: int | None = DEFAULT_MAX_LONG_SIDE,
) -> PerceptionResult:
    """截屏并 OCR，写入 JSON（与可选画框图）。默认截主显示器。"""
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    stamp = stem or time.strftime("%Y%m%d_%H%M%S")
    shot_path = out_dir / f"{stamp}_screen.png"

    path, shot_ms = capture_screen(shot_path)
    draw_path = out_dir / f"{stamp}_ocr.png" if draw else None
    result = perceive_image(
        path,
        min_confidence=min_confidence,
        draw_path=draw_path,
        screenshot_ms=shot_ms,
        max_long_side=max_long_side,
    )

    json_path = out_dir / f"{stamp}_ocr.json"
    json_path.write_text(
        json.dumps(result.to_dict(), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return result
