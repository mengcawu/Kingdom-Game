extends SceneTree
## 無畫面測試：godot --headless --path game -s tests/run_tests.gd

var failures := 0


func check(cond: bool, msg: String) -> void:
	if cond:
		print("PASS  ", msg)
	else:
		failures += 1
		printerr("FAIL  ", msg)


func _initialize() -> void:
	_run()


func _run() -> void:
	await process_frame
	var G = root.get_node("G")
	G.clear_save()
	G.turbo = true
	var st = load("res://scripts/stage.gd").new()
	root.add_child(st)
	var ch = load("res://scripts/ch1.gd").new()
	ch.st = st
	st.chapter = ch
	ch.setup()
	var DBS = load("res://scripts/db.gd")
	var lorn = st.find("lorn")
	var neo = st.find("neo")
	var ban = st.find("bandit")
	var ok := true
	for u in st.units:
		ok = ok and st.terrain(u.cell)[1] > 0
	check(ok and st.terrain(st.chests[0].cell)[1] > 0, "所有人物與寶箱都在能走的格子上")
	var cells := {}
	for u in st.units:
		cells[u.cell] = true
	check(cells.size() == st.units.size(), "沒有人站在同一格")
	var f: Dictionary = st.flow(lorn.cell, false)
	check(f.has(st.find("brugg").cell) and f.has(st.chests[0].cell), "從起點走得到頭目與寶箱")

	var r: Dictionary = st.reach(lorn)
	check(r.has(Vector2i(8, 12)) and not r.has(Vector2i(9, 12)), "洛恩在山道上最多走 5 格")
	check(not r.has(Vector2i(8, 15)), "水面不能走")
	var home: Vector2i = lorn.cell
	lorn.cell = Vector2i(17, 11)  # 崖壁 (17,8)～(17,10) 的正下方
	r = st.reach(lorn)
	check(not r.has(Vector2i(17, 10)) and not r.has(Vector2i(17, 8)), "懸崖不能直接穿越")
	lorn.fly = true
	r = st.reach(lorn)
	check(r.has(Vector2i(17, 10)) and r.has(Vector2i(17, 8)), "飛行部隊可以越過懸崖")
	lorn.fly = false
	lorn.cell = home
	r = st.reach(lorn)
	check(DBS.cost("~", false, true) == 1 and DBS.cost("H", false, true) == -1, "飛行可過水面，建築照樣擋")
	check(DBS.cost("P", false) == 2 and DBS.cost("P", true) == 3, "樹林耗 2，騎兵耗 3")
	check(r.has(neo.cell) and not st.stops(lorn, r).has(neo.cell), "可以穿過同伴，但不能停在同一格")
	check(st.path(r, Vector2i(6, 12), lorn.cell).size() == 3, "路徑是最短路")

	var g: Array = DBS.TERRAIN.grass
	check(DBS.damage(lorn, ban, g, g) == [17, 19], "傷害公式：洛恩打山賊 17～19（實得 %s）" % [DBS.damage(lorn, ban, g, g)])
	check(DBS.hit_rate(lorn, ban, g) - DBS.hit_rate(lorn, ban, DBS.TERRAIN.forest) == 12, "敵人躲在樹林裡，命中率少 12")
	check(DBS.damage(ban, st.find("gray"), g, g)[0] >= 1, "傷害至少 1 點")
	check(DBS.exp_gain(lorn, ban, 30, true) == 45, "二級打倒一級山賊得 45 經驗")
	check(not DBS.in_range(st.find("archer"), 1) and DBS.in_range(st.find("archer"), 3), "弓手不能打相鄰、能打三格")

	lorn.hp = 20
	st.use_item(lorn, lorn, 0)
	check(lorn.hp == 50 and lorn.items.is_empty(), "傷藥回復 30 點並用掉")
	lorn.place_at(st.chests[0].cell)
	st._open_chest(lorn)
	check(lorn.items.size() == 2 and st.chests[0].open, "開寶箱得到兩瓶傷藥")
	lorn.hp = 33
	lorn.xp = 60
	var snap: Dictionary = JSON.parse_string(JSON.stringify(st.snapshot_mid()))
	var s2 = load("res://scripts/stage.gd").new()
	root.add_child(s2)
	s2.load_map("ch1")
	s2.restore(snap)
	var l2 = s2.find("lorn")
	check(l2.hp == 33 and l2.xp == 60 and l2.cell == lorn.cell and l2.items.size() == 2 and s2.units.size() == st.units.size() and s2.chests[0].open, "存檔再讀檔，狀態一致")
	st.queue_free()
	s2.queue_free()

	await _ch2(DBS)

	var used: Rect2i = load("res://assets/units/lorn/lorn_walk_front_1.png").get_image().get_used_rect()
	var foot: float = (used.end.y - 9) / 40.0
	check(foot > 0.70 and foot < 0.80, "腳踩在格子約 3/4 高處（%.2f）" % foot)
	var T := 40
	var ids := ["lorn", "neo", "gray", "nicole", "chip", "serene", "vera", "brugg", "lucian", "duke", "king", "masked", "dora", "ted", "bandit", "archer", "guard", "knight", "merc", "heavy", "mage", "monk", "bowman", "friar"]
	for id in ids:
		var good := true
		for dir in ["front", "side", "back", "right"]:
			for i in 4:
				var tex: Texture2D = load("res://assets/units/%s/%s_walk_%s_%d.png" % [id, id, dir, i])
				good = good and tex != null and tex.get_size() == Vector2(T, T)
		check(good, "%s 的 16 張走路圖都剛好一格" % id)
		# 上半身必須是同一張圖整塊上提 1px，否則踏步時頭髮與輪廓會抖
		var moved := 0
		for dir in ["front", "side", "back", "right"]:
			var stand: Image = load("res://assets/units/%s/%s_walk_%s_1.png" % [id, id, dir]).get_image()
			for i in [0, 2]:
				var step: Image = load("res://assets/units/%s/%s_walk_%s_%d.png" % [id, id, dir, i]).get_image()
				for y in range(1, 28):
					for x in T:
						var a := stand.get_pixel(x, y)
						var b := step.get_pixel(x, y - 1)
						if a.a != b.a or (a.a > 0 and a != b):
							moved += 1
		check(moved == 0, "%s 踏步時上半身零抖動（差異 %d 像素）" % [id, moved])

	print("\n%d failure(s)" % failures)
	quit(1 if failures > 0 else 0)


func _ch2(DBS) -> void:
	var st = load("res://scripts/stage.gd").new()
	root.add_child(st)
	var ch = load("res://scripts/ch2.gd").new()
	ch.st = st
	st.chapter = ch
	var team := {"lorn": {"id": "lorn", "side": 0, "x": 0, "y": 0, "hp": 71, "hp_max": 71, "ap": 40, "dp": 20, "dx": 11, "lv": 5, "xp": 30, "items": ["potion2"], "awake": true, "hold": false},
		"gray": {"id": "gray", "side": 0, "x": 0, "y": 0, "hp": 70, "hp_max": 70, "ap": 33, "dp": 21, "dx": 4, "lv": 6, "xp": 0, "items": [], "awake": true, "hold": false}}
	ch.setup(team)
	var lorn = st.find("lorn")
	var nicole = st.find("nicole")
	check(lorn.lv == 5 and lorn.ap == 40 and lorn.items == ["potion2"], "第二章：洛恩帶著第一章的等級與道具")
	check(nicole != null and st.find("gray") == null, "第二章：妮可加入，葛雷還沒到")
	var ok: bool = st.terrain(st.chests[0].cell)[1] > 0
	for u in st.units:
		ok = ok and st.terrain(u.cell)[1] > 0
	var f: Dictionary = st.flow(lorn.cell, false)
	check(ok and f.has(Vector2i(1, 10)) and f.has(st.chests[0].cell), "第二章：站位合法，走得到城門與寶箱")
	nicole.place_at(Vector2i(13, 9))
	await ch.on_act(nicole)
	check(st.story.has("mask") and st.result == "", "妮可停在噴水池旁，撿到蒙面布")
	var n0: int = st.side(1).size()
	await ch.on_turn(2)
	check(st.side(1).size() == n0 + 1, "第 2 回合敵方援兵一名")
	await ch.on_turn(2)
	check(st.side(1).size() == n0 + 1, "同一回合讀檔不會重複來援兵")
	var snap: Dictionary = JSON.parse_string(JSON.stringify(st.snapshot()))
	await ch.on_turn(3)
	var gray = st.find("gray")
	check(gray != null and gray.lv == 6 and gray.cell == Vector2i(16, 18), "第 3 回合葛雷從南街趕到，等級不變")
	var s2 = load("res://scripts/stage.gd").new()
	root.add_child(s2)
	var c2 = load("res://scripts/ch2.gd").new()
	c2.st = s2
	s2.chapter = c2
	s2.load_map("ch2")
	c2.dress()
	s2.restore(snap)
	await c2.on_turn(3)
	check(s2.find("gray") != null and s2.find("gray").lv == 6 and s2.story.has("mask") and s2.goal_cells.size() == 4, "第二章讀檔後葛雷照樣趕到、旗標與城門都在")
	st.find("neo").place_at(Vector2i(1, 10))
	await ch.on_act(st.find("neo"))
	check(st.result == "", "尼奧到城門不算過關")
	lorn.place_at(Vector2i(1, 11))
	await ch.on_act(lorn)
	check(st.result == "win", "洛恩抵達城門就過關")
	st.find("neo").hp = 1
	st.fallen["neo"] = st.find("neo").to_dict()
	var p: Dictionary = st.party()
	check(p.size() == 4 and p.neo.hp == p.neo.hp_max, "四人都帶到下一章，體力補滿")
	s2.result = ""
	c2.on_down(s2.find("nicole"), null)
	check(s2.result == "lose", "妮可倒下就失敗")
	check(DBS.in_range(nicole, 2) and DBS.in_range(nicole, 3) and not DBS.in_range(nicole, 1), "妮可打兩、三格，不能打相鄰")
	st.queue_free()
	s2.queue_free()
