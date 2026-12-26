extends CanvasLayer
## 片頭動畫與標題畫面。片頭任意鍵可略過；最後 3.4 秒已經是選單畫面，標題和按鈕在音樂的最後一擊浮出來

const Town := preload("res://scripts/town.gd")
const FILM_END := 25.375  # 片頭裡切到選單畫面的時間

var c := Node2D.new()
var vid := VideoStreamPlayer.new()
var started := false  # 片頭真的開始放了
var film := false  # 開遊戲時先放片頭
var ui := 0.0  # 標題與按鈕浮現的程度
var flash := 0.0
var i := 0
var sub := false  # 正在選章節或記錄
var slots: Array = []  # 選了「讀取進度」時：自動記錄加四個手動記錄
var has := false
var fade := 1.0
var t := 0.0
var bt := Node2D.new()  # 按鈕底
var sel_t := 0.0
var _last := ""


func _ready() -> void:
	layer = 5
	G.fast_ok = false
	vid.expand = true
	vid.size = Vector2(512, 288)
	vid.mouse_filter = Control.MOUSE_FILTER_IGNORE
	vid.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	add_child(vid)
	G.crisp(bt)
	bt.draw.connect(_paint_bt)
	add_child(bt)
	add_child(c)
	c.draw.connect(_paint)
	i = 1 if has else 0
	if film:
		fade = 1.0
		if OS.has_feature("web"):  # 網頁：遊戲在「開始」按鈕後面就已經在跑，等玩家按了才放片頭
			var w = JavaScriptBridge.get_interface("window")
			while w and w.greyhawk_go == null:
				await get_tree().process_frame
		t = 0.0
		fade = 1.0
		started = true
		vid.stream = load("res://assets/video/intro.ogv")
		vid.finished.connect(_menu)
		vid.play()
		G.film_music(true)  # 音樂和影片分開：和配樂走同一條路，網頁版比較穩
	else:
		ui = 1.0
		_menu()


## 換成選單循環畫面；片頭放完或被略過時呼叫
func _menu() -> void:
	if vid.finished.is_connected(_menu):
		vid.finished.disconnect(_menu)
	film = false
	vid.stop()
	vid.stream = load("res://assets/video/menu.ogv")
	vid.loop = true
	vid.play()
	G.film_music(false)
	G.bgm("oath")


func _skip() -> void:
	fade = 1.0
	ui = 1.0
	_menu()


func _process(d: float) -> void:
	t += d
	fade = maxf(0, fade - d * (1.6 if not film else 4.0))
	flash = maxf(0, flash - d * 2.2)
	if film and started and vid.stream_position >= FILM_END and ui == 0.0:
		flash = 0.9
		ui = 0.01
	if ui > 0:
		ui = minf(1.0, ui + d * 2.0)
	var now := str(sub) + str(i)
	sel_t = sel_t + d if now == _last else 0.0
	_last = now
	c.queue_redraw()
	bt.queue_redraw()


func _rect(k: int) -> Rect2:
	return Rect2(28, 180 + k * 30, 144, 26) if not sub else Rect2(28, 134 + k * 27, 168 if slots.is_empty() else 236, 25)


func _labels() -> Array:
	if sub and not slots.is_empty():
		return slots.map(func(d): return "%s　%s %s" % [d.s, d.x, d.get("r", "")])
	return ["第一章　山道", "第二章　慶典之夜", "第三章　騎士與遺物", "第四章　灰鷹的誓言", "第五章　呼嘯高原"] if sub else ["開始遊戲", "讀取進度", "選擇章節"]


## 回傳章節 id，或要讀的記錄編號（"0" 是自動記錄，"1"～"4" 是旅店裡存的）
func pick() -> String:
	while true:
		var e: Dictionary = await G.inp
		if ui < 0.5:  # 片頭播放中：確定、取消都是略過
			if film and started and ui == 0.0 and e.k in ["ok", "back"]:
				_skip()
			continue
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
			i = 2 if slots.is_empty() else 1
			G.sfx("cancel")
		elif e.k == "ok" and (not e.mouse or h >= 0):
			if e.mouse:
				i = h
			G.sfx("ok")
			if sub and not slots.is_empty():
				if slots[i].on:
					return str(slots[i].n)
				continue
			if sub:
				return "ch%d" % (i + 1)
			if i == 0:
				return "ch1"
			sub = true
			slots = Town.slot_rows(true) if i == 1 else []
			i = 0
	return ""


## 選中的按鈕慢慢放大縮小，斜光掃過；其餘安靜待著
func _scale(k: int) -> float:
	return 1.02 + 0.035 * (0.5 - 0.5 * cos(sel_t * 4.8)) if k == i else 1.0


func _paint_bt() -> void:
	bt.modulate.a = ui
	for k in _labels().size():
		var on: bool = slots[k].on if sub and not slots.is_empty() else sub or k != 1 or has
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
	if ui > 0:
		_paint_ui()
	if film and started and ui == 0.0 and t > 1.0 and t < 4.0:
		G.text(c, Vector2(0, 270), "按確定鍵或點一下可以略過", 11, Color(G.DIM, minf(1, minf(t - 1, 4 - t) * 2) * 0.7), HORIZONTAL_ALIGNMENT_RIGHT, 502)
	if flash > 0:
		c.draw_rect(Rect2(0, 0, 512, 288), Color(1, 0.97, 0.90, flash * flash))
	if fade > 0:
		c.draw_rect(Rect2(0, 0, 512, 288), Color(0, 0, 0, fade))


func _paint_ui() -> void:
	var o := Color(1, 1, 1, ui)
	c.draw_texture(G.tex("ui/logo"), Vector2(16, 10 - roundf((1 - ease(ui, 0.3)) * 10)), o)
	G.text(c, Vector2(24, 78), "第一～五章試玩版", 11, Color(G.PAPER, ui))
	for k in 6:
		c.draw_rect(Rect2(0, 270 + k * 3, 512, 3), Color(0.03, 0.025, 0.05, ui * (0.16 + 0.09 * k)))
	for k in _labels().size():
		var r := _rect(k)
		var on: bool = slots[k].on if sub and not slots.is_empty() else sub or k != 1 or has
		var z := _scale(k)
		c.draw_set_transform(r.get_center() * (1 - z), 0, Vector2(z, z))
		G.text(c, r.position + Vector2(0, r.size.y / 2 - 8), _labels()[k], 16, Color(G.PAPER if on else Color8(96, 90, 88), ui), HORIZONTAL_ALIGNMENT_CENTER, r.size.x)
	c.draw_set_transform(Vector2.ZERO)
	G.text(c, Vector2(0, 273), "點選行動　拖曳看地圖　右鍵／Esc 換人或取消　按住確定快轉", 11, Color(G.DIM, ui), HORIZONTAL_ALIGNMENT_CENTER, 512)
