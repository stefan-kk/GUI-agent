"""OCR 画框可视化。"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from perception.schema import OCRItem


def _font(size: int = 16) -> ImageFont.ImageFont:
    for path in (
        r"C:\Windows\Fonts\msyh.ttc",
        r"C:\Windows\Fonts\simhei.ttf",
        r"C:\Windows\Fonts\arial.ttf",
    ):
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default()


def draw_ocr_boxes(
    image_path: str | Path,
    items: list[OCRItem],
    output_path: str | Path,
    *,
    show_text: bool = True,
) -> Path:
    """在原图上画 bbox，可选标注文字，保存 PNG。"""
    src = Path(image_path)
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    img = Image.open(src).convert("RGB")
    draw = ImageDraw.Draw(img)
    font = _font(16)

    for item in items:
        x1, y1, x2, y2 = item.bbox.as_list()
        draw.rectangle([x1, y1, x2, y2], outline="#E53935", width=2)
        if show_text:
            label = f"{item.text[:24]} ({item.confidence:.2f})"
            ty = max(0, y1 - 18)
            draw.text((x1, ty), label, fill="#E53935", font=font)

    img.save(out)
    return out
