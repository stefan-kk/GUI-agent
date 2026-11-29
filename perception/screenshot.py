"""屏幕截图（本地，不出网）。"""

from __future__ import annotations

import time
from pathlib import Path

import mss
from PIL import Image


def list_monitors() -> list[dict]:
    """返回 mss 监视器列表：索引 0 为虚拟全桌面，1..N 为物理屏。"""
    with mss.MSS() as sct:
        return [dict(m) for m in sct.monitors]


def primary_monitor_index() -> int:
    """主显示器在 mss.monitors 中的索引（找不到则退回 1）。"""
    with mss.MSS() as sct:
        for i, mon in enumerate(sct.monitors):
            if i == 0:
                continue
            if mon.get("is_primary"):
                return i
        return 1 if len(sct.monitors) > 1 else 0


def capture_screen(
    output_path: str | Path,
    monitor: int | None = None,
) -> tuple[Path, float]:
    """截取屏幕并保存为 PNG。

    Args:
        output_path: 输出路径。
        monitor: mss 显示器索引；``None`` 表示主显示器；``0`` 为全部显示器合成。

    Returns:
        (保存路径, 截图耗时毫秒)
    """
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    mon_idx = primary_monitor_index() if monitor is None else monitor

    t0 = time.perf_counter()
    with mss.MSS() as sct:
        mon = sct.monitors[mon_idx]
        shot = sct.grab(mon)
        img = Image.frombytes("RGB", shot.size, shot.bgra, "raw", "BGRX")
        img.save(path)
    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    return path, elapsed_ms
