# Kingdom SRPG — Godot 原型

Godot 4.4.1（Compatibility 渲染器）。基準解析度 640×360，整數放大到 1920×1080；地圖格 40×40。

## 目前內容
- 20×11 佔位格子地圖：草地、道路、森林（移動耗 2）、水與岩石（不可通過）。
- 14 名角色 40×40 四方向走路圖（每方向 4 格、每格 180ms）。
- 左鍵點單位 → 藍色顯示移動範圍 → 點目標格沿最短路徑逐格走過去；右鍵取消。

## 指令
- 執行：`godot --path game`
- 測試：`godot --headless --path game -s tests/run_tests.gd`（失敗時結束碼為 1）
- 截圖：`xvfb-run -a godot --path game --rendering-driver opengl3 -s tests/screenshot.gd -- out.png`

## 新增角色
把 `<id>_walk_{front,side,back,right}_{0-3}.png` 放進 `assets/units/<id>/`，在 `scenes/main.tscn` 的 Units 底下加一個掛 `scripts/unit.gd` 的節點並設定 `unit_id`。
