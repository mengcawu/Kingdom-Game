extends Node2D
## 對話與過場字卡。大張去背立繪站在右側、不加框，下方是整條半透明文字帶，名字置中。

const SPEED := 28.0  # 每秒字數

const BAND := 196.0  # 文字帶上緣
var rise := 0.0  # 文字帶升起的程度
var slide := 1.0
var bust: Texture2D
var _who := ""
var _left := false  # 說話的人在畫面右側（地圖邊緣推不過去）時，立繪改放左邊，才不會擋住本人
var name_s := ""
var body: PackedStringArray = []
var shown := 0.0
var total := 0
var _pic: Node2D
var phase := 0  # 0 關 1 展開中 2 顯示中 3 字卡
var skip := false  # 本段劇情略過
var _t := 0.0
var _tick := 0
var card_a := 0.0
var card_tex: Texture2D
var card_s: PackedStringArray = []
var black := 0.0  # 整個畫面的黑幕
var skippable := false


func _ready() -> void:
	_pic = G.hd_layer(self, _paint_bust)
	_pic.show_behind_parent = true  # 立繪在文字帶後面、地圖前面


## 立繪靠右，圖的底邊貼齊對話框上緣；換人說話時從右邊滑入。沒有頭像的人不放圖
func _paint_bust(c: Node2D) -> void:
	if phase != 2 or bust == null:
		return
	var z := bust.get_size() / 3.5
	var d := (1.0 - ease(slide, 0.3)) * 46.0
	var at := Vector2(-d if _left else 512 - z.x + d, BAND - z.y)
	c.draw_texture_rect(bust, Rect2(at, z), false, Color(1, 1, 1, clampf(slide * 1.6, 0, 1)))


func _process(delta: float) -> void:
	_t += delta
	slide = minf(1.0, slide + delta * 4.5)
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


## who：立繪或單位 id；顯示名稱另給時用 label
func say(who: String, s: String, label: String, origin := Vector2(-1, -1)) -> void:
	if skip or G.turbo:
		return
	bust = G.tex("busts/" + who) if ResourceLoader.exists("res://assets/busts/%s.webp" % who) else null
	if who != _who:
		slide = 0.0
	_who = who
	_left = origin.x > 300
	name_s = label
	body = _wrap(s, 29)
	total = s.replace("\n", "").length()
	shown = 0
	if phase == 0:
		phase = 1
		var tw := create_tween()
		tw.tween_property(self, "rise", 1.0, 0.14)
		await tw.finished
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
	rise = 0.0
	_who = ""


func _skip_rect() -> Rect2:
	return Rect2(6, 6, 60, 20)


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
		draw_rect(Rect2(0, 0, 512, 288), Color(0.02, 0.018, 0.03, black))
	if phase == 3:
		if black < 1.0:  # 地圖還在的時候：中間鋪一條暗帶，字才讀得清楚
			var top := 72.0 if card_tex == null else minf(72, 126 - card_s.size() * 13 - card_tex.get_height())  # 有圖時暗帶加高，把圖整個包進去
			draw_rect(Rect2(0, top, 512, 204 - top), Color(0.03, 0.025, 0.05, 0.88 * card_a))
			for y in [top, 203]:
				draw_rect(Rect2(0, y, 512, 1), Color(G.BRONZE, card_a))
		draw_set_transform(Vector2.ZERO)
		var y := 136 - card_s.size() * 13
		if card_tex:
			draw_texture(card_tex, Vector2((512 - card_tex.get_width()) / 2, y + 2 - card_tex.get_height()), Color(1, 1, 1, card_a))
			y += 24
		for s in card_s:
			draw_string(G.f16, Vector2(0, y + 16), s, HORIZONTAL_ALIGNMENT_CENTER, 512, 16, Color(G.PAPER, card_a))
			y += 26
		return
	if phase == 0:
		return
	var y0 := roundf(lerpf(288, BAND, rise))
	for k in 22:  # 名字那一條：中間濃、兩端淡
		for q in 16:
			var a := 0.90 - absf(q - 7.5) / 7.5 * 0.42
			draw_rect(Rect2(q * 32, y0 + k, 32, 1), Color(0.16, 0.07, 0.13, a))
	draw_rect(Rect2(0, y0 + 22, 512, 70), Color(0.045, 0.04, 0.065, 0.86))
	draw_texture_rect(G.tex("ui/k_tile"), Rect2(0, y0 + 22, 512, 70), true)
	for l in [[y0, G.BRONZE_D], [y0 + 1, G.BRONZE], [y0 + 21, Color(0, 0, 0, 0.5)], [y0 + 22, G.BRONZE], [y0 + 23, G.BRONZE_D]]:
		draw_rect(Rect2(0, l[0], 512, 1), l[1])
	if phase == 1:
		return
	if name_s != "":
		var nw := G.width(name_s, 16) + 56
		G.box(self, "k_name", Rect2(roundf(256 - nw / 2), y0 - 1, nw, 26), Vector2(16, 6))
		G.text(self, Vector2(0, y0 + 4), name_s, 16, G.GOLD, HORIZONTAL_ALIGNMENT_CENTER, 512)
	var left := int(shown)
	var yy := y0 + 29
	for l in body:
		if left <= 0:
			break
		G.text(self, Vector2(22, yy), l.left(left), 16)
		left -= l.length()
		yy += 20
	if shown >= total:  # 往下的小箭頭，上下輕輕浮動
		var o := roundf(1.5 + 1.5 * sin(_t * 6.0))
		for i in 6:
			draw_rect(Rect2(490 + i, 272 + i + o, 13 - i * 2, 1), Color8(20, 12, 10))
		for i in 5:
			draw_rect(Rect2(492 + i, 272 + i + o, 9 - i * 2, 1), [Color8(255, 246, 206), G.GOLD, G.GOLD, G.BRONZE, G.BRONZE][i])
	if skippable:
		var r := _skip_rect()
		G.box(self, "k_slim", r, Vector2(5, 5), Color(1, 1, 1, 0.7))
		draw_rect(r.grow(-3), Color(0.05, 0.045, 0.06, 0.6))
		G.text(self, r.position + Vector2(0, 4), "略過 >>", 11, G.DIM, HORIZONTAL_ALIGNMENT_CENTER, r.size.x)
