extends Node2D
## 戰棋介面：格子資訊、單位狀態、十字指令、傷害預測、訊息。

const OFF := [Vector2(0, -54), Vector2(-60, 0), Vector2(60, 0), Vector2(0, 54)]  # 上 左 右 下
const DIRI := {Vector2i.UP: 0, Vector2i.LEFT: 1, Vector2i.RIGHT: 2, Vector2i.DOWN: 3}

var stage
var hide_all := false
var hint := ""
var forecast := {}
var menu: Array = []
var menu_c := Vector2.ZERO
var menu_i := 0
var list: Array = []
var list_i := 0
var msg := ""
var ban := {}
var goal_lines: Array = []
var lv := {}
var pops: Array = []
var stat = null  # 狀態畫面正在看的人
var _hd: Node2D


func _ready() -> void:
	_hd = G.hd_layer(self, _paint_hd)


func _process(delta: float) -> void:
	for p in pops:
		p.t += delta
	pops = pops.filter(func(p): return p.t < 0.9)
	queue_redraw()
	_hd.queue_redraw()


func pop(p: Vector2, s: String, c: Color) -> void:
	if not G.turbo:
		pops.append({"p": p, "s": s, "c": c, "t": 0.0})


# ---- 選單 ----
func _menu_rect(i: int) -> Rect2:
	return Rect2(menu_c + OFF[i] - Vector2(24, 24), Vector2(48, 48))


func cross(c: Vector2, items: Array, def := 0) -> int:
	menu_c = c.clamp(Vector2(90, 84), Vector2(550, 248))
	menu = items
	menu_i = def
	var got := -1
	while true:
		var e: Dictionary = await G.inp
		var hov := -1
		if e.has("pos"):
			for i in 4:
				if not items[i].is_empty() and _menu_rect(i).has_point(e.pos):
					hov = i
		if e.k == "hover" and hov >= 0 and hov != menu_i:
			menu_i = hov
			G.sfx("cursor")
		elif e.k == "dir":
			if not items[DIRI[e.dir]].is_empty():
				menu_i = DIRI[e.dir]
				G.sfx("cursor")
		elif e.k == "back" or e.k == "ok" and e.mouse and hov < 0:
			G.sfx("cancel")
			break
		elif e.k == "ok":
			if e.mouse:
				menu_i = hov
			if items[menu_i].on:
				got = menu_i
				G.sfx("ok")
				break
			G.sfx("cancel")
	menu = []
	return got


func _list_rect(i: int) -> Rect2:
	return Rect2(210, 96 + i * 34, 220, 32)


func choose(items: Array) -> int:
	list = items
	list_i = 0
	var got := -1
	while true:
		var e: Dictionary = await G.inp
		var hov := -1
		if e.has("pos"):
			for i in items.size():
				if _list_rect(i).has_point(e.pos):
					hov = i
		if e.k == "hover" and hov >= 0:
			list_i = hov
		elif e.k == "dir":
			list_i = posmod(list_i + e.dir.y, items.size())
			G.sfx("cursor")
		elif e.k == "back" or e.k == "ok" and e.mouse and hov < 0:
			G.sfx("cancel")
			break
		elif e.k == "ok":
			got = hov if e.mouse else list_i
			G.sfx("ok")
			break
	list = []
	return got


func toast(s: String) -> void:
	msg = s
	await G.wait(0.95)
	msg = ""


func levelup(u, d: Dictionary) -> void:
	if G.turbo:
		return
	lv = {"u": u, "d": d}
	await G.wait(0.4)
	await _any()
	lv = {}


func goal(lines: Array) -> void:
	if G.turbo:
		return
	goal_lines = lines
	await G.wait(0.2)
	await _any()
	G.sfx("ok")
	goal_lines = []


func _any() -> void:
	while true:
		var e: Dictionary = await G.inp
		if e.k in ["ok", "back"]:
			return


func banner(s: String, side: int) -> void:
	if G.turbo:
		return
	ban = {"s": s, "side": side, "v": 0.0}
	var tw := create_tween()
	tw.tween_method(func(v): ban.v = v, 0.0, 1.0, 0.28).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC)
	tw.tween_interval(0.75)
	tw.tween_method(func(v): ban.v = v, 1.0, 2.0, 0.22).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_CUBIC)
	await tw.finished
	ban = {}


# ---- 繪製 ----
func forecast_rect() -> Rect2:
	return Rect2(150, 6, 340, 96) if forecast and stage.screen(forecast.t.cell).y > 150 else Rect2(150, 258, 340, 96)


func _draw() -> void:
	if hide_all:
		return
	if stat:
		_draw_status()
		return
	if stage.show_cursor and menu.is_empty() and list.is_empty() and forecast.is_empty() and goal_lines.is_empty() and msg == "":
		_draw_info()
	if not forecast.is_empty():
		_draw_forecast()
	for i in menu.size():
		if menu[i].is_empty():
			continue
		var r := _menu_rect(i)
		var sel := i == menu_i
		G.panel(self, r, Color8(84, 52, 26) if sel else G.INK)
		draw_texture(G.tex("ui/ic_%s" % menu[i].ic), r.position + Vector2(8, 8), Color.WHITE if menu[i].on else Color(0.42, 0.36, 0.38))
		if sel:
			draw_rect(r.grow(1), G.GOLD, false, 1)
	if not menu.is_empty():  # 選中的指令名稱
		var s: String = menu[menu_i].s
		var w := G.width(s, 16) + 16
		var p := (menu_c + Vector2(-w / 2, 82)).round()
		G.panel(self, Rect2(p, Vector2(w, 24)), Color8(58, 40, 26))
		G.text(self, p + Vector2(8, 4), s, 16, G.GOLD if menu[menu_i].on else G.DIM)
	if not list.is_empty():
		G.panel(self, Rect2(200, 66, 240, 38 + list.size() * 34 + 26))
		G.text(self, Vector2(212, 74), "道具", 16, G.GOLD)
		for i in list.size():
			var r := _list_rect(i)
			if i == list_i:
				draw_rect(r, Color8(84, 52, 26))
			draw_texture(G.tex("ui/ic_%s" % DB.ITEM[list[i]].ic), r.position)
			G.text(self, r.position + Vector2(42, 8), DB.ITEM[list[i]].name, 16)
		G.text(self, Vector2(204, 104 + list.size() * 34), DB.ITEM[list[list_i]].desc, 11, G.DIM, HORIZONTAL_ALIGNMENT_CENTER, 232)
	if msg != "":
		var w := G.width(msg, 16) + 32
		var r := Rect2((640 - w) / 2, 300, w, 34)
		G.panel(self, r)
		G.text(self, r.position + Vector2(16, 9), msg, 16)
	for p in pops:
		var q: Vector2 = p.p + Vector2(-20, -40 - 18 * minf(p.t * 3, 1))
		G.text(self, q, p.s, 16, p.c, HORIZONTAL_ALIGNMENT_CENTER, 40)
	if not goal_lines.is_empty():
		G.panel(self, Rect2(150, 90, 340, 60 + goal_lines.size() * 26))
		G.text(self, Vector2(150, 102), "任務目標", 16, G.GOLD, HORIZONTAL_ALIGNMENT_CENTER, 340)
		for i in goal_lines.size():
			G.text(self, Vector2(180, 132 + i * 26), goal_lines[i], 16)
	if not lv.is_empty():
		_draw_lv()
	if not ban.is_empty():
		_draw_banner()
	if hint != "" and forecast.is_empty() and list.is_empty() and ban.is_empty() and msg == "":
		var w := G.width(hint, 11) + 24
		var r := Rect2((640 - w) / 2, 4, w, 21)
		draw_rect(r, Color(0.06, 0.05, 0.07, 0.86))
		draw_rect(r, G.BRONZE, false, 1)
		G.text(self, r.position + Vector2(12, 5), hint, 11, G.GOLD)


func _draw_info() -> void:
	var c: Vector2i = stage.cursor
	if not stage.inside(c):
		return
	var p: Vector2 = stage.screen(c)
	var right := p.x < 330
	var t: Array = stage.terrain(c)
	var r := Rect2(480 if right else 6, 318, 154, 36)  # 右下或左下：地形
	G.panel(self, r)
	G.text(self, r.position + Vector2(10, 7), t[0])
	if t[1] >= 0:
		G.text(self, r.position + Vector2(10, 20), "攻%+d%% 防%+d%% 閃%+d 步%d" % [roundi(t[2] * 100), roundi(t[3] * 100), t[4], t[1]], 11, G.DIM)
	var u = stage.unit_at(c)
	if u:
		_draw_unit(u, Vector2(432 if right else 6, 268))


func _draw_unit(u, p: Vector2) -> void:  # 只放名字、等級、體力；其餘看「狀態」
	G.panel(self, Rect2(p, Vector2(202, 46)))
	G.text(self, p + Vector2(10, 7), u.uname, 16, name_col(u))
	G.text(self, p + Vector2(18 + G.width(u.uname, 16), 11), DB.CHAR[u.id].cls, 11, G.DIM)
	G.text(self, p + Vector2(156, 11), "LV %d" % u.lv, 11)
	G.text(self, p + Vector2(10, 28), "HP", 11, G.DIM)
	G.bar(self, Rect2(p + Vector2(30, 31), Vector2(106, 6)), u.hp, u.hp_max)
	G.text(self, p + Vector2(144, 28), "%d/%d" % [u.hp, u.hp_max])


func name_col(u) -> Color:
	return Color8(160, 200, 240) if u.side == 0 else Color8(240, 150, 120)


# ---- 狀態畫面 ----
func status(u, group: Array) -> void:
	if G.turbo:
		return
	var i := maxi(0, group.find(u))
	while true:
		stat = group[i]
		var e: Dictionary = await G.inp
		if e.k == "dir" and group.size() > 1:
			i = posmod(i + (1 if e.dir.x + e.dir.y > 0 else -1), group.size())
			G.sfx("cursor")
		elif e.k in ["ok", "back"]:
			break
	G.sfx("cancel")
	stat = null


func _draw_status() -> void:
	var u = stat
	var d: Dictionary = DB.CHAR[u.id]
	draw_rect(Rect2(0, 0, 640, 360), Color(0.02, 0.02, 0.03, 0.55))
	G.panel(self, Rect2(60, 26, 150, 150))  # 左上：頭像；沒有頭像的小兵放大地圖上的樣子（都畫在高清層）
	G.panel(self, Rect2(214, 26, 366, 150))
	G.text(self, Vector2(228, 38), u.uname, 16, name_col(u))
	G.text(self, Vector2(236 + G.width(u.uname, 16), 38), d.cls, 16, G.DIM)
	G.text(self, Vector2(508, 38), "LV %d" % u.lv, 16, G.GOLD)
	G.text(self, Vector2(228, 64), "體力", 16, G.DIM)
	G.bar(self, Rect2(272, 68, 200, 8), u.hp, u.hp_max)
	G.text(self, Vector2(488, 64), "%d / %d" % [u.hp, u.hp_max], 16)
	if u.side == 0:
		G.text(self, Vector2(228, 86), "經驗", 16, G.DIM)
		G.bar(self, Rect2(272, 90, 200, 8), u.xp, 100, Color8(48, 44, 52))
		G.text(self, Vector2(488, 86), "%d / 100" % u.xp, 16)
	draw_rect(Rect2(228, 110, 338, 1), G.BRONZE_D)
	var n := [["攻擊", u.ap], ["防禦", u.dp], ["移動", u.mv], ["命中", u.hit + u.dx], ["閃避", u.dx], ["射程", "%d～%d" % u.rng if u.rng[1] > 1 else "1"]]
	for i in 6:
		var p := Vector2(228 + i % 3 * 116, 120 + i / 3 * 25)
		G.text(self, p, n[i][0], 16, G.DIM)
		G.text(self, p + Vector2(46, 0), str(n[i][1]), 16)
	G.panel(self, Rect2(60, 180, 520, 142))
	G.text(self, Vector2(76, 190), "兵器與道具", 16, G.GOLD)
	var rows: Array = [[d.ic, d.wpn, "隔一格也能攻擊" if u.rng == [1, 2] else "只能遠射，不能貼身" if u.rng[0] > 1 else "近戰"]]
	for it in u.items:
		rows.append([DB.ITEM[it].ic, DB.ITEM[it].name, "體力 +%d" % DB.ITEM[it].heal])
	for i in mini(rows.size(), 6):
		var p := Vector2(74 + i % 2 * 252, 212 + i / 2 * 35)
		draw_rect(Rect2(p, Vector2(34, 34)), G.BRONZE_D)
		draw_rect(Rect2(p + Vector2(1, 1), Vector2(32, 32)), Color8(64, 40, 28))
		draw_texture(G.tex("ui/ic_%s" % rows[i][0]), p + Vector2(1, 1))
		G.text(self, p + Vector2(42, 3), rows[i][1], 16)
		G.text(self, p + Vector2(42, 21), rows[i][2], 11, G.DIM)
	G.text(self, Vector2(0, 330), "方向鍵看其他人　　確定或 Esc 關閉", 11, G.GOLD, HORIZONTAL_ALIGNMENT_CENTER, 640)


func _paint_hd(c: Node2D) -> void:
	if hide_all:
		return
	var u = stat if stat else lv.get("u")
	if u == null:
		return
	var r := Rect2(63, 29, 144, 144) if stat else Rect2(182, 118, 96, 96)
	if ResourceLoader.exists("res://assets/portraits/%s.webp" % u.id):
		c.draw_texture_rect(G.tex("portraits/" + u.id), r, false)
	else:
		c.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		c.draw_texture_rect(u.sprite.sprite_frames.get_frame_texture("down", int(Time.get_ticks_msec() / 280.0) % 4), Rect2(75, 41, 120, 120), false)
		return
	c.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR


func _draw_forecast() -> void:
	var r := forecast_rect()
	G.panel(self, r)
	var a = forecast.a
	var t = forecast.t
	var d: int = stage.dist(a.cell, t.cell)
	for q in [[a, t, 0], [t, a, 172]]:
		var u = q[0]
		var p: Vector2 = r.position + Vector2(12 + q[2], 8)
		G.text(self, p, u.uname, 16, Color8(160, 200, 240) if u.side == 0 else Color8(240, 150, 120))
		G.text(self, p + Vector2(98, 4), "HP %d" % u.hp, 11)
		G.bar(self, Rect2(p + Vector2(0, 21), Vector2(144, 5)), u.hp, u.hp_max)
		if q[2] and not DB.in_range(t, d):
			G.text(self, p + Vector2(0, 36), "無法反擊", 16, G.GREEN)
			continue
		var m := DB.damage(u, q[1], stage.terrain(u.cell), stage.terrain(q[1].cell))
		var kill: bool = m[0] >= q[1].hp
		G.text(self, p + Vector2(0, 38), "反擊" if q[2] else "攻擊", 11, G.DIM)
		G.text(self, p + Vector2(30, 33), "%d～%d" % m if m[0] != m[1] else str(m[0]), 16, G.GOLD if kill else G.PAPER)
		G.text(self, p + Vector2(90, 38), "命中 %d%%" % DB.hit_rate(u, q[1], stage.terrain(q[1].cell)), 11)
	draw_rect(Rect2(r.position + Vector2(169, 10), Vector2(1, 54)), G.BRONZE_D)
	G.text(self, r.position + Vector2(0, 76), "再點一次目標，或按確定鍵攻擊", 11, G.GOLD, HORIZONTAL_ALIGNMENT_CENTER, 340)


func _draw_lv() -> void:
	var u = lv.u
	G.panel(self, Rect2(170, 84, 300, 164))
	G.panel(self, Rect2(179, 115, 102, 102))
	G.text(self, Vector2(170, 94), "%s　升到 LV %d" % [u.uname, u.lv], 16, G.GOLD, HORIZONTAL_ALIGNMENT_CENTER, 300)
	var i := 0
	for k in [["體力", "hp", u.hp_max], ["攻擊", "ap", u.ap], ["防禦", "dp", u.dp], ["速度", "dx", u.dx]]:
		var y := 122 + i * 24
		G.text(self, Vector2(296, y), k[0], 16, G.DIM)
		G.text(self, Vector2(350, y), str(k[2]), 16)
		G.text(self, Vector2(396, y), "+%d" % lv.d[k[1]], 16, G.GREEN)
		i += 1


func _draw_banner() -> void:
	var v: float = ban.v
	var a := v if v < 1 else 2 - v
	draw_rect(Rect2(0, 0, 640, 360), Color(0.02, 0.02, 0.04, 0.35 * a))
	var h := roundf(52 * a)
	draw_rect(Rect2(0, 180 - h / 2, 640, h), Color8(22, 30, 52) if ban.side == 0 else Color8(56, 18, 16))
	for y in [180 - h / 2, 180 + h / 2 - 1]:
		draw_rect(Rect2(0, y, 640, 1), G.BRONZE)
	var s: String = ban.s
	var w := G.width(s, 16) * 2
	var o := (1 - v) * 420 if v < 1 else 0.0
	var half: int = s.length() / 2
	draw_set_transform(Vector2.ZERO, 0, Vector2(2, 2))
	if v <= 1:
		var x := (640 - w) / 4
		G.text(self, Vector2(x - o / 2, 82), s.left(half), 16, G.PAPER)
		G.text(self, Vector2(x + G.width(s.left(half), 16) + o / 2, 82), s.substr(half), 16, G.PAPER)
	draw_set_transform(Vector2.ZERO)
