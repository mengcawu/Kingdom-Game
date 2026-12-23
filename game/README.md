# 《灰鷹傭兵團》Godot 專案

Godot 4.4.1（Compatibility 渲染器）。基準解析度 512×288，地圖格 40×40。目前可玩：**第一章（公會序章 → 山道戰鬥 → 營火結尾）**。

| 檔案 | 內容 |
|---|---|
| `scripts/game.gd` | autoload `G`：輸入、字型、音效、畫框、存檔 |
| `scripts/db.gd` | 角色數值、地形、傷害／命中／經驗公式。**調平衡改這裡** |
| `scripts/ch1.gd` | 第一章的對白、配置、事件。新章節照這個格式另開 `ch2.gd` |
| `scripts/stage.gd` | 地圖、鏡頭、尋路、我方操作、電腦行動、攻擊結算 |
| `scripts/battle.gd` | 戰鬥畫面，讀 `assets/battle/battle.json`（近戰、突刺、弓箭；法術光柱尚未移植） |
| `scripts/hud.gd` `dialog.gd` `title.gd` `main.gd` `unit.gd` | 介面、對話、標題、流程、單位 |

操作：左鍵／觸控點選，拖曳看地圖，右鍵或 Esc 取消，方向鍵＋Enter，手把 A／B；按住確定鍵快轉。每回合開頭自動存檔。

## 指令
- 執行：`godot --path game`
- 單元測試：`godot --headless --path game -s tests/run_tests.gd`
- 操作流程（選取框、Esc、狀態、射程）：`godot --headless --path game -s tests/control.gd`
- 完整流程（含動畫，電腦代打）：`godot --headless --path game -s tests/playthrough.gd`
- 平衡：`godot --headless --path game -s tests/balance.gd -- 40`（電腦代打 40 場的勝率）
- 截圖：`xvfb-run -a godot --path game --rendering-driver opengl3 -s tests/shots.gd -- 輸出資料夾 title|map|battle|bow|camp`
- 匯出：`godot --headless --path game --export-release Web 輸出/index.html`，再把 `index.wasm` 壓成 `index.wasm.gz`（`web/shell.html` 讀壓縮檔）；`--export-release Windows 檔名.exe`
- 介面素材重做：`tools/stage_assets.py`
