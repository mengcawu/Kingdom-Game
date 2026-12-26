extends SceneTree
## 炎龍式節奏的逐格截圖（固定時間步進）：
## xvfb-run -a godot --path . --rendering-driver opengl3 --fixed-fps 30 -s tests/fd_shots.gd -- <輸出資料夾> <phase|move|heal|fight 我方 敵方 章|ask|panel>

var G
var out := ""
var st
var ch


func _initialize() -> void:
	_go.call_deferred()


func snap(n: String, frames: int, every: int) -> void:
	for i in frames:
		await process_frame
		if i % every == 0:
			await RenderingServer.frame_post_draw
			root.get_texture().get_image().save_png("%s/%s_%03d.png" % [out, n, i])


func _load(c: String, team := {}) -> void:
	st = load("res://scripts/stage.gd").new()
	root.add_child(st)
	ch = load("res://scripts/%s.gd" % c).new()
	ch.st = st
	st.chapter = ch
	ch.setup(team)
	st.turn = 7
	st.cam = st._clamp(st.center_of(st.find("lorn").cell))
	await process_frame


func _go() -> void:
	var o := OS.get_cmdline_user_args()
	G = root.get_node("G")
	out = o[0]
	await process_frame
	match o[1]:
		"phase":
			await _load("ch3")
			st.hud.phase(0, 7, "再撐 2 回合")
			await snap("phase", 96, 4)
		"look":  # look 章 x y：看某一處的小人物
			await _load(o[2])
			st.cam = st._clamp(st.center_of(Vector2i(int(o[3]), int(o[4]))))
			await snap("look_%s_%s" % [o[2], o[3]], 7, 6)
		"move":
			await _load("ch1")
			var u = st.find("lorn")
			st.cursor = u.cell
			st.show_cursor = true
			st.range_from = u.cell
			st.range_cells = st.reach(u)
			await snap("move", 60, 5)
		"heal":
			await _load("ch4")
			var a = st.find("serene")
			var t = st.find("lorn")
			t.place_at(a.cell + Vector2i(2, 0))
			t.hp = 20
			st.cam = st._clamp(st.center_of(a.cell))
			st.cast_heal(a, t)
			await snap("heal", 110, 5)
		"fight":
			await _load(o[4])
			var a = st.find(o[2])
			var t = st.find(o[3])
			a.place_at(t.cell + Vector2i(0, 1))
			st.battle.shots = []
			var hp0 := {0: a.hp, 1: t.hp}
			st.battle.play(a, t, [{"side": 0, "dmg": 14, "hit": true, "crit": false, "hp": {0: a.hp, 1: t.hp - 14}}, {"side": 1, "dmg": 9, "hit": true, "crit": false, "hp": {0: a.hp - 9, 1: t.hp - 14}}], ch.battle_bg(t.cell), hp0)
			await snap(o[3], 150, 6)
		"ask":
			await _load("ch1")
			st.hud.ask("neo", "還有 2 個人沒有行動。要結束這一回合嗎？")
			await snap("ask", 40, 39)
		"panel":
			await _load("ch4")
			st.cursor = st.find("serene").cell
			st.cam = st._clamp(st.center_of(st.cursor))
			await snap("panel_mp", 20, 19)
			st.cursor = st.find("neo").cell
			st.cam = st._clamp(st.center_of(st.cursor))
			await snap("panel_none", 20, 19)
	quit()
