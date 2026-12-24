extends RefCounted
## 章節共用：對白、走位、燈光，以及戰棋會呼叫的事件（各章覆寫需要的部分）。

var ID := ""
var NEXT := ""
var GOAL: Array = []
var TITLE := ""
var NEXT_TITLE := ""
var LOST := ""
var BOT_POST := false  # 測試用：電腦代打時守在 bot_flow 指定的位置
var GOAL_COL := Color(1.0, 0.76, 0.20)
var MUSIC := ["player", "enemy"]
var st


# ---- 各章覆寫 ----
func prologue() -> void:
	pass


func setup(_team := {}) -> void:
	pass


func intro() -> void:
	pass


func epilogue() -> void:
	pass


## 地圖載入後的布置（夜色、燈、目標格）；讀檔也會呼叫
func dress() -> void:
	pass


func hint(_u) -> String:
	return ""


## 每回合都顯示在上方的提醒（第三回合起；前兩回合顯示 hint）
func notice() -> String:
	return ""


func on_turn(_n: int) -> void:
	pass


func on_end(_n: int) -> void:  # 一整個回合（雙方）結束
	pass


func banner(n: int) -> String:
	return "第 %d 回合　我方行動" % n


func on_engage(_a, _t) -> void:
	pass


func on_act(_u) -> void:  # 我方一個人行動完
	pass


func last_words(_u) -> void:
	pass


func on_down(_u, _by) -> void:
	pass


func battle_bg(c: Vector2i) -> String:
	return "forest" if DB.TCHAR.get(st.rows[c.y][c.x], "") == "forest" else "field"


func restored() -> void:  # 讀中途存檔後，補回會變動的地形
	pass


func foe_flow(_u) -> Dictionary:  # 敵人不是衝著最近的人來，而是要攻到某個地方
	return {}


func flees(u) -> bool:  # 敗退離場，不是倒下
	return DB.CHAR[u.id].has("flee")


func breach(_c: Vector2i) -> bool:  # 敵人踩上這格就算失守
	return false


func on_breach(_u) -> void:
	pass


func bot_flow(_u) -> Dictionary:  # 測試用：電腦代打時我方的目的地
	return {}


# ---- 工具 ----
## 從地圖邊緣走進來一個人；格子被占就往旁邊挪
func _enter(id: String, c: Vector2i, from: Vector2i, s := 1):
	for k in [c, c + Vector2i(from.y, from.x), c - Vector2i(from.y, from.x), c + Vector2i(from.y, from.x) * 2]:
		if st.inside(k) and st.unit_at(k) == null and st.terrain(k)[1] > 0:
			var u = st.add_ally(id, k, st.reserve if s == 0 and not st.reserve.get(id, {}).is_empty() else {}, 4) if s == 0 else st.add_unit(id, k, 1)
			u.place_at(k + from)
			u.awake = true
			await st.pan_to(k)
			await u.walk_path([k])
			u.place_at(k)
			return u
	return null


func _say(a: Array) -> void:
	for l in a:
		await st.say(l[0], l[1], l[2] if l.size() > 2 else "")


## 一段劇情：鎖住操作 → 對白 → 還給玩家
func _talk(a: Array) -> void:
	st.scene_begin()
	await _say(a)
	st.scene_end()


func _line(a: Vector2i, b: Vector2i) -> Array:
	var out: Array = []
	while a != b:
		a += Vector2i(signi(b.x - a.x), 0) if a.x != b.x else Vector2i(0, signi(b.y - a.y))
		out.append(a)
	return out


func _campfire(c: Vector2i) -> void:
	var f := AnimatedSprite2D.new()
	f.sprite_frames = SpriteFrames.new()
	f.sprite_frames.set_animation_speed("default", 7)
	for i in 4:
		f.sprite_frames.add_frame("default", G.tex("ui/fire_%d" % i))
	f.centered = false
	f.position = Vector2(c * 40) + Vector2(8, -6)
	f.z_index = 11 + c.y * 2
	f.light_mask = 0
	f.material = CanvasItemMaterial.new()
	f.material.light_mode = CanvasItemMaterial.LIGHT_MODE_UNSHADED
	st.world.add_child(f)
	f.play()
	var l := _light(Vector2(c * 40) + Vector2(20, 22), 420, Color(1.0, 0.62, 0.30), 1.0)
	var tw := l.create_tween().set_loops()
	for e in [0.92, 1.04, 0.96, 1.08]:
		tw.tween_property(l, "energy", e, 0.16)


var _glow := {}


## 分階光圈，和像素畫風一致
func _light(p: Vector2, size: int, col: Color, energy: float) -> PointLight2D:
	if not _glow.has(size):
		var g := GradientTexture2D.new()
		g.fill = GradientTexture2D.FILL_RADIAL
		g.fill_from = Vector2(0.5, 0.5)
		g.fill_to = Vector2(0.5, 0.0)
		g.width = size
		g.height = size
		var gr := Gradient.new()
		gr.interpolation_mode = Gradient.GRADIENT_INTERPOLATE_CONSTANT
		gr.offsets = PackedFloat32Array([0.0, 0.22, 0.4, 0.58, 0.76, 0.98])
		gr.colors = PackedColorArray([Color(1, 1, 1), Color(0.8, 0.8, 0.8), Color(0.58, 0.58, 0.58), Color(0.36, 0.36, 0.36), Color(0.16, 0.16, 0.16), Color(0, 0, 0)])
		g.gradient = gr
		_glow[size] = g
	var l := PointLight2D.new()
	l.texture = _glow[size]
	l.color = col
	l.energy = energy
	l.position = p
	l.range_z_max = 200
	st.world.add_child(l)
	return l
