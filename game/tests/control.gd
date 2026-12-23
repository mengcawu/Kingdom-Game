extends SceneTree
## 真的走玩家操作流程（模擬按鍵）：劇情後選取框、自動換人、Esc 換人、葛雷選得到、狀態畫面、騎槍隔格攻擊、隊伍不重疊。
## godot --headless --path game -s tests/control.gd

var G
var st
var bad := 0


func check(ok: bool, s: String) -> void:
	print(("PASS  " if ok else "FAIL  ") + s)
	bad += int(not ok)


func _initialize() -> void:
	_run()


func sec(t: float) -> void:
	await create_timer(t).timeout


func key(k: String, d := Vector2i.ZERO) -> void:
	G.inp.emit({"k": k, "dir": d, "mouse": false})
	await sec(0.05)


func click(c: Vector2i) -> void:
	G.inp.emit({"k": "ok", "mouse": true, "pos": st.screen(c)})
	await sec(0.05)


func until(f: Callable, press := false) -> bool:  # press：順便按確定把對話按掉
	var t := Time.get_ticks_msec()
	while not f.call():
		if Time.get_ticks_msec() - t > 12000:
			return false
		if press and st.dlg.phase == 2:
			G.inp.emit({"k": "ok", "mouse": false})
		await process_frame
	return true


func overlap() -> bool:
	for i in st.units.size():
		for j in i:
			var a: Vector2 = st.units[i].position
			var b: Vector2 = st.units[j].position
			if absf(a.x - b.x) < 26 and absf(a.y - b.y) < 26:
				return true
	return false


func _run() -> void:
	await process_frame
	G = root.get_node("G")
	G.anim = false
	seed(1)
	st = load("res://scripts/stage.gd").new()
	root.add_child(st)
	var ch = load("res://scripts/ch1.gd").new()
	ch.st = st
	st.chapter = ch
	# 序章離開公會：全程不重疊
	var hit := [false]
	var fin := [false]
	var watch := func(): hit[0] = hit[0] or (st.map_id == "village" and st.units.size() == 3 and overlap())
	process_frame.connect(watch)
	var go := func():
		await ch.prologue()
		fin[0] = true
	go.call()
	check(await until(func(): return fin[0], true) or await until(func(): return fin[0], true) or await until(func(): return fin[0], true), "序章跑完")
	check(not hit[0], "離開公會時三個人沒有重疊")
	process_frame.disconnect(watch)
	st.dlg.black = 0.0
	ch.setup()
	var lorn = st.find("lorn")
	var neo = st.find("neo")
	var gray = st.find("gray")
	var ban = st.find("bandit")
	ban.place_at(Vector2i(6, 12))
	ban.hp = 1
	st.run()
	await until(func(): return st.free_cam)
	check(st.cursor == lorn.cell, "開場選取框在洛恩身上")
	await key("back")
	check(st.cursor == neo.cell, "Esc 跳到尼奧")
	await key("back")
	check(st.cursor == gray.cell, "Esc 跳到葛雷")
	await key("back")
	check(st.cursor == lorn.cell, "Esc 輪回洛恩")
	await key("ok")
	check(not st.range_cells.is_empty(), "選中洛恩，顯示移動範圍")
	await key("back")
	await sec(0.1)
	check(st.range_cells.is_empty() and st.cursor == neo.cell, "選中時按 Esc 直接換下一位")
	# 洛恩擊倒第一個敵人 → 插入對白 → 選取框要回來，並跳到下一位
	lorn.hit = 200
	await click(lorn.cell)
	await click(Vector2i(5, 12))
	await until(func(): return not st.hud.menu.is_empty())
	await key("ok")
	await key("ok")
	check(await until(func(): return lorn.acted and st.free_cam and st.dlg.phase == 0, true), "擊倒敵人並播完對白")
	await sec(0.6)
	check(st.flags.has("first") and st.show_cursor and st.cursor == neo.cell, "對白後選取框還在，並自動跳到尼奧")
	# 尼奧待機 → 自動跳到葛雷，只剩葛雷也選得到
	await key("ok")
	await key("ok")
	await until(func(): return not st.hud.menu.is_empty())
	check(st.hud.menu[1].s == "魔法", "站在原地有攻擊、魔法可選")
	await key("dir", Vector2i.UP)
	await key("dir", Vector2i.RIGHT)
	await key("ok")
	check(st.hud.stat == neo, "十字選單可以看狀態")
	await key("back")
	check(st.hud.stat == null and not st.hud.menu.is_empty(), "關掉狀態回到選單")
	await key("dir", Vector2i.DOWN)
	await key("ok")
	await sec(0.3)
	check(neo.acted and st.show_cursor and st.cursor == gray.cell, "只剩葛雷：選取框自動在葛雷身上")
	await click(lorn.cell)
	check(st.hud.stat == lorn, "點行動過的同伴看狀態")
	await key("back")
	await key("back")
	check(st.cursor == gray.cell, "Esc 回到葛雷")
	await key("ok")
	check(not st.range_cells.is_empty(), "葛雷可以選取")
	# 騎槍隔一格：對方無法反擊；鄰格會反擊
	var b2 = st.find("bandit")
	check(DB.in_range(neo, 2) and not DB.in_range(b2, 2) and DB.in_range(b2, 1), "尼奧隔一格攻擊不會被反擊，鄰格會")
	# 站在原地，直接點打得到的敵人就進入攻擊
	b2.place_at(gray.cell + Vector2i(1, 0))
	b2.hp = 1
	gray.hit = 200
	await click(b2.cell)
	check(not st.hud.forecast.is_empty() and st.hud.forecast.t == b2, "原地點敵人直接看到攻擊預測")
	await key("ok")
	check(await until(func(): return not is_instance_valid(b2) or b2.hp <= 0, true), "確定後原地出手")
	# 路線：繞得過去就不穿過同伴
	lorn.place_at(Vector2i(3, 12))
	gray.place_at(Vector2i(4, 12))
	var p: Array = st.path(st.reach(lorn), Vector2i(5, 12), lorn.cell)
	check(p.size() == 4 and not p.has(gray.cell), "走路會繞過同伴")
	print("%d failure(s)" % bad)
	quit(int(bad > 0))
