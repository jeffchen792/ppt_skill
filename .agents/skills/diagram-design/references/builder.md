# Python 向量框圖引擎

在專案根目錄執行。需要 Python 3.10 以上。生成 SVG 和 Draw.io 只用標準庫。

```bash
python3 .agents/skills/diagram-design/scripts/diagram_builder.py --out-dir /tmp/diagram-review
```

`--demo pipeline` 只產生分艙管線；`--demo architecture` 只產生局部放大圖。未指定輸出目錄時，重建 Skill 內的 `examples/`。搬出專案使用時，以 `--themes /path/to/config/themes.json` 指定專案的配色設定。API 可用 `themes_path=Path(...)`。

## 重用 API

把引擎所在的 `scripts/` 加入 Python 匯入路徑，或讓你的圖稿腳本和引擎位於同一資料夾。以下是可直接執行的最小圖稿。

```python
from pathlib import Path
from diagram_builder import DiagramCanvas

diagram = DiagramCanvas(640, 240)
diagram.title_banner(32, 31, "Reference data and model fit")
diagram.phase_box(32, 62, 576, 145, "Step 1 · Model calibration")
diagram.node(56, 92, 206, 60, "參考資料", "Energy and force labels")
diagram.node(378, 92, 206, 60, "模型擬合", role="hero_tunable")
diagram.ortho_arrow([(262, 122), (378, 122)], label="Training set")
svg_path, drawio_path = diagram.save(Path("output/calibration"), "Calibration")
```

| 方法 | 用途與注意事項 |
| --- | --- |
| `phase_box(x, y, w, h, step_title)` | 外框與底部階段條。依 `bar_h` 留出階段條高度。 |
| `dashed_container(x, y, w, h, style, label, label_pos)` | 可用 `outer_cool` 或 `zoom_warm`。標籤可設 `top_left`、`bottom_center`、`left_vertical` 或 `right_vertical`。同一層的框請先畫外框再畫內框。 |
| `node(...)`、`trapezoid(...)`、`op_circle(...)` | 方框、梯形與運算符。節點可指定副標、狀態徽章與色彩角色。用 `\n` 手動換行。 |
| `ortho_arrow(points, ...)` | 逐點指定水平或垂直路徑。折線可加箭頭、虛線與標籤。 |
| `block_arrow(...)`、`zoom_callout(...)` | 跨艙粗箭頭、雙虛線放大引線。放大線沒有箭頭。 |
| `legend_box(...)` | 接收 `[("role", "backbone", "固定主幹"), ("op", "Σ", "加總")]` 等條目。 |

座標單位是 px，左上為原點。建立物件時，會檢查邊界、色彩角色、主連線方向及節點和標題的文字對比。`save()` 會檢查節點、梯形與運算圓的外接框是否重疊，並攔截穿過矩形節點內部的正交線。允許線端碰到框邊，也允許容器包住內容。若直接呼叫 `render_svg()` 或 `render_drawio()` 取得字串，可先呼叫 `validate_geometry()`。

完成渲染後，檢查文字長度、實際字型、節點留白、箭頭交叉及曲線或梯形附近的連線。若要插入真實顯微圖或結構圖，可在 Draw.io 加入並存下編輯版。

Draw.io 以獨立圖元保存文字、邊與形狀。移動節點後，手動更新固定座標的連線端點與獨立標籤；要讓端點跟著節點移動，可在編輯器把線重新接到節點。SVG 與 Draw.io 由同一份 Python 圖稿生成。若只在編輯器改其中一份，交付前同步修改圖稿或從編輯檔再匯出一次。可參考 [Draw.io 匯出說明](https://www.drawio.com/docs/manual/export/export-diagram/)。

## 兩款示範

| 圖款 | SVG | Draw.io |
| --- | --- | --- |
| 四階段材料研究管線 | [預覽](../examples/demo_pipeline_4step.svg) | [可編輯檔](../examples/demo_pipeline_4step.drawio) |
| 混合模擬架構與局部放大 | [預覽](../examples/demo_zoomin_architecture.svg) | [可編輯檔](../examples/demo_zoomin_architecture.drawio) |
