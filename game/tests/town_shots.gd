extends SceneTree
## 商圈操作與截圖：xvfb-run -a godot --path . --rendering-driver opengl3 --fixed-fps 30 -s tests/town_shots.gd -- <輸出資料夾> <street|inn|weapon|item|church>
## 不給資料夾名（--headless）就只檢查流程

var G
var out := ""
var n := 0
var town
var got := {}


func _initialize() -> void:
	_go.call_deferred()


func frames(k: int) -> void:
	for i in k:
		await process_frame


func shot(s: String) -> void:
	if DisplayServer.get_name() == "headless":
		return
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("%s/town_%s_%02d.png" % [out, s, n])
	n += 1


func key(k: String, d := Vector2i.ZERO, w := 8) -> void:
	G.inp.emit({"k": k, "dir": d, "mouse": false})
	await frames(w)


func right(k := 1) -> void:
	for i in k:
		await key("dir", Vector2i.RIGHT, 30)


func check(c: bool, s: String) -> void:
	print(("PASS  " if c else "FAIL  ") + s)


func _party() -> Dictionary:
	var p := {}
	var U = load("res://scripts/unit.gd")
	for a in [["lorn", 11], ["neo", 10], ["gray", 8], ["nicole", 9], ["chip", 7], ["serene", 10]]:
		var u = U.new()
		u.setup(a[0], Vector2i.ZERO, 0)
		u.train(a[1])
		u.items = ["potion", "potion2"]
		p[a[0]] = u.to_dict()
		u.free()
	p.gray["down"] = true
	return p


func _go() -> void:
	var o := OS.get_cmdline_user_args()
	out = o[0]
	var part: String = o[1]
	G = root.get_node("G")
	await process_frame
	town = load("res://scripts/town.gd").new()
	root.add_child(town)
	(func(): got = await town.run({"chapter": "ch5", "start": true, "town": true, "party": _party(), "story": {}, "gold": 900})).call()
	await frames(70)
	await shot(part)
	match part:
		"street":
			await right()
			await frames(30)
			await shot(part)
			await right(3)
			await frames(130)
			await shot(part)
			await key("ok", Vector2i.ZERO, 20)
			await shot(part)
			check(not town.st.hud.qa.is_empty() and "葛雷" in town.st.hud.qa.s, "有人沒復活，出鎮前會提醒")
			await key("ok", Vector2i.ZERO, 60)
			check(got.get("chapter") == "ch5" and not got.town and got.party.gray.down, "出鎮：帶著隊伍進下一章，葛雷還沒復活")
		"inn":
			await key("ok", Vector2i.ZERO, 60)
			await shot(part)
			await right()
			await key("ok", Vector2i.ZERO, 20)
			await shot(part)
			await key("ok", Vector2i.ZERO, 60)
			if "蓋掉" in town.st.hud.qa.get("s", ""):  # 這台跑過測試，第一格已有記錄
				await key("ok", Vector2i.ZERO, 60)
			check(G.load_save(1).get("town", false) and int(G.load_save(1).gold) == 900, "旅店記錄在第一格")
			await right()
			await key("ok", Vector2i.ZERO, 20)
			await shot(part)
			await key("ok", Vector2i.ZERO, 20)
			await key("ok", Vector2i.ZERO, 30)
			check(got.get("town", false), "讀取剛才的記錄")
		"weapon":
			await right()
			await frames(30)
			await key("ok", Vector2i.ZERO, 60)
			await shot(part)
			await key("ok", Vector2i.ZERO, 20)
			await shot(part)
			await key("ok", Vector2i.ZERO, 20)
			await shot(part)
			await key("ok", Vector2i.ZERO, 20)
			await shot(part)
			await key("ok", Vector2i.ZERO, 20)
			check(town.gold == 580 and town.mem[0].wpn == "騎士劍" and "sword0" in town.mem[0].items, "買騎士劍並換上，舊劍進背包")
			await key("back", Vector2i.ZERO, 10)
			await right()
			await key("ok", Vector2i.ZERO, 10)
			await key("ok", Vector2i.ZERO, 10)
			await shot(part)
			await key("ok", Vector2i.ZERO, 10)
			await key("ok", Vector2i.ZERO, 20)
			check(town.gold == 590 and town.mem[0].items.size() == 2, "賣掉一瓶傷藥，半價")
		"item":
			await right(2)
			await frames(60)
			await key("ok", Vector2i.ZERO, 60)
			await key("ok", Vector2i.ZERO, 10)
			await key("ok", Vector2i.ZERO, 10)
			await shot(part)
			await right()
			await key("ok", Vector2i.ZERO, 20)
			check(town.gold == 880 and town.mem[1].items.count("potion") == 2, "買一瓶傷藥給尼奧")
		"church":
			await right(3)
			await frames(100)
			await key("ok", Vector2i.ZERO, 60)
			await key("ok", Vector2i.ZERO, 10)
			await shot(part)
			await key("ok", Vector2i.ZERO, 10)
			await shot(part)
			await key("ok", Vector2i.ZERO, 45)
			await shot(part)
			await frames(60)
			check(town.down.is_empty() and town.gold == 900 - 8 * 15, "葛雷復活，扣奉獻")
			await key("ok", Vector2i.ZERO, 10)
			await right()
			await key("ok", Vector2i.ZERO, 10)
			await shot(part)
			await key("ok", Vector2i.ZERO, 10)
			await key("ok", Vector2i.ZERO, 40)
			await shot(part)
			await frames(75)
			await shot(part)
			check(town.mem[0].cls == "灰鷹劍士" and town.mem[0].promoted, "洛恩轉職")
	quit()
