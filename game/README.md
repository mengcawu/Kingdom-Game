# 《灰鷹騎士團》Godot 專案

Godot 4.4.1（Compatibility 渲染器）。基準解析度 512×288，地圖格 40×40。目前可玩：**第一章（公會序章 → 山道戰鬥 → 營火結尾）**、**第二章（王都慶典 → 深夜被栽贓 → 夜間巷戰逃出西城門 → 城外）**、**第三章（森林裡的羊皮紙 → 撐過 8 回合或擊退薇拉 → 霧中）**、**第四章（守住要塞大門）**、**第五章（呼嘯高原：趕去石環救菲歐）**，連著玩，隊伍等級與道具會帶過去。

| 檔案 | 內容 |
|---|---|
| `scripts/game.gd` | autoload `G`：輸入、字型、音效、畫框、存檔 |
| `scripts/db.gd` | 角色數值、地形、傷害／命中／經驗公式。**調平衡改這裡** |
| `scripts/chapter.gd` | 章節共用：戰棋會呼叫的事件、對白、走位、燈光 |
| `scripts/ch1.gd` `ch2.gd` `ch3.gd` `ch4.gd` `ch5.gd` | 各章的對白、配置、事件。新章節照這個格式另開，並登記到 `main.gd` 的 `CH` |
| `scripts/stage.gd` | 地圖、鏡頭、尋路、我方操作、電腦行動、攻擊結算 |
| `scripts/battle.gd` | 戰鬥畫面，讀 `assets/battle/battle.json`（近戰、突刺、弓箭、法術光柱） |
| `scripts/mapfx.gd` | 直接演在地圖上的攻擊與治療，給還沒有戰鬥圖的人用 |
| `scripts/hud.gd` `dialog.gd` `title.gd` `main.gd` `unit.gd` | 介面、對話、標題、流程、單位 |

操作：左鍵／觸控點選，拖曳看地圖，右鍵或 Esc 取消，方向鍵＋Enter，手把 A／B；按住確定鍵快轉。每回合開頭自動存檔。

## 指令
- 執行：`godot --path game`
- 單元測試：`godot --headless --path game -s tests/run_tests.gd`
- 操作流程（選取框、Esc、狀態、射程）：`godot --headless --path game -s tests/control.gd`
- 完整流程（含動畫，電腦代打）：`godot --headless --path game -s tests/playthrough.gd -- ch1`（ch1 會接著玩到最後一章；ch3 只玩第三章）
- 平衡：`godot --headless --path game -s tests/balance.gd -- 20 ch2`（電腦代打 20 場的勝率；第二、三章先代打前面的章節取得隊伍）
- 城鎮操作：`godot --headless --path game -s tests/town_shots.gd -- 輸出資料夾 street|inn|weapon|item|church`（用 xvfb 跑會另存截圖）
- 截圖：`xvfb-run -a godot --path game --rendering-driver opengl3 -s tests/shots.gd -- 輸出資料夾 title|map|battle|bow|camp|cliff|day|night|fight2|out2|ttl|dawn|wood|steal|holy|wave|out3|sub|knife`
- 匯出：`godot --headless --path game --export-release Web 輸出/index.html`，再把 `index.wasm` 壓成 `index.wasm.gz`（`web/shell.html` 讀壓縮檔）；`--export-release Windows 檔名.exe`
- 介面素材重做：`tools/stage_assets.py`

## 存檔
手動記錄在 `user://slot1.json`～`slot4.json`，只能在城鎮的旅店存；`town: true` 代表人在城鎮，另有 `gold`。
`user://save.json` 是自動記錄，兩種內容：章節開頭（`start: true`，含 `party` 隊伍與 `story` 劇情旗標）和戰鬥中（每回合開頭）。破關就寫入下一章的開頭；下一章還沒做的時候，標題的「繼續遊戲」不能選，檔案會留著，等該章登記進 `main.gd` 就能接著玩。
第二章的劇情旗標：`story.mask`（妮可撿到蒙面布，第四章對白會用到）。第三章：`story.vera_beaten`（擊退薇拉，而不是撐到起霧）。
