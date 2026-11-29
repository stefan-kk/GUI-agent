# OCR 选型记录（W1 周三）

> 对应：选定 OCR 库【每日计划 W1 周三①】；截图+OCR ≤2s【NFR-102】。

## 候选与结论

| 候选 | 安装 | 本机推理 | 结论 |
|---|---|---|---|
| **EasyOCR 1.7.2** | 成功，复用现有 `torch 2.6.0+cu124` | 正常，可出文字+bbox+置信度 | **采用** |
| PaddleOCR 3.7.0 + paddlepaddle 3.3.1 | pip 安装成功 | **失败**：`NotImplementedError`（oneDNN `ConvertPirAttribute2RuntimeAttribute`，Windows） | 本机不可用，不采用 |

Paddle 侧已尝试设置 `FLAGS_use_mkldnn=0`，仍进入 oneDNN 路径并报错；为不阻塞周三交付，定 EasyOCR。

## 样例对比（`data/ocr_sample_ui.png`，微软雅黑）

EasyOCR warm ≈ **110–200 ms**，能识别「打开浏览器」「文件/编辑/查看」等；地址栏个别字符会糊（`example`→`lexample`），GUI 按钮类中文可用。

## 耗时与 NFR-102

本机双屏：副屏竖屏 2160×3840 + 主屏 3840×2160；`mss` 索引 0 为虚拟全桌面 6000×3840。截图默认**主显示器**。

| 场景 | 截图+OCR（约） | ≤2s？ |
|---|---|---|
| 合成样例 900×420 | OCR ≈ **0.12s** | 是 |
| 主屏中心裁切 1920×1080 | ≈ **0.49s** | 是 |
| 主屏 4K 密集 IDE 全图 | ≈ **5.2s** | **否** |

强行把 4K 缩得很小虽能压时间，但文字会糊成乱码，W1 **不做**。超标原因与后续改进写进说明：活动窗口 / ROI 截取（周四后可加）。原始数据：`outputs/ocr_compare.json`。

实现默认：不强制缩放（`DEFAULT_MAX_LONG_SIDE = None`），需要时可手动传入 `max_long_side`。

## 统一输出

见 `perception/schema.py`：`text` / `bbox[x1,y1,x2,y2]` / `center` / `confidence` / `timing_ms`。
