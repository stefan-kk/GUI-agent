# GUI Agent（桌面 GUI 智能体）

基于多模态大模型的本地桌面 GUI 智能体。私有化部署，截图不出内网。

## 环境

- Python **3.12** + `.venv`
- GPU：RTX 3070 Laptop 8GB，`torch 2.6.0+cu124`
- 详见 [`docs/环境配置文档.md`](docs/环境配置文档.md)

```powershell
cd "D:\GUI agent"
.\.venv\Scripts\Activate.ps1
```

## 感知模块（W1 周三）

职责：截图 → OCR（文字 + 坐标）→ 统一 JSON → 可选画框图。【FR-001~004】

| 项 | 说明 |
|---|---|
| OCR 引擎 | **EasyOCR**（选型见 [`docs/OCR选型记录.md`](docs/OCR选型记录.md)） |
| 截图 | `mss`，默认**主显示器** |
| 耗时 | 样例 / 1080p 级区域 ≤2s；4K 密集全屏约 5s（已记录，后续 ROI） |
| 输出目录 | `outputs/` |

### 命令

```powershell
# 对已有图片
python -m perception --image data/ocr_sample_ui.png --out outputs

# 截主屏并 OCR
python -m perception --screen --out outputs
```

产物示例：

- `*_screen.png` / 输入图
- `*_ocr.json`：统一格式
- `*_ocr.png`：画框图

JSON 字段要点：`items[].text`、`items[].bbox`、`items[].center`、`items[].confidence`、`timing_ms`。

### 代码结构

```
perception/
  screenshot.py   # 截屏
  ocr.py          # EasyOCR 封装
  schema.py       # 统一数据结构
  visualize.py    # 画框
  pipeline.py     # 流水线
  __main__.py     # CLI
```

## 其它模块

- `action/`：鼠标键盘（W1 周四）
- `agent/`：规划与闭环（W2）

## 文档

- [`竞品对比表.md`](竞品对比表.md)
- [`模型选型.md`](模型选型.md)
- [`docs/OCR选型记录.md`](docs/OCR选型记录.md)
- [`每日任务计划.md`](每日任务计划.md)
