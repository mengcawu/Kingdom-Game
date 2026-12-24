extends CanvasLayer
## 標題畫面：黃昏山道上的三人背影

var c := Node2D.new()
var hd: Node2D  # 背景與人物（高清）
var i := 0
var sub := false  # 正在選章節
var has := false
var fade := 1.0
var t := 0.0
var art := {}
var bt := Node2D.new()  # 按鈕底
var sel_t := 0.0
var _last := ""


func _ready() -> void:
	layer = 5
	hd = G.hd_layer(self, _paint_hd)
	hd.scale = Vector2(0.8, 0.8)
	G.crisp(bt)
	bt.draw.connect(_paint_bt)
	add_child(bt)
	add_child(c)
	c.draw.connect(_paint)
	i = 1 if has else 0
	var j: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/battle/battle.json"))
	for n in ["lorn", "neo", "gray"]:
		art[n] = [G.tex("battle/%s/0" % n), Vector2(j[n].foot[0], j[n].foot[1])]
	G.bgm("oath")


func _process(d: float) -> void:
	t += d
	fade = maxf(0, fade - d * 1.6)
	var now := str(sub) + str(i)
	sel_t = sel_t + d if now == _last else 0.0
	_last = now
	c.queue_redraw()
	bt.queue_redraw()
	hd.queue_redraw()


func _rect(k: int) -> Rect2:
	return Rect2(48, 146 + k * 38, 150, 32) if not sub else Rect2(48, 131 + k * 27, 168, 25)


func _labels() -> Array:
	return ["第一章　山道", "第二章　慶典之夜", "第三章　騎士與遺物", "第四章　灰鷹的誓言", "第五章　呼嘯高原"] if sub else ["從頭開始", "繼續遊戲", "選擇章節"]


## 回傳章節 id；空字串＝繼續遊戲
func pick() -> String:
	while true:
		var e: Dictionary = await G.inp
		var h := -1
		var n := _labels().size()
		if e.has("pos"):
			for k in n:
				if _rect(k).has_point(e.pos) and (sub or k != 1 or has):
					h = k
		if e.k == "hover" and h >= 0:
			i = h
		elif e.k == "dir":
			var s := 1 if e.dir.x + e.dir.y > 0 else n - 1
			i = (i + s) % n
			if not sub and i == 1 and not has:
				i = (i + s) % n
			G.sfx("cursor")
		elif e.k == "back" and sub:
			sub = false
			i = 2
			G.sfx("cancel")
		elif e.k == "ok" and (not e.mouse or h >= 0):
			if e.mouse:
				i = h
			G.sfx("ok")
			if sub:
				return "ch%d" % (i + 1)
			if i < 2:
				return ["ch1", ""][i]
			sub = true
			i = 0
	return ""


func _paint_hd(c: Node2D) -> void:
	c.draw_texture_rect_region(G.tex("battle_bg/forest_base"), Rect2(0, 20, 640, 320), Rect2(0, 100, 1000, 500), Color(0.86, 0.68, 0.60))
	for k in 12:  # 天色由上往下，分階不用漸層
		c.draw_rect(Rect2(0, 16 + k * 10, 512, 10), Color(0.30, 0.10, 0.12, 0.42 * (1 - k / 12.0)))
	for n in [["gray", Vector2(560, 336)], ["neo", Vector2(378, 338)], ["lorn", Vector2(474, 350)]]:
		var a: Array = art[n[0]]
		c.draw_texture_rect(G.tex("ui/shadow_ally"), Rect2(n[1] - Vector2(112, 26), Vector2(224, 30)), false)
		c.draw_texture_rect(a[0], Rect2(n[1] - a[1], a[0].get_size() / 3), false, Color(1.0, 0.90, 0.84))


## 選中的按鈕慢慢放大縮小，斜光掃過；其餘安靜待著
func _scale(k: int) -> float:
	return 1.02 + 0.035 * (0.5 - 0.5 * cos(sel_t * 4.8)) if k == i else 1.0


func _paint_bt() -> void:
	for k in _labels().size():
		var on: bool = sub or k != 1 or has
		var r := _rect(k)
		var z := _scale(k)
		bt.draw_set_transform(r.get_center() * (1 - z), 0, Vector2(z, z))
		var q := r.grow_individual(8, 1, 8, 1)
		if k == i:
			G.box(bt, "k_glow", q.grow(9), Vector2(30, 30))
		G.box(bt, "k_btn_on" if k == i else "k_btn" if on else "k_btn_off", q, Vector2(16, 12))
		for e in [q.position.x + 6.5, q.end.x - 6.5]:  # 兩端的寶石另外畫，按鈕拉高也不會變形
			bt.draw_texture(G.tex("ui/k_gem" if on else "ui/k_gem_off"), Vector2(e, q.get_center().y) - Vector2(6.5, 6.5))
		if k == i:
			G.shine(bt, Rect2(q.position + Vector2(16, 3), q.size - Vector2(32, 6)), fmod(sel_t, 2.4) / 0.7, 0.26)
	bt.draw_set_transform(Vector2.ZERO)


func _paint() -> void:
	c.draw_rect(Rect2(0, 0, 512, 16), Color8(8, 7, 10))
	c.draw_rect(Rect2(0, 270, 512, 18), Color8(8, 7, 10))
	c.draw_texture(G.tex("ui/logo"), Vector2(20, 36))
	G.text(c, Vector2(28, 112), "第一～五章試玩版", 16, G.DIM)
	for k in _labels().size():
		var r := _rect(k)
		var on: bool = sub or k != 1 or has
		var z := _scale(k)
		c.draw_set_transform(r.get_center() * (1 - z), 0, Vector2(z, z))
		G.text(c, r.position + Vector2(0, r.size.y / 2 - 8), _labels()[k], 16, G.PAPER if on else Color8(96, 90, 88), HORIZONTAL_ALIGNMENT_CENTER, r.size.x)
	c.draw_set_transform(Vector2.ZERO)
	G.text(c, Vector2(0, 273), "點選行動　拖曳看地圖　右鍵／Esc 換人或取消　按住確定快轉", 11, G.DIM, HORIZONTAL_ALIGNMENT_CENTER, 512)
	if fade > 0:
		c.draw_rect(Rect2(0, 0, 512, 288), Color(0, 0, 0, fade))
