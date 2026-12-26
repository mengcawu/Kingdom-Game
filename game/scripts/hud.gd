extends Node2D
## 戰棋介面：格子資訊、單位狀態、十字指令、傷害預測、訊息。

const OFF := [Vector2(0, -54), Vector2(-60, 0), Vector2(60, 0), Vector2(0, 54), Vector2(60, -54)]  # 上 左 右 下 右上
const DIRI := {Vector2i.UP: 0, Vector2i.LEFT: 1, Vector2i.RIGHT: 2, Vector2i.DOWN: 3}

const MOSAIC := "shader_type canvas_item; uniform float px = 1.0; uniform float k = 0.0;
void fragment() { vec2 v = vec2(512.0, 288.0); vec2 uv = (floor((UV - 0.5) * v / px) + 0.5) * px / v + 0.5; vec3 c = texture(TEXTURE, clamp(uv, 0.001, 0.999)).rgb; c = mix(c, floor(c * 7.0 + 0.5) / 7.0 * vec3(0.60, 0.70, 0.92), k); COLOR = vec4(c, 1.0); }"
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
var ph := {}  # 回合字：side、t、turn、sub
var qa := {}  # 詢問：who、s、i、t
var rew := {}  # 得到經驗：u、e、gold、t
var live := false  # 任務面板下方要不要列回合與人數
var mosaic := TextureRect.new()  # 回合交替那一瞬間的畫面
var goal_lines: Array = []
var lv := {}
var pops: Array = []
var stat = null  # 狀態畫面正在看的人
var _hd: Node2D
var _ic := Node2D.new()  # 會縮放的圖示（邊緣乾淨的像素縮放）
var _top := Node2D.new()  # 蓋在頭像上的框
var menu_t := 0.0  # 選單打開多久
var sel_t := 0.0  # 目前這顆選了多久
var list_t := 0.0
var goal_t := 0.0
var fore_t := 0.0
var ghosts: Array = []  # 按下去的那顆：放大淡出
var _last := -1


func _ready() -> void:
	_hd = G.hd_layer(self, _paint_hd)
	var ml := CanvasLayer.new()  # 回合交替時，把地圖打成馬賽克再收回來
	ml.layer = 8
	add_child(ml)
	var code := Shader.new()  # 要先寫好內容再交給材質，反過來會不生效
	code.code = MOSAIC
	mosaic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	mosaic.size = Vector2(512, 288)
	mosaic.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	mosaic.visible = false
	mosaic.mouse_filter = Control.MOUSE_FILTER_IGNORE
	mosaic.material = ShaderMaterial.new()
	mosaic.material.shader = code
	ml.add_child(mosaic)
	_top.draw.connect(_paint_top)
	add_child(_top)
	G.crisp(_ic)
	_ic.draw.connect(_paint_ic)
	add_child(_ic)


func _process(delta: float) -> void:
	for p in pops:
		p.t += delta
	for q in [ph, qa, rew]:
		if not q.is_empty():
			q.t += delta
	if not ph.is_empty():
		var u := clampf((ph.t - PH_MOS) / (PH_BACK - PH_MOS), 0, 1)
		var m := sin(u * PI)
		mosaic.visible = u > 0 and u < 1 and mosaic.texture != null
		mosaic.material.set_shader_parameter("px", maxf(1.0, roundf(26.0 * m * m)))
		mosaic.material.set_shader_parameter("k", minf(1, m * 1.3))
	pops = pops.filter(func(p): return p.t < 0.9)
	menu_t = menu_t + delta if not menu.is_empty() else 0.0
	list_t = list_t + delta if not list.is_empty() else 0.0
	goal_t = goal_t + delta if not goal_lines.is_empty() else 0.0
	fore_t = fore_t + delta if not forecast.is_empty() else 0.0
	var now := menu_i if not menu.is_empty() else 100 + list_i if not list.is_empty() else -1
	sel_t = sel_t + delta if now == _last else 0.0
	_last = now
	for g in ghosts:
		g.t += delta
	ghosts = ghosts.filter(func(g): return g.t < 0.24)
	queue_redraw()
	_hd.queue_redraw()
	_top.queue_redraw()
	_ic.queue_redraw()


func pop(p: Vector2, s: String, c: Color) -> void:
	if not G.turbo:
		pops.append({"p": p, "s": s, "c": c, "t": 0.0})


# ---- 選單 ----
func _menu_rect(i: int) -> Rect2:
	return Rect2(menu_c + OFF[i] - Vector2(24, 24), Vector2(48, 48))


func cross(c: Vector2, items: Array, def := 0) -> int:
	menu_c = c.clamp(Vector2(90, 84), Vector2(422, 180))
	menu = items
	menu_i = def
	var got := -1
	while true:
		var e: Dictionary = await G.inp
		var hov := -1
		if e.has("pos"):
			for i in items.size():
				if not items[i].is_empty() and _menu_rect(i).has_point(e.pos):
					hov = i
		if e.k == "hover" and hov >= 0 and hov != menu_i:
			menu_i = hov
			G.sfx("cursor")
		elif e.k == "dir":
			var n: int = DIRI[e.dir]
			if items.size() > 4 and (menu_i == 0 and n == 2 or menu_i == 2 and n == 0):  # 上＋右＝右上角的狀態
				n = 4
			if not items[n].is_empty():
				menu_i = n
				G.sfx("cursor")
		elif e.k == "back" or e.k == "ok" and e.mouse and hov < 0:
			G.sfx("cancel")
			break
		elif e.k == "ok":
			if e.mouse:
				menu_i = hov
			if items[menu_i].on:
				got = menu_i
				if not G.turbo:
					ghosts.append({"ic": "ui/m_" + items[menu_i].ic, "c": _menu_rect(menu_i).get_center(), "t": 0.0})
				G.sfx("ok")
				break
			G.sfx("cancel")
	menu = []
	return got


func _list_rect(i: int) -> Rect2:
	return Rect2(56 + i % 2 * 202, 74 + i / 2 * 36, 198, 34)  # 兩欄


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
			list_i = clampi(list_i + e.dir.y * 2 + e.dir.x, 0, items.size() - 1)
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


func goal(lines: Array, now := false) -> void:
	if G.turbo:
		return
	live = now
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


## 回合交替：兩個字從左右滑進來會合 → 地圖打成越來越粗的馬賽克再還原 → 兩個字往左右分開。
## 我方回合再翻出一塊 TURN 牌；sub 是這一章的倒數（再撐幾回合、風向）
const PH_IN := 0.26
const PH_MOS := 0.40
const PH_BACK := 1.55
const PH_OUT := 1.70
const PH_END := 1.95
const PL_END := 1.20


func phase(side: int, turn: int, sub := "") -> void:
	if G.turbo:
		return
	if DisplayServer.get_name() != "headless":
		await RenderingServer.frame_post_draw
		mosaic.texture = ImageTexture.create_from_image(get_viewport().get_texture().get_image())
	ph = {"side": side, "t": 0.0, "turn": turn, "sub": "" if sub == "我方行動" else sub, "snd": false}
	G.sfx("swing")
	while ph.t < PH_END + (PL_END if side == 0 else 0.0):
		await get_tree().process_frame
		if ph.t > PH_IN and not ph.snd:
			ph.snd = true
			G.sfx("hit")
	ph = {}
	mosaic.visible = false


## 是／否。左邊是說話的人，文字一個一個打出來
func ask(who: String, s: String) -> bool:
	if G.turbo:
		return true
	qa = {"who": who, "s": s, "i": 0, "t": 0.0}
	var got := false
	while true:
		var e: Dictionary = await G.inp
		var hov := -1
		if e.has("pos"):
			for i in 2:
				if _ask_rect(i).has_point(e.pos):
					hov = i
		if e.k == "hover" and hov >= 0 or e.k == "dir":
			var k: int = hov if hov >= 0 else 1 - qa.i
			if k != qa.i:
				qa.i = k
				G.sfx("cursor")
		elif e.k == "back" or e.k == "ok" and e.mouse and hov < 0:
			G.sfx("cancel")
			break
		elif e.k == "ok":
			got = (hov if e.mouse else qa.i) == 0
			G.sfx("ok" if got else "cancel")
			break
	qa = {}
	return got


func _ask_rect(i: int) -> Rect2:
	return Rect2(368 + i * 62, 250, 54, 24)


## 得到經驗與賞錢：頭像加一行字
func reward(u, e: int, pay: int) -> void:
	if G.turbo:
		return
	rew = {"u": u, "e": e, "gold": pay, "t": 0.0}
	await G.wait(1.05)
	rew = {}


# ---- 繪製 ----
func forecast_rect() -> Rect2:
	return Rect2(86, 6, 340, 96) if forecast and stage.screen(forecast.t.cell).y > 144 else Rect2(86, 186, 340, 96)


func _draw() -> void:
	if hide_all:
		return
	if stat:
		_draw_status()
		return
	if stage.show_cursor and menu.is_empty() and list.is_empty() and forecast.is_empty() and goal_lines.is_empty() and qa.is_empty() and rew.is_empty() and msg == "":
		_draw_info()
	if not forecast.is_empty():
		_draw_forecast()
	if not menu.is_empty():  # 選中的指令名稱
		var s: String = menu[menu_i].s
		var w := G.width(s, 16) + 16
		var p := (menu_c + Vector2(-w / 2, 82)).round()
		G.box(self, "k_name", Rect2(p - Vector2(12, 1), Vector2(w + 24, 26)), Vector2(16, 6))
		G.text(self, p + Vector2(8, 4), s, 16, G.GOLD if menu[menu_i].on else G.DIM)
	if not list.is_empty():
		var lr := Rect2(46, 44, 420, 40 + ceili(list.size() / 2.0) * 36)
		_open(list_t, lr.get_center())
		G.panel(self, lr)
		draw_rect(Rect2(62, 70, 388, 1), G.BRONZE_D)
		G.text(self, Vector2(60, 52), "道具", 16, G.GOLD)
		for i in list.size():
			var r := _list_rect(i)
			if i == list_i:
				G.glow_row(self, r)
			_draw_item(r.position + Vector2(4 + (2 if i == list_i else 0), 5), DB.ITEM[list[i]].ic if i != list_i or list_t < 0.12 else "", DB.ITEM[list[i]].name, DB.effect(DB.ITEM[list[i]])[0], DB.effect(DB.ITEM[list[i]])[1])
		draw_set_transform(Vector2.ZERO)
	if msg != "":
		var w := G.width(msg, 16) + 32
		var r := Rect2((512 - w) / 2, 236, w, 34)
		G.panel(self, r)
		G.text(self, r.position + Vector2(16, 9), msg, 16)
	for p in pops:
		var q: Vector2 = p.p + Vector2(-20, -40 - 18 * minf(p.t * 3, 1))
		for d in [Vector2(-1, 0), Vector2(1, 0), Vector2(0, -1), Vector2(0, 2)]:
			G.text(self, q + d, p.s, 16, Color(0.05, 0.04, 0.07), HORIZONTAL_ALIGNMENT_CENTER, 40)
		G.text(self, q, p.s, 16, p.c, HORIZONTAL_ALIGNMENT_CENTER, 40)
	if not goal_lines.is_empty():
		var gr := Rect2(86, 60 if not live else 44, 340, (60 if not live else 88) + goal_lines.size() * 26)
		_open(goal_t, gr.get_center())
		G.panel(self, gr)
		var y: float = gr.position.y
		draw_rect(Rect2(116, y + 33, 280, 1), G.BRONZE_D)
		G.text(self, Vector2(86, y + 12), "任務目標" + ("　TURN·%02d" % stage.turn if live else ""), 16, G.GOLD, HORIZONTAL_ALIGNMENT_CENTER, 340)
		for i in goal_lines.size():
			G.text(self, Vector2(116, y + 42 + i * 26), goal_lines[i], 16)
		if live:
			var y1 := y + 46 + goal_lines.size() * 26
			draw_rect(Rect2(116, y1, 280, 1), G.BRONZE_D)
			G.text(self, Vector2(86, y1 + 10), "敵方 %d　　我方 %d　　金幣 %d" % [stage.side(1).size(), stage.side(0).size(), stage.gold], 16, G.LAB, HORIZONTAL_ALIGNMENT_CENTER, 340)
		draw_set_transform(Vector2.ZERO)
	if not lv.is_empty():
		_draw_lv()
	if not rew.is_empty():
		_draw_reward()
	if not qa.is_empty():
		_draw_ask()
	if not ph.is_empty():
		_draw_phase()
	if hint != "" and forecast.is_empty() and list.is_empty() and ph.is_empty() and qa.is_empty() and msg == "":
		var w := G.width(hint, 11) + 24
		var r := Rect2((512 - w) / 2, 4, w, 21)
		G.box(self, "k_name", r.grow_individual(8, 1, 8, 1), Vector2(16, 6), Color(0.62, 0.72, 1.0))
		G.text(self, r.position + Vector2(12, 5), hint, 11, G.GOLD)


## 面板打開：從九成大彈到定位
func _open(t: float, c: Vector2) -> void:
	var k := lerpf(0.86, 1.0, ease(clampf(t / 0.13, 0, 1), 0.35))
	draw_set_transform(c * (1 - k), 0, Vector2(k, k))


func _breath() -> float:
	return 0.5 - 0.5 * cos(sel_t * 5.6)


## 選中的按鈕：慢慢放大縮小、背後金光跟著亮、每隔一會兒一道斜光掃過
func _paint_ic() -> void:
	if hide_all or stat:
		return
	var order := range(menu.size())
	if not menu.is_empty():
		order.erase(menu_i)
		order.append(menu_i)
	for i in order:
		if menu[i].is_empty():
			continue
		var t := clampf((menu_t - i * 0.018) / 0.16, 0, 1)
		var b := 1.0 + 1.9 * pow(t - 1, 3) + 0.9 * pow(t - 1, 2)  # 從中心彈出去，稍微過頭再回來
		var p: Vector2 = menu_c + OFF[i] * b
		var sel: bool = i == menu_i
		var k := lerpf(0.4, 1.0, t)
		if sel:
			k *= 1.04 + 0.09 * _breath()
			var gs := 72.0 * (1.0 + 0.12 * _breath())
			_ic.draw_texture_rect(G.tex("ui/k_glow"), Rect2(p - Vector2(gs, gs) / 2, Vector2(gs, gs)), false, Color(1, 1, 1, (0.45 + 0.5 * _breath()) * t))
		else:
			_ic.draw_rect(Rect2(p - Vector2(19, 19), Vector2(44, 44)), Color(0, 0, 0, 0.30 * t))
		var r := Rect2(p - Vector2(22, 22) * k, Vector2(44, 44) * k)
		_ic.draw_texture_rect(G.tex("ui/m_%s%s" % [menu[i].ic, "" if menu[i].on else "_x"]), r, false, Color(1, 1, 1, t) if sel else Color(0.80, 0.80, 0.86, t))  # 藍＝能用，紅＝不能用
		if sel:
			G.shine(_ic, r.grow(-3 * k), fmod(sel_t, 1.9) / 0.5)
	if not list.is_empty() and list_t >= 0.12:
		var k := 1.04 + 0.10 * _breath()
		var p := _list_rect(list_i).position + Vector2(6 + 14, 5 + 12)
		_ic.draw_texture_rect(G.tex("ui/ic_" + DB.ITEM[list[list_i]].ic), Rect2(p - Vector2(14, 12) * k, Vector2(28, 24) * k), false)
		var bob := 1.5 * sin(Time.get_ticks_msec() / 1000.0 * 6)
		_ic.draw_texture(G.tex("ui/k_arrow"), _list_rect(list_i).position + Vector2(-7 + bob, 10))
	for g in ghosts:
		var q: float = g.t / 0.24
		var k := 1.13 + 0.55 * ease(q, 0.4)
		_ic.draw_texture_rect(G.tex(g.ic), Rect2(g.c - Vector2(22, 22) * k, Vector2(44, 44) * k), false, Color(1.3, 1.2, 1.0, 1 - q))


func _paint_top() -> void:
	if hide_all:
		return
	if stat:
		G.box(_top, "k_panel", Rect2(8, 6, 144, 144), Vector2(14, 14))
	elif not lv.is_empty():
		G.box(_top, "k_panel", Rect2(115, 87, 102, 102), Vector2(14, 14))


func _draw_info() -> void:
	var c: Vector2i = stage.cursor
	if not stage.inside(c):
		return
	var p: Vector2 = stage.screen(c)
	var right := p.x < 264
	var t: Array = stage.terrain(c)
	var r := Rect2(352 if right else 6, 246, 154, 36)  # 右下或左下：地形
	G.panel(self, r)
	G.text(self, r.position + Vector2(10, 7), t[0])
	if t[1] >= 0:
		G.text(self, r.position + Vector2(10, 20), "A%+03d  D%+03d  EV%+03d  MV%d" % [roundi(t[2] * 100), roundi(t[3] * 100), t[4], t[1]], 11, G.LAB)
	var u = stage.unit_at(c)
	if u:
		_draw_unit(u, Vector2(304 if right else 6, 182))


func _draw_unit(u, p: Vector2) -> void:  # 只放名字、等級、體力、魔力；其餘看「狀態」
	G.panel(self, Rect2(p, Vector2(202, 60)))
	G.text(self, p + Vector2(10, 7), u.uname, 16, name_col(u))
	G.text(self, p + Vector2(18 + G.width(u.uname, 16), 11), u.cls, 11, G.DIM)
	G.text(self, p + Vector2(156, 11), "LV·%02d" % u.lv, 11, G.LAB)
	G.hpmp(self, p + Vector2(10, 28), u, 106, u.hp)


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
	draw_rect(Rect2(0, 0, 512, 288), Color(0.02, 0.02, 0.03, 0.55))
	G.panel(self, Rect2(8, 6, 144, 144))  # 左上：頭像；沒有頭像的小兵放大地圖上的樣子（都畫在高清層）
	G.panel(self, Rect2(155, 6, 349, 144))
	G.text(self, Vector2(168, 14), u.uname, 16, name_col(u))
	G.text(self, Vector2(168, 14), u.cls, 16, G.PAPER, HORIZONTAL_ALIGNMENT_RIGHT, 322)
	draw_rect(Rect2(168, 34, 322, 1), G.BRONZE_D)
	var n := [["LV", "%02d" % u.lv], ["EX", "%02d" % u.xp if u.side == 0 else "--"], ["DX", "%03d" % u.dx], ["MV", "%02d" % u.mv],
		["HIT", "%03d" % (u.hit + u.dx)], ["AP", "%03d" % u.ap], ["EV", "%03d" % u.dx], ["DP", "%03d" % u.dp]]
	for i in 8:
		G.stat(self, 194 + i % 2 * 68, 42 + i / 2 * 25, n[i][0], n[i][1])
	for k in [["HP", u.hp, u.hp_max, 42, null], ["MP", u.mp, u.mp_max, 80, G.MPC]]:
		G.stat(self, 344, k[3], k[0], "")
		G.bar(self, Rect2(354, k[3] + 4, 136, 8), k[1], maxi(1, k[2]), Color8(110, 20, 18), k[4])
		G.text(self, Vector2(354, k[3] + 15), "%03d/%03d" % [k[1], k[2]], 16, G.PAPER, HORIZONTAL_ALIGNMENT_RIGHT, 136)
	G.stat(self, 352, 117, "RNG", "%d~%d" % u.rng if u.rng[1] > 1 else "1")
	G.panel(self, Rect2(8, 153, 496, 114))
	_draw_item(Vector2(20, 159), u.wic, u.wpn, "AP", u.wap)  # 左上兵器、左二防具，其餘是道具；先排左欄再排右欄
	_draw_item(Vector2(20, 185), "armor", u.arm, "DP", u.adp)
	for i in mini(u.items.size(), 6):
		var it: Dictionary = DB.ITEM[u.items[i]]
		_draw_item(Vector2(20 + (i + 2) / 4 * 244, 159 + (i + 2) % 4 * 26), it.ic, it.name, DB.effect(it)[0], DB.effect(it)[1])
	G.text(self, Vector2(0, 272), "方向鍵看其他人　　確定或 Esc 關閉", 11, G.GOLD, HORIZONTAL_ALIGNMENT_CENTER, 512)


func _draw_item(p: Vector2, ic: String, s: String, lab: String, v: int) -> void:
	if ic != "":
		draw_texture(G.tex("ui/ic_" + ic), p)
	G.text(self, p + Vector2(36, 5), s, 16)
	G.effect(self, p + Vector2(130, 5), lab, v)


func _paint_hd(c: Node2D) -> void:
	if hide_all:
		return
	if not rew.is_empty():
		_face(c, rew.u.id, Rect2(122, 223, 52, 52))
	if not qa.is_empty():
		_face(c, qa.who, Rect2(10, 202, 76, 76))
	var u = stat if stat else lv.get("u")
	if u == null:
		return
	var r := Rect2(11, 9, 138, 138) if stat else Rect2(118, 90, 96, 96)
	if ResourceLoader.exists("res://assets/portraits/%s.webp" % u.id):
		c.draw_texture_rect(G.tex("portraits/" + u.id), r, false)
	else:
		c.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		c.draw_texture_rect(u.sprite.sprite_frames.get_frame_texture("down", int(Time.get_ticks_msec() / 280.0) % 4), Rect2(20, 18, 120, 120), false)
		return
	c.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR


func _draw_forecast() -> void:
	var r := forecast_rect()
	_open(fore_t, r.get_center())
	G.panel(self, r)
	var a = forecast.a
	var t = forecast.t
	var d: int = stage.dist(a.cell, t.cell)
	for q in [[a, t, 0], [t, a, 172]]:
		var u = q[0]
		var p: Vector2 = r.position + Vector2(12 + q[2], 8)
		G.text(self, p, u.uname, 16, Color8(160, 200, 240) if u.side == 0 else Color8(240, 150, 120))
		G.text(self, p + Vector2(98, 4), "HP·%03d" % u.hp, 11, G.LAB)
		G.bar(self, Rect2(p + Vector2(0, 21), Vector2(144, 5)), u.hp, u.hp_max)
		if q[2] and not DB.in_range(t, d):
			G.text(self, p + Vector2(0, 36), "無法反擊", 16, G.GREEN)
			continue
		var m := DB.damage(u, q[1], stage.terrain(u.cell), stage.terrain(q[1].cell))
		var kill: bool = m[0] >= q[1].hp
		G.text(self, p + Vector2(0, 38), "反擊" if q[2] else "攻擊", 11, G.DIM)
		G.text(self, p + Vector2(30, 33), "%d～%d" % m if m[0] != m[1] else str(m[0]), 16, G.GOLD if kill else G.PAPER)
		G.text(self, p + Vector2(90, 38), "HIT·%d%%" % DB.hit_rate(u, q[1], stage.terrain(q[1].cell), stage.terrain(u.cell)), 11, G.LAB)
	draw_rect(Rect2(r.position + Vector2(169, 10), Vector2(1, 54)), G.BRONZE_D)
	G.text(self, r.position + Vector2(0, 76), "再點一次目標，或按確定鍵攻擊", 11, G.GOLD, HORIZONTAL_ALIGNMENT_CENTER, 340)
	draw_set_transform(Vector2.ZERO)


func _draw_lv() -> void:
	var u = lv.u
	G.panel(self, Rect2(106, 56, 300, 164 if u.mp_max == 0 else 188))
	G.panel(self, Rect2(115, 87, 102, 102))
	G.text(self, Vector2(106, 66), "%s　LV·%02d" % [u.uname, u.lv], 16, G.GOLD, HORIZONTAL_ALIGNMENT_CENTER, 300)
	var i := 0
	for k in [["HP", "hp", u.hp_max], ["AP", "ap", u.ap], ["DP", "dp", u.dp], ["DX", "dx", u.dx]] + ([["MP", "mp", u.mp_max]] if u.mp_max > 0 else []):
		var y := 94 + i * 24
		G.stat(self, 260, y, k[0], "%03d" % k[2])
		G.text(self, Vector2(332, y), "+%d" % lv.d[k[1]], 16, G.GREEN)
		i += 1


func _draw_phase() -> void:
	var t: float = ph.t
	var a := G.tex("ui/ph_player" if ph.side == 0 else "ui/ph_enemy")
	var b := G.tex("ui/ph_phase")
	var wa := a.get_width() / 2.0
	var wb := b.get_width() / 2.0
	var h := a.get_height() / 2.0
	var x := roundf(256 - (wa + 12 + wb) / 2)
	var o := 0.0
	if t < PH_IN:
		o = 1 - ease(t / PH_IN, 0.55)
	elif t > PH_OUT:
		o = ease((t - PH_OUT) / (PH_END - PH_OUT), 1.8)
	if t < PH_END:
		draw_texture_rect(a, Rect2(roundf(x - o * (x + wa + 8)), 118, wa, h), false)
		draw_texture_rect(b, Rect2(roundf(x + wa + 12 + o * (512 - x - wa)), 118, wb, h), false)
		return
	# TURN 牌：一條細線展開 → 上下翻開 → 停一下 → 往下滑走
	t -= PH_END
	var sub: String = ph.sub
	var w := maxf(118, G.width(sub, 16) + 36)
	var full := 28.0 if sub == "" else 48.0
	var kx := clampf(t / 0.12, 0, 1)
	var ky := clampf((t - 0.10) / 0.10, 0.08, 1)
	var dy := 26 * ease(clampf((t - 0.98) / 0.22, 0, 1), 2.0)
	var al := 1 - clampf((t - 1.04) / 0.16, 0, 1)
	var r := Rect2(256 - w * kx / 2, 144 - full * ky / 2 + dy, w * kx, full * ky)
	modulate.a = 1.0
	if al <= 0:
		return
	if ky < 1:
		draw_rect(r.grow(2), Color8(8, 7, 10))
		draw_rect(r, Color8(58, 78, 146))
		draw_rect(Rect2(r.position, Vector2(r.size.x, 1)), G.GOLD)
		return
	draw_set_transform(Vector2.ZERO)
	G.panel(self, r, Color8(26, 34, 74))
	var s := "TURN·%02d" % ph.turn
	G.bold(self, Vector2(256 - G.width(s, 16) / 2, r.position.y + 7), s, G.PAPER)
	if sub != "":
		G.text(self, Vector2(r.position.x, r.position.y + 26), sub, 16, G.GOLD, HORIZONTAL_ALIGNMENT_CENTER, w)


func _face(c: Node2D, id: String, r: Rect2) -> bool:
	if not ResourceLoader.exists("res://assets/portraits/%s.webp" % id):
		return false
	c.draw_texture_rect(G.tex("portraits/" + id), r, false)
	return true


func _draw_reward() -> void:
	var has := ResourceLoader.exists("res://assets/portraits/%s.webp" % rew.u.id)
	G.panel(self, Rect2(116, 218, 280, 62))
	var x := 186 if has else 134
	var s := "得到經驗 %d 點！" % rew.e
	G.text(self, Vector2(x, 228 if rew.gold > 0 else 240), s.left(int(rew.t * 34)), 16)
	if rew.gold > 0:
		s = "得到賞金 %d！" % rew.gold
		G.text(self, Vector2(x, 252), s.left(maxi(0, int(rew.t * 34) - 9)), 16, G.GOLD)


func _draw_ask() -> void:
	G.panel(self, Rect2(4, 196, 504, 88))
	G.text(self, Vector2(100 if ResourceLoader.exists("res://assets/portraits/%s.webp" % qa.who) else 24, 210), qa.s.left(int(qa.t * 30)), 16)
	for i in 2:
		var r := _ask_rect(i)
		G.box(self, "k_btn_on" if i == qa.i else "k_btn", r.grow_individual(6, 1, 6, 1), Vector2(16, 12))
		G.text(self, r.position + Vector2(0, 4), ["是", "否"][i], 16, G.PAPER if i == qa.i else G.DIM, HORIZONTAL_ALIGNMENT_CENTER, r.size.x)
