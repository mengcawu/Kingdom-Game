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
	n = {"title": 0, "map": 20, "battle": 40, "bow": 60, "camp": 80, "cliff": 90}[part]
	if part == "title":
		G.clear_save()
		await _title()
	else:
		await _stage(part)
	quit()


func _title() -> void:
	var main = load("res://scenes/main.tscn").instantiate()
	root.add_child(main)
	await sec(1.0)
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
