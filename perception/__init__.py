"""感知模块：截图 + OCR + 统一 JSON + 画框。"""

from perception.pipeline import perceive_image, perceive_screen
from perception.schema import BBox, OCRItem, PerceptionResult

__all__ = [
    "BBox",
    "OCRItem",
    "PerceptionResult",
    "perceive_image",
    "perceive_screen",
]
