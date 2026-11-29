"""统一感知输出格式（与具体 OCR 库解耦）|  解耦”在这里的意思是：OCR 库返回的原始数据长什么样，只有 ocr.py 需要关心；ocr.py 把它转成这张表以后，后面的代码就不用管当初用的是哪个 OCR 库了。"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class BBox:
    """轴对齐包围框，像素坐标，左上为原点。"""

    x1: int
    y1: int
    x2: int
    y2: int

    def as_list(self) -> list[int]:
        return [self.x1, self.y1, self.x2, self.y2]

    @property
    def center(self) -> tuple[int, int]:
        return ((self.x1 + self.x2) // 2, (self.y1 + self.y2) // 2)


@dataclass
class OCRItem:
    text: str
    bbox: BBox
    confidence: float

    def to_dict(self) -> dict[str, Any]:
        return {
            "text": self.text,
            "bbox": self.bbox.as_list(),
            "center": list(self.bbox.center),
            "confidence": round(float(self.confidence), 4),
        }


@dataclass
class PerceptionResult:
    """感知模块统一输出。"""

    image_path: str
    width: int
    height: int
    engine: str
    items: list[OCRItem] = field(default_factory=list)
    screenshot_ms: float = 0.0
    ocr_ms: float = 0.0
    total_ms: float = 0.0

    def to_dict(self) -> dict[str, Any]:
        return {
            "image_path": self.image_path,
            "width": self.width,
            "height": self.height,
            "engine": self.engine,
            "timing_ms": {
                "screenshot": round(self.screenshot_ms, 2),
                "ocr": round(self.ocr_ms, 2),
                "total": round(self.total_ms, 2),
            },
            "count": len(self.items),
            "items": [item.to_dict() for item in self.items],
        }

    def to_jsonable(self) -> dict[str, Any]:
        return self.to_dict()
