extends SceneTree
## 法術逐格截圖（固定時間步進，不看機器快慢）：
## xvfb-run -a godot --path . --rendering-driver opengl3 -s tests/spells.gd -- <輸出資料夾> <duke|mage|friar|serene|heal|dukemiss> [每格毫秒]

class U:
	var id := ""
	var uname := ""
	var art := ""
	var lv := 9
	var hp := 80
	var hp_max := 106


func _init() -> void:
	_go.call_deferred()


func _u(id: String, n: String, hp := 80) -> U:
	var u := U.new()
	u.id = id
	u.art = id
	u.uname = n
	u.hp = hp
	return u


func _go() -> void:
	var o := OS.get_cmdline_user_args()
	var step := float(o[2]) if o.size() > 2 else 50.0
	await process_frame
	var b = load("res://scripts/battle.gd").new()
	root.add_child(b)
	b.set_process(false)
	var lorn := _u("lorn", "洛恩")
	match o[1]:
		"heal":
			b.play_heal(_u("serene", "瑟琳"), _u("lorn", "洛恩", 30), 42, "fort")
		"serene":
			b.play(_u("serene", "瑟琳"), _u("merc", "私兵"), [{"side": 0, "hit": true, "crit": false, "dmg": 40, "hp": {0: 80, 1: 40}}], "fort", {0: 80, 1: 80})
		_:
			var id: String = o[1].replace("miss", "")
			b.play(lorn, _u(id, id), [{"side": 1, "hit": not o[1].ends_with("miss"), "crit": false, "dmg": 40, "hp": {0: 40, 1: 80}}], "fort", {0: 80, 1: 80})
	var i := 0
	while b._on:
		for k in 2:
			await process_frame
		root.get_texture().get_image().save_png("%s/%s_%03d.png" % [o[0], o[1], i])
		b._process(step / 1000.0)
		i += 1
	quit()
