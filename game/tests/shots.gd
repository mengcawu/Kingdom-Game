extends SceneTree
## 用模擬輸入走一遍並截圖：xvfb-run -a godot --path game --rendering-driver opengl3 -s tests/shots.gd -- 輸出資料夾

var out := ""
var G
var n := 0


func _initialize() -> void:
	out = OS.get_cmdline_user_args()[0]
	_run()


func frames(k: int) -> void:
	for i in k:
		await process_frame


func sec(t: float) -> void:
	await create_timer(t).timeout


func shot(s: String) -> void:
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("%s/%02d_%s.png" % [out, n, s])
	n += 1


func ok(p = null) -> void:
	if p == null:
		G.inp.emit({"k": "ok", "mouse": false})
	else:
		G.inp.emit({"k": "ok", "mouse": true, "pos": p})
	await frames(3)


func hover(p: Vector2) -> void:
	G.inp.emit({"k": "hover", "pos": p, "mouse": true})
	await frames(3)


func talk(k: int) -> void:  # 連按把 k 句話按完
	for i in k:
		await sec(0.3)
		await ok()
		await ok()


func _run() -> void:
	await process_frame
	G = root.get_node("G")
	var part: String = OS.get_cmdline_user_args()[1]
	n = {"title": 0, "map": 20, "battle": 40, "bow": 60, "camp": 80, "cliff": 90, "day": 100, "night": 120, "fight2": 140, "out2": 160, "ttl": 180, "dawn": 200, "wood": 230, "steal": 250, "holy": 270, "out3": 300, "sub": 330, "wave": 340, "knife": 360, "keep": 380, "siege": 400, "climb": 430, "ted": 450, "vow": 470, "duke": 490, "high": 520, "wind": 550, "fio": 570, "stone": 600, "ring": 620, "film": 660}[part]
	if part in ["day", "night", "fight2", "out2"]:
		await _ch2(part)
	elif part in ["dawn", "wood", "steal", "holy", "out3", "wave", "knife"]:
		await _ch3(part)
	elif part in ["keep", "siege", "climb", "ted", "vow", "duke"]:
		await _ch4(part)
	elif part in ["high", "wind", "fio", "stone", "ring"]:
		await _ch5(part)
	elif part in ["ttl", "sub"]:
		var t = load("res://scripts/title.gd").new()
		t.has = true
		root.add_child(t)
		await sec(1.2)
		await shot("title")
		if part == "sub":
			t.pick()
			G.inp.emit({"k": "dir", "dir": Vector2i.DOWN, "mouse": false})
			await ok()
			await shot("chapters")
	elif part == "film":  # 片頭整段播完接選單
		var m = load("res://scenes/main.tscn").instantiate()
		root.add_child(m)
		var last := 0.0
		for at in [1.5, 3.0, 5.0, 10.0, 16.0, 21.0, 25.2, 25.6, 26.5, 28.6, 28.9, 29.3, 31.0]:
			await sec(at - last)
			last = at
			await shot("film")
	elif part == "title":
		G.clear_save()
		await _title()
	else:
		await _stage(part)
	quit()


func _title() -> void:
	var main = load("res://scenes/main.tscn").instantiate()
	root.add_child(main)
	await sec(0.6)
	await ok()  # 略過片頭
	await sec(1.4)
	await shot("title")
	await ok()
	await sec(1.6)
	await shot("card")
	await sec(3.0)
	await shot("guild")
	await talk(2)
	await sec(1.2)
	await shot("talk")
	G.inp.emit({"k": "back", "mouse": false})  # 略過
	await sec(3.6)
	await shot("ch1card")
	await sec(2.2)
	await shot("lookout")
	await talk(1)
	await sec(1.5)
	await shot("brugg")
	await talk(3)
	await sec(1.0)
	await shot("gray")


func _stage(part: String) -> void:
	var st = load("res://scripts/stage.gd").new()
	root.add_child(st)
	var ch = load("res://scripts/ch1.gd").new()
	ch.st = st
	st.chapter = ch
	if part == "camp":
		ch.epilogue()
		await sec(4.2)
		await shot("camp")
		await talk(4)
		await sec(1.0)
		await shot("camp")
		await talk(3)
		await sec(2.2)
		await shot("camp")
		await talk(7)
		for i in 2:
			await sec(1.1)
			await shot("alone")
		return
	ch.setup()
	var neo = st.find("neo")
	var ban = st.find("bandit")
	var arc = st.find("archer")
	if part == "battle" or part == "bow":
		neo.place_at(Vector2i(8, 11))
		ban.place_at(Vector2i(9, 11))
		arc.place_at(Vector2i(7, 9))
		st.cam = st.center_of(neo.cell)
		neo.xp = 95
		seed(3)
		if part == "battle":
			st.attack(neo, ban)
		else:
			st.attack(arc, neo)
		for i in 15:
			await sec(0.16)
			await shot("b")
		await sec(1.6)
		await shot("end")
		if part == "battle":
			await sec(1.5)
			await shot("lv")
			await ok()
			st.attack(st.find("lorn"), st.find("brugg"))
			await sec(1.0)
			await shot("boss")
		return
	if part == "cliff":  # 懸崖擋路、樹後站人、能攻擊時的藍色圖示
		G.turbo = true
	st.run()
	await sec(2.0)
	if part == "cliff":
		G.turbo = false
		st.find("lorn").place_at(Vector2i(18, 10))
		st.find("gray").place_at(Vector2i(15, 10))
		neo.place_at(Vector2i(20, 9))
		arc.place_at(Vector2i(18, 11))
		st.cam = st.center_of(Vector2i(18, 9))
		await sec(0.5)
		await ok(st.screen(Vector2i(18, 10)))
		await sec(0.4)
		await shot("range")
		await ok(st.screen(Vector2i(18, 10)))
		await sec(0.6)
		await shot("menu")
		G.inp.emit({"k": "back", "mouse": false})
		await frames(3)
		G.inp.emit({"k": "back", "mouse": false})
		await frames(3)
		st.say("lorn", "這道懸崖過不去，得繞路。")
		await sec(1.5)
		await shot("say")
		return
	await sec(3.0)  # 等回合字樣與鏡頭歸位，才開始收輸入
	await hover(st.screen(Vector2i(3, 12)))
	await shot("map")
	await ok(st.screen(Vector2i(3, 12)))
	await sec(0.3)
	await shot("range")
	await ok(st.screen(Vector2i(7, 11)))
	await sec(0.7)
	await shot("walk")
	await sec(1.6)
	await shot("cross")
	G.inp.emit({"k": "dir", "dir": Vector2i.UP, "mouse": false})
	await frames(2)
	G.inp.emit({"k": "dir", "dir": Vector2i.RIGHT, "mouse": false})
	await ok()
	await sec(0.2)
	await shot("status")
	G.inp.emit({"k": "back", "mouse": false})
	await frames(3)
	G.inp.emit({"k": "dir", "dir": Vector2i.RIGHT, "mouse": false})
	await ok()
	await sec(0.2)
	await shot("item")
	G.inp.emit({"k": "back", "mouse": false})
	await frames(3)
	G.inp.emit({"k": "dir", "dir": Vector2i.DOWN, "mouse": false})
	await ok()
	await sec(0.3)
	ban.place_at(Vector2i(6, 13))
	neo.place_at(Vector2i(5, 13))
	await ok(st.screen(Vector2i(6, 13)))
	await shot("inspect")
	await ok(st.screen(Vector2i(6, 13)))
	await shot("status")
	await ok()
	await ok(st.screen(Vector2i(5, 13)))
	await ok(st.screen(Vector2i(5, 13)))
	await sec(0.4)
	await ok()
	await sec(0.3)
	await shot("forecast")
	G.inp.emit({"k": "back", "mouse": false})
	await frames(2)
	G.inp.emit({"k": "back", "mouse": false})
	await frames(2)
	G.inp.emit({"k": "back", "mouse": false})
	await frames(2)
	await ok(st.screen(Vector2i(10, 12)))
	await shot("system")
	G.inp.emit({"k": "back", "mouse": false})
	await frames(2)
	st.find("lorn").place_at(Vector2i(8, 6))
	st.add_chest(Vector2i(10, 5), [], true)
	st.cam = st.center_of(Vector2i(8, 6))
	await sec(0.3)
	await shot("chest")


## 第二章：day 慶典、night 深夜到開戰、fight2 戰鬥中各事件、out2 城外
func _ch2(part: String) -> void:
	var st = load("res://scripts/stage.gd").new()
	root.add_child(st)
	var ch = load("res://scripts/ch2.gd").new()
	ch.st = st
	st.chapter = ch
	match part:
		"day":
			ch.prologue()
			for i in 16:
				await sec(1.0)
				if i % 3 == 0:
					await shot("day")
				await ok()
				await ok()
		"night":
			st.dlg.black = 1.0
			st.dlg.skippable = true
			var f := func():
				await ch._night()
				ch.setup()
				await ch.intro()
			f.call()
			for i in 38:
				await sec(1.0)
				if i % 3 == 0:
					await shot("night")
				await ok()
				await ok()
		"fight2":
			ch.setup()
			st.cam = st.center_of(Vector2i(5, 9))
			await sec(0.5)
			await shot("gate")
			st.find("nicole").place_at(Vector2i(16, 9))
			st.find("lorn").place_at(Vector2i(16, 8))
			st.cam = st.center_of(Vector2i(15, 9))
			G.bot = false
			ch.on_act(st.find("nicole"))
			await sec(1.6)
			await shot("mask")
			await sec(2.4)
			await talk(2)
			ch.on_turn(3)
			await sec(2.0)
			await shot("gray")
			await talk(2)
			await sec(0.3)
			seed(4)
			st.find("nicole").place_at(Vector2i(17, 11))
			var g = st.find("guard")
			st.attack(st.find("nicole"), g)
			for i in 5:
				await sec(0.5)
				await shot("nic")
			await sec(3.0)
			g.place_at(Vector2i(17, 8))
			st.attack(g, st.find("lorn"))
			for i in 6:
				await sec(0.22)
				await shot("grd")
			await sec(3.5)
			st.attack(st.find("bowman"), st.find("lorn"))
			await sec(0.5)
			await shot("bowman")
			await sec(4.0)
			st.run()
			await sec(1.8)
			await ok(st.screen(st.find("nicole").cell))
			await shot("range")
		"out2":
			st.story["mask"] = true
			ch.epilogue()
			await sec(4.5)
			for i in 6:
				await shot("out")
				await talk(3)
				await sec(0.6)


## 第三章：dawn 羊皮紙與奇普、wood 開戰、steal 偷竊與寶箱、holy 法術與治療、out3 戰後
func _ch3(part: String) -> void:
	var st = load("res://scripts/stage.gd").new()
	root.add_child(st)
	var ch = load("res://scripts/ch3.gd").new()
	ch.st = st
	st.chapter = ch
	if part in ["dawn", "wood", "out3"]:
		if part == "wood":
			st.dlg.black = 1.0
			ch.setup()
		{"dawn": ch.prologue, "wood": ch.intro, "out3": ch.epilogue}[part].call()
		for i in {"dawn": 26, "wood": 13, "out3": 19}[part]:
			await sec(1.1)
			await shot(part)
			await ok()
			await ok()
		return
	ch.setup()
	var chip = st.find("chip")
	var g = st.find("guard")
	var vera = st.find("vera")
	if part == "steal":
		vera.place_at(Vector2i(12, 7))
		chip.place_at(Vector2i(11, 7))
		st.cam = st.center_of(chip.cell)
		G.turbo = true
		st.run()
		await sec(1.0)
		G.turbo = false
		await ok(st.screen(chip.cell))
		await sec(0.3)
		await shot("range")
		await ok(st.screen(chip.cell))
		await sec(0.4)
		G.inp.emit({"k": "dir", "dir": Vector2i.LEFT, "mouse": false})
		await frames(2)
		await shot("menu")
		await ok()
		await sec(0.3)
		await shot("target")
		seed(1)
		await ok()
		await sec(0.4)
		await shot("got")
		await sec(3.0)
		var lorn = st.find("lorn")
		lorn.place_at(Vector2i(5, 4))
		st.cam = st.center_of(lorn.cell)
		st._open_chest(lorn)
		await sec(0.4)
		await shot("locked")
		await sec(1.5)
		lorn.place_at(Vector2i(12, 9))
		chip.place_at(Vector2i(5, 4))
		st._open_chest(chip)
		await sec(0.6)
		await shot("open")
		await sec(1.8)
		var neo = st.find("neo")
		st.give_weapon(chip, neo, chip.items.find("spear"))
		await sec(1.5)
		st.hud.status(neo, [neo])
		await sec(0.3)
		await shot("spear")
		return
	if part == "knife":
		chip.place_at(Vector2i(13, 8))
		g.place_at(Vector2i(14, 8))
		st.cam = st.center_of(chip.cell)
		seed(3)
		st.attack(chip, g)
		for i in 16:
			await frames(2)
			await shot("k")
		return
	if part == "wave":
		ch.on_turn(3)
		for i in 5:
			await sec(0.6)
			await shot("wave")
		await ok()
		await ok()
		await ok()
		await sec(0.5)
		vera.place_at(Vector2i(14, 8))
		st.cam = st.center_of(Vector2i(13, 9))
		await sec(0.3)
		ch.on_end(8)
		for i in 9:
			await sec(0.8)
			await shot("end")
			if i < 5:
				await ok()
				await ok()
		return
	var fr = st.find("friar")
	fr.place_at(Vector2i(14, 9))
	st.find("lorn").place_at(Vector2i(12, 9))
	st.cam = st.center_of(Vector2i(13, 9))
	seed(3)
	st.attack(fr, st.find("lorn"))
	for i in 12:
		await sec(0.16)
		await shot("holy")
	await sec(3.0)
	g.place_at(Vector2i(14, 10))
	g.hp = 12
	st._ai(fr)
	for i in 6:
		await sec(0.35)
		await shot("heal")
	await sec(0.8)
	vera.place_at(Vector2i(13, 9))
	seed(3)
	st.attack(vera, st.find("lorn"))
	for i in 8:
		await sec(0.45)
		await shot("vera")
		if i < 4:
			await ok()


func _ch4(part: String) -> void:
	var st = load("res://scripts/stage.gd").new()
	root.add_child(st)
	var ch = load("res://scripts/ch4.gd").new()
	ch.st = st
	st.chapter = ch
	if part in ["keep", "vow"]:
		if part == "keep":
			st.story["mask"] = true
			ch.prologue()
		else:
			st.story["lucian_dead"] = true
			ch.epilogue()
		for i in 24:
			await sec(1.0)
			if i > 2:
				await shot(part)
			await ok()
			await ok()
		return
	ch.setup()
	var lorn = st.find("lorn")
	var serene = st.find("serene")
	if part == "siege":
		st.cam = st.center_of(Vector2i(11, 8))
		await sec(0.5)
		await shot("gate")
		st.cam = st.center_of(Vector2i(8, 16))
		await sec(0.3)
		await shot("foe")
		st.cam = st.center_of(Vector2i(19, 4))
		await sec(0.3)
		await shot("cellar")
		lorn.hp = 30
		G.turbo = true
		st.run()
		await sec(1.0)
		G.turbo = false
		await ok(st.screen(serene.cell))
		await sec(0.3)
		await ok(st.screen(serene.cell))
		await sec(0.3)
		G.inp.emit({"k": "dir", "dir": Vector2i.LEFT, "mouse": false})
		await frames(2)
		await shot("menu")
		await ok()
		await sec(0.2)
		await shot("pick")
		await ok()
		for i in 12:
			await sec(0.13)
			await shot("heal")
		return
	if part == "climb":
		ch.on_turn(3)
		for i in 8:
			await sec(0.7)
			await shot("climb")
			await ok()
		var m = st.find("merc")
		m.place_at(Vector2i(6, 10))
		st.find("chip").place_at(Vector2i(6, 9))
		st.find("chip").hp = 30
		st.cam = st.center_of(Vector2i(6, 9))
		await sec(0.3)
		await shot("wall")
		return
	if part == "ted":
		lorn.place_at(Vector2i(20, 2))
		st.flags["barrel"] = 1
		ch._ted(2)
		for i in 13:
			await sec(0.9)
			await shot("ted")
			await ok()
			await ok()
		return
	var luc = st.find("lucian")
	lorn.place_at(Vector2i(12, 11))
	luc.place_at(Vector2i(12, 12))
	seed(4)
	st.battle.play(lorn, luc, [{"side": 1, "hit": true, "crit": false, "dmg": 20, "hp": {0: 60, 1: 150}}], "fort", {0: 80, 1: 150})
	for i in 7:
		await sec(0.12)
		await shot("lucian")
	await sec(2.0)
	luc.id = "duke"
	luc.uname = "奧德蘭公爵"
	st.battle.play(lorn, luc, [{"side": 1, "hit": true, "crit": false, "dmg": 40, "hp": {0: 40, 1: 150}}], "fort", {0: 80, 1: 150})
	for i in 24:
		await sec(0.04)
		await shot("duke")


func _ch5(part: String) -> void:
	var st = load("res://scripts/stage.gd").new()
	root.add_child(st)
	var ch = load("res://scripts/ch5.gd").new()
	ch.st = st
	st.chapter = ch
	if part in ["high", "ring"]:
		if part == "high":
			ch.prologue()
		else:
			st.story["carve"] = true
			st.story["ted"] = true
			ch.epilogue()
		for i in 40:
			await sec(1.0)
			if i > 1:
				await shot(part)
			await ok()
			await ok()
		return
	ch.setup()
	var lorn = st.find("lorn")
	var fio = st.find("fio")
	if part == "stone":
		st.find("gray").place_at(Vector2i(7, 5))
		st.cam = st.center_of(Vector2i(7, 5))
		st.find("gray").place_at(Vector2i(4, 15))
		lorn.place_at(Vector2i(7, 5))
		st.find("chip").place_at(Vector2i(8, 6))
		ch.on_act(lorn)
		for i in 9:
			await sec(1.0)
			await shot("stone")
			await ok()
			await ok()
		return
	if part == "wind":
		ch.intro()
		for i in 13:
			await sec(1.0)
			if i > 1:
				await shot("intro")
			await ok()
			await ok()
		await sec(0.5)
		st.turn = 3
		st.flags["t3"] = true
		st.run()
		for i in 6:
			await sec(0.4)
			await shot("gale")
		return
	st.cam = st.center_of(Vector2i(17, 6))
	var merc = st.find("merc")
	merc.place_at(Vector2i(18, 6))
	await sec(0.4)
	seed(3)
	st.attack(fio, merc)
	for i in 14:
		await sec(0.11)
		await shot("fio")
	await sec(1.4)
	await ok()
	st.find("warden").place_at(Vector2i(16, 6))
	st.cast_heal(st.find("warden"), fio)
	for i in 6:
		await sec(0.2)
		await shot("heal")
	await sec(1.5)
	await ok()
	st.hud.status(fio, [fio])
	await sec(0.3)
	await shot("status")
