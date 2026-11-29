"""命令行入口：

  python -m perception --image data/ocr_sample_ui.png
  python -m perception --screen
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from perception.pipeline import perceive_image, perceive_screen


def main() -> None:
    parser = argparse.ArgumentParser(description="GUI Agent 感知模块（截图 + OCR）")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--image", type=str, help="对已有图片做 OCR")
    group.add_argument("--screen", action="store_true", help="先截屏再 OCR")
    parser.add_argument("--out", type=str, default="outputs", help="输出目录")
    parser.add_argument("--min-conf", type=float, default=0.0, help="最低置信度过滤")
    parser.add_argument("--no-draw", action="store_true", help="不输出画框图")
    args = parser.parse_args()

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    if args.screen:
        result = perceive_screen(
            out_dir,
            min_confidence=args.min_conf,
            draw=not args.no_draw,
        )
    else:
        stem = Path(args.image).stem
        draw_path = None if args.no_draw else out_dir / f"{stem}_ocr.png"
        result = perceive_image(
            args.image,
            min_confidence=args.min_conf,
            draw_path=draw_path,
        )
        json_path = out_dir / f"{stem}_ocr.json"
        json_path.write_text(
            json.dumps(result.to_dict(), ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    data = result.to_dict()
    print(json.dumps(data["timing_ms"], ensure_ascii=False))
    print(f"count={data['count']} engine={data['engine']}")
    for item in data["items"][:12]:
        print(f"  {item['text']!r} conf={item['confidence']} bbox={item['bbox']}")
    if data["count"] > 12:
        print(f"  ... 另有 {data['count'] - 12} 条")


if __name__ == "__main__":
    main()
