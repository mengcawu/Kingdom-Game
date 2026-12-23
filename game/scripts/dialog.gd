extends Node2D
## 對話框與過場字卡。視窗從說話者的格子展開；說話者在畫面上半就放上面，否則放下面。

const SPEED := 28.0  # 每秒字數

var win := Rect2()
var name_s := ""
var body: PackedStringArray = []
var shown := 0.0
var total := 0
var por: Texture2D
var _pic: Node2D
var phase := 0  # 0 關 1 展開中 2 顯示中 3 字卡
var skip := false  # 本段劇情略過
var top := false
var _t := 0.0
var _tick := 0
var card_a := 0.0
var card_tex: Texture2D
var card_s: PackedStringArray = []
var black := 0.0  # 整個畫面的黑幕
var skippable := false


func _ready() -> void:
	_pic = G.hd_layer(self, func(c):
		if phase == 2 and por:
			c.draw_texture_rect(por, Rect2(_por_pos(), Vector2(96, 96)), false))


func _por_pos() -> Vector2:
	return win.position + Vector2(10, 4 if top else -4)


func _process(delta: float) -> void:
	_t += delta
	if phase == 2 and shown < total:
		shown = minf(shown + SPEED * delta, total)
		if int(shown / 2) != _tick:
			_tick = int(shown / 2)
			G.sfx("text")
	queue_redraw()
	_pic.queue_redraw()


func _wrap(s: String, cols: int) -> PackedStringArray:
	var out: PackedStringArray = []
	for line in s.split("\n"):
		var cur := ""
		for ch in line:
			if cur.length() >= cols and not ch in "，。！？、」…：；":
				out.append(cur)
				cur = ""
			cur += ch
		out.append(cur)
	return out


## who：DB 或頭像 id；顯示名稱另給時用 label。origin：說話者在畫面上的位置（沒有就填負值）
func say(who: String, s: String, label: String, origin := Vector2(-1, -1)) -> void:
	if skip or G.turbo:
		return
	por = G.tex("portraits/" + who) if ResourceLoader.exists("res://assets/portraits/%s.webp" % who) else null
	name_s = label
	body = _wrap(s, 28 if por else 34)
	total = s.replace("\n", "").length()
	shown = 0
	top = origin.y >= 0 and origin.y > 224
	var full := Rect2(12, 12 if top else 254, 616, 94)
	if phase == 0:
		phase = 1
		var from := Rect2((origin if origin.y >= 0 else full.get_center()) - Vector2(8, 8), Vector2(16, 16))
		var tw := create_tween()
		tw.tween_method(func(v): win = Rect2(from.position.lerp(full.position, v).round(), from.size.lerp(full.size, v).round()), 0.0, 1.0, 0.13)
		await tw.finished
	win = full
	phase = 2
	while true:
		var e: Dictionary = await G.inp
		if e.k == "ok" and e.mouse and _skip_rect().has_point(e.pos) or e.k == "back":
			if skippable:
				skip = true
				break
			elif e.k == "back":
				continue
		if e.k == "ok":
			if shown < total:
				shown = total
			else:
				break
	G.sfx("cursor")
	if skip:
		close()


func close() -> void:
	phase = 0


func _skip_rect() -> Rect2:
	return Rect2(556, 334, 72, 20) if top else Rect2(556, 6, 72, 20)


func fade(to: float, t := 0.4) -> void:
	if G.turbo:
		black = to
		return
	var tw := create_tween()
	tw.tween_property(self, "black", to, t)
	await tw.finished


## 黑底字卡：圖或文字，停一下自動往下
func card(lines: PackedStringArray, tex: Texture2D = null, hold := 1.8) -> void:
	if skip or G.turbo:
		return
	close()
	card_s = lines
	card_tex = tex
	phase = 3
	var tw := create_tween()
	tw.tween_property(self, "card_a", 1.0, 0.45)
	tw.tween_interval(hold)
	tw.tween_property(self, "card_a", 0.0, 0.4)
	await tw.finished
	phase = 0


func _draw() -> void:
	if black > 0:
		draw_rect(Rect2(0, 0, 640, 360), Color(0.02, 0.018, 0.03, black))
	if phase == 3:
		draw_set_transform(Vector2.ZERO)
		var y := 170 - card_s.size() * 13
		if card_tex:
			draw_texture(card_tex, Vector2((640 - card_tex.get_width()) / 2, y - 40), Color(1, 1, 1, card_a))
			y += 24
		for s in card_s:
			draw_string(G.f16, Vector2(0, y + 16), s, HORIZONTAL_ALIGNMENT_CENTER, 640, 16, Color(G.PAPER, card_a))
			y += 26
		return
	if phase == 0:
		return
	G.panel(self, win)
	if phase == 1:
		return
	var x := win.position.x + 16
	if por:
		G.panel(self, Rect2(_por_pos() - Vector2(3, 3), Vector2(102, 102)))
		x += 112
	if name_s != "":
		var w := G.width(name_s, 16) + 20
		var np := Vector2(x - 6, win.position.y - 13)
		if top:
			np.y = win.end.y - 11
		G.panel(self, Rect2(np, Vector2(w, 24)), Color8(58, 40, 26))
		G.text(self, np + Vector2(10, 4), name_s, 16, G.GOLD)
	var left := int(shown)
	var yy := win.position.y + (18 if not top else 12)
	for l in body:
		if left <= 0:
			break
		G.text(self, Vector2(x, yy), l.left(left), 16)
		left -= l.length()
		yy += 23
	if shown >= total and fmod(_t, 0.7) < 0.42:
		var q := win.end - Vector2(20, 15)
		for i in 5:
			draw_rect(Rect2(q.x + i, q.y + i, 9 - i * 2, 1), G.GOLD)
	if skippable:
		var r := _skip_rect()
		draw_rect(r, Color(0.05, 0.045, 0.06, 0.6))
		G.text(self, r.position + Vector2(0, 4), "略過 >>", 11, G.DIM, HORIZONTAL_ALIGNMENT_CENTER, r.size.x)
