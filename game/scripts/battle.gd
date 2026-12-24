extends CanvasLayer
## 戰鬥畫面：依 assets/battle/battle.json 的關鍵格與時間表演出一個回合。流程與 tools/battle_sim.py 相同。
## 圖檔是高清：人物存 3 倍、底圖與影子存 2 倍，座標一律用 640×360。

const LIGHT := Color8(255, 251, 224)
const AMBER := Color8(244, 176, 56)
const ALLY_POS := Vector2(478, 345)
const ENEMY_POS := Vector2(142, 292)

const Vfx := preload("res://scripts/vfx.gd")
const SPELL := {"mage": "flame", "friar": "holy", "serene": "lance", "fio": "wind"}  # 誰用哪一種攻擊法術

static var info: Dictionary = {}

var shots: Array = []  # {ms, st:{key:{f,o,red}}, fx, dark, only, bg, hp:{key:hp}, snd}
var hp := {}
var who := {}  # 0 我方 1 敵方 → 顯示資料
var bg := "field"
var back := Sprite2D.new()
var sh := {}
var spr := {}
var fx := Node2D.new()
var pan := Node2D.new()
var glow_b := Node2D.new()  # 疊加發光：人物後面
var glow_f := Node2D.new()  # 疊加發光：人物前面
var shade := Node2D.new()  # 施法時壓暗場景
var evs: Array = []  # {t0, ms, f, back} 法術光影，照時間軸逐格重畫
var tone: Array = []  # {t0, ms, dark, shake}
var mirror := false  # 治療：兩個人都是我方，輪流站在同一個位置
var top := Node2D.new()
var cur := {}
var _i := 0
var _t := 0.0
var _on := false
signal done


static func spell(u) -> String:
	return SPELL.get(u.id, SPELL.get(u.art, "wind"))


## 有沒有戰鬥圖；沒有的人改在地圖上演（mapfx.gd）
func can(u) -> bool:
	return info.has(u.art)


func _ready() -> void:
	layer = 20
	visible = false
	scale = Vector2(0.8, 0.8)  # 內部座標 640×360 → 畫面 512×288
	if info.is_empty():
		info = JSON.parse_string(FileAccess.get_file_as_string("res://assets/battle/battle.json"))
	var base := ColorRect.new()  # 震動時邊緣露出來的底
	base.color = Color.BLACK
	base.position = Vector2(-20, -20)
	base.size = Vector2(680, 400)
	base.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(base)
	back.centered = false
	back.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	add_child(back)
	var code := Shader.new()
	code.code = "shader_type canvas_item; uniform bool red=false; void fragment(){ vec4 c=texture(TEXTURE,UV); if(red) c.rgb=vec3(0.667,0.055,0.04); COLOR=c; }"
	for k in [1, 0]:
		sh[k] = Sprite2D.new()
		sh[k].texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
		sh[k].scale = Vector2(0.5, 0.5)
		sh[k].texture = G.tex("ui/shadow_%s" % ["ally", "enemy"][k])
		add_child(sh[k])
	add_child(shade)
	shade.draw.connect(_draw_shade)
	var add := CanvasItemMaterial.new()
	add.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	for g in [glow_b, glow_f]:
		g.material = add
		g.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
		g.draw.connect(_draw_glow.bind(g))
	add_child(glow_b)
	pan.scale = Vector2(1.25, 1.25)
	pan.draw.connect(_draw_panels)
	for k in [1, 0]:
		spr[k] = Sprite2D.new()
		spr[k].centered = false
		spr[k].texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
		spr[k].scale = Vector2.ONE / 3
		spr[k].material = ShaderMaterial.new()
		spr[k].material.shader = code
		add_child(spr[k])
	add_child(glow_f)
	add_child(pan)
	add_child(fx)
	fx.draw.connect(func(): if cur.get("fx"): cur.fx.call(fx))
	add_child(top)
	top.draw.connect(func(): if cur.get("dark", 0.0) > 0: top.draw_rect(Rect2(0, 0, 640, 360), Color(0.015, 0.012, 0.02, cur.dark)))


func _process(delta: float) -> void:
	if not _on:
		return
	_t += delta * 1000.0
	while _on and _t >= shots[_i].ms:
		_t -= shots[_i].ms
		_i += 1
		if _i >= shots.size():
			_on = false
			done.emit()
			return
		_show(shots[_i])
	if evs or tone:
		var k := 0.0
		for e in tone:
			if _now() >= e.t0 and _now() < e.t0 + e.ms:
				k = maxf(k, e.shake)
		offset = Vector2(randf_range(-k, k), randf_range(-k, k)).round()
		shade.queue_redraw()
		glow_b.queue_redraw()
		glow_f.queue_redraw()


func _now() -> float:
	return shots[_i].at + _t


## 從時間軸上的 t0 起，畫 ms 毫秒的光影
func _ev(t0: float, ms: float, f: Callable, behind := false) -> void:
	evs.append({"t0": t0, "ms": ms, "f": f, "back": behind})


func _tone(t0: float, ms: float, dark: float, shake := 0.0) -> void:
	tone.append({"t0": t0, "ms": ms, "dark": dark, "shake": shake})


func _draw_glow(c: Node2D) -> void:
	if not _on:
		return
	for e in evs:
		var t: float = _now() - e.t0
		if e.back == (c == glow_b) and t >= 0 and t < e.ms:
			e.f.call(c, t, t / e.ms)


func _draw_shade() -> void:
	if not _on:
		return
	var k := 0.0
	for e in tone:
		var t: float = _now() - e.t0
		if t >= 0 and t < e.ms:
			k = maxf(k, e.dark * minf(1, minf(t, e.ms - t) / 140.0))
	if k > 0:
		shade.draw_rect(Rect2(-20, -20, 680, 400), Color(0.02, 0.01, 0.05, k))



func _show(s: Dictionary) -> void:
	cur = s
	var solo = s.get("only", -1)
	back.region_enabled = s.has("blur")
	back.scale = Vector2.ONE if s.has("blur") else Vector2(0.5, 0.5)
	if s.has("blur"):
		back.texture = G.tex("battle_bg/%s_blur" % bg)
		back.region_rect = Rect2(s.blur, 0, 640, 360)
	else:
		back.texture = G.tex("battle_bg/%s_%s" % [bg, "base" if solo == 1 and not mirror else "ped"])
	for k in [0, 1]:
		var on: bool = not s.has("blur") and (solo == -1 or solo == k)
		spr[k].visible = on
		sh[k].visible = on
		if not on:
			continue
		var st: Dictionary = s.st.get(k, {})
		var o: Vector2 = st.get("o", Vector2.ZERO)
		var u: Dictionary = who[k]
		spr[k].texture = u.frames[st.get("f", 0)]
		spr[k].position = u.org + o
		spr[k].material.set_shader_parameter("red", st.get("red", false))
		sh[k].position = (Vector2(478, 328) if k == 0 or mirror else Vector2(142, 282)) + o
		sh[k].texture = G.tex("ui/shadow_%s" % ("ally" if k == 0 or mirror else "enemy"))
	if s.has("snd"):
		G.sfx(s.snd)
	pan.queue_redraw()
	fx.queue_redraw()
	top.queue_redraw()


func _draw_panels() -> void:
	if cur.has("blur"):
		return
	for k in [0, 1]:
		var solo = cur.get("only", -1)
		if solo != -1 and solo != k:
			continue
		var p := Vector2(310, 0) if k == 0 or mirror else Vector2(4, 243)
		var u: Dictionary = who[k]
		var h: int = cur.hp[k]
		G.panel(pan, Rect2(p, Vector2(198, 44)))
		G.text(pan, p + Vector2(10, 7), u.name)
		G.text(pan, p + Vector2(150, 7), "LV·%02d" % u.lv, 11, G.LAB)
		G.text(pan, p + Vector2(10, 24), "HP", 11, G.LAB)
		G.bar(pan, Rect2(p + Vector2(30, 27), Vector2(122, 7)), h, u.max)
		G.text(pan, p + Vector2(160, 24), "%03d" % h, 11, G.PAPER if h == u.max else G.GREEN)


# ---- 組回合 ----
## a, t：單位；blows：[{side(出手方), dmg, hit, crit, hp:{0,1}(這擊後)}]；bgname：場景
func play(ally, enemy, blows: Array, bgname: String, hp0: Dictionary) -> void:
	if G.turbo:
		return
	bg = bgname
	shots = []
	evs = []
	tone = []
	hp = hp0.duplicate()
	mirror = false
	for k in [0, 1]:
		_load(k, [ally, enemy][k], [ALLY_POS, ENEMY_POS][k])
	var first: int = blows[0].side
	var solo := first if who[first].j.kind == "bow" else -1
	_shot({}, 70, {"dark": 0.65, "only": solo})
	_shot({}, 60, {"dark": 0.3, "only": solo})
	for b in blows:
		if who[b.side].j.kind == "bow":
			_bow(b)
		else:
			_melee(b)
	var last: Dictionary = blows[-1]
	solo = 1 - last.side if who[last.side].j.kind == "bow" else -1
	_shot({}, 370, {"only": solo})
	_shot({}, 60, {"dark": 0.3, "only": solo})
	_shot({}, 70, {"dark": 0.65, "only": solo})
	await _run()


## 治療：施法的人先演出，換到受傷的同伴身上落下光柱、補回體力
func play_heal(u, t, v: int, bgname: String) -> void:
	if G.turbo:
		return
	bg = bgname
	shots = []
	evs = []
	tone = []
	mirror = true
	hp = {0: u.hp, 1: t.hp}
	_load(0, u, ALLY_POS)
	_load(1, t, ALLY_POS)
	var j: Dictionary = who[0].j
	var col := _cols(j)
	var p := _pt(0, j.a)
	_shot({}, 70, {"dark": 0.65, "only": 0})
	_shot({}, 60, {"dark": 0.3, "only": 0})
	for i in j.pre.size():
		if i == 2:
			_ev(_end(), j.pre[2][1] + j.pre[3][1] + 60, func(c, ms, n): Vfx.charge(c, p, 9, ms, n, col))
		_shot({0: {"f": int(j.pre[i][0])}}, j.pre[i][1], {"only": 0})
	_shot({0: {"f": j.hit}}, 160, {"only": 0, "snd": "magic"})
	_shot({0: {"f": j.hold}}, 160, {"only": 0})
	var at := Vector2(478, 336)
	var g := [Color8(255, 255, 255), Color8(190, 255, 214), Color8(64, 190, 140)]
	var t0 := _end()
	_tone(t0, 1300, 0.35)
	_ev(t0, 1250, func(c, ms, n): Vfx.circle(c, at, 92, ms, n, g, 1), true)
	_ev(t0 + 140, 760, func(c, ms, n): Vfx.pillar(c, at, 34, ms, n, g, false), true)
	_ev(t0 + 140, 760, func(c, ms, n): Vfx.pillar(c, at, 34, ms, n, g, true))
	_ev(t0 + 200, 1050, func(c, ms, n): Vfx.bless(c, at, ms, n, g, false), true)
	_ev(t0 + 200, 1050, func(c, ms, n): Vfx.bless(c, at, ms, n, g, true))
	_shot({}, 420, {"only": 1})
	hp = {0: u.hp, 1: t.hp + v}
	_shot({}, 880, {"only": 1, "snd": "heal", "fx": func(c): G.text(c, Vector2(448, 92), "+%d" % v, 32, G.GREEN)})
	_shot({}, 60, {"dark": 0.3, "only": 1})
	_shot({}, 70, {"dark": 0.65, "only": 1})
	await _run()


func _load(k: int, u, at: Vector2) -> void:
	var j: Dictionary = info[u.art]
	var fr: Array = []
	while ResourceLoader.exists("res://assets/battle/%s/%d.webp" % [u.art, fr.size()]):
		fr.append(G.tex("battle/%s/%d" % [u.art, fr.size()]))
	who[k] = {"spell": spell(u), "name": u.uname, "lv": u.lv, "max": u.hp_max, "frames": fr, "j": j, "org": at - Vector2(j.foot[0], j.foot[1])}


func _run() -> void:
	_i = 0
	_t = 0.0
	_show(shots[0])
	visible = true
	_on = true
	await done
	visible = false
	offset = Vector2.ZERO


func _shot(st: Dictionary, ms: float, ex := {}) -> void:
	var s := {"st": st, "ms": ms, "hp": hp.duplicate()}
	s.merge(ex)
	s.at = _end()
	shots.append(s)


func _end() -> float:
	return shots[-1].at + shots[-1].ms if shots else 0.0


func _cols(j: Dictionary) -> Array:
	return j.colors.map(func(c): return Color8(c[0], c[1], c[2]))


func _pt(k: int, p) -> Vector2:
	return who[k].org + Vector2(p[0], p[1])


func _hit(b: Dictionary, h: int, hold: int, ao: Vector2, fx1, fx2, solo := -1, post := 290) -> void:
	var a: int = b.side
	var t := 1 - a
	var sg := 1.0 if t == 0 else -1.0
	var mk := func(o: Vector2, red: bool, f: int) -> Dictionary:
		var d := {t: {"o": o, "red": red}}
		if solo == -1:
			d[a] = {"f": f, "o": ao}
		return d
	if not b.hit:  # 落空：往旁邊閃開再回位，不變紅、不扣血
		for q in [[Vector2(30, -4), 60, fx1], [Vector2(38, -5), 50, fx2], [Vector2(38, -5), 160, null], [Vector2(22, -3), 60, null], [Vector2(8, -1), 50, null]]:
			_shot(mk.call(q[0] * Vector2(sg, 1), false, h if q[1] < 100 else hold), q[1], {"fx": _with_miss(q[2], t), "only": solo})
		shots[-5].snd = "miss"
		_shot(mk.call(Vector2.ZERO, false, hold), post, {"fx": _with_miss(null, t), "only": solo})
		return
	if b.crit:  # 會心：命中前全白一格
		_shot(mk.call(Vector2.ZERO, false, h), 50, {"fx": func(c): c.draw_rect(Rect2(0, 0, 640, 360), Color(1, 1, 1)), "only": solo, "snd": "crit"})
	hp = b.hp.duplicate()
	var k := [Vector2(44, 16), Vector2(34, 12), Vector2(22, 8), Vector2(10, 3)]
	var m := sg * (1.25 if b.crit else 1.0)
	_shot(mk.call(k[0] * m, true, h), 60, {"fx": fx1, "only": solo, "snd": "hit"})
	_shot(mk.call(k[0] * m, false, h), 50, {"fx": fx2, "only": solo})
	_shot(mk.call(k[1] * m, false, h), 60, {"only": solo})
	_shot(mk.call(k[2] * m, false, h), 60, {"only": solo})
	_shot(mk.call(k[3] * m, false, hold), 50, {"only": solo})
	_shot(mk.call(Vector2.ZERO, false, hold), post, {"only": solo})


func _with_miss(f, t: int) -> Callable:
	var p := Vector2(452, 116) if t == 0 else Vector2(112, 66)
	return func(c):
		if f:
			f.call(c)
		G.text(c, p, "落空", 16, G.PAPER)


func _melee(b: Dictionary) -> void:
	var a: int = b.side
	var j: Dictionary = who[a].j
	var h: int = j.hit
	var hold: int = j.hold
	var sg := -1.0 if a == 0 else 1.0
	if j.kind == "magic":
		_magic(b, j, a)
		return
	if j.kind == "bolt":
		_bolt(b, j, a)
		return
	for p in j.pre:
		_shot({a: {"f": int(p[0])}}, p[1])
	var e := _pt(a, j.b)
	if j.kind == "thrust":
		var o: Vector2 = Vector2(j.o[0], j.o[1]) if j.has("o") else Vector2(16, 12) * sg
		var tip := e + o
		var goal := Vector2(470, 235) if a == 1 else Vector2(150, 194)
		_shot({a: {"f": h, "o": o}}, 50, {"fx": func(c): thrust(c, tip, goal, 0), "snd": "swing"})
		_hit(b, h, hold, o, func(c): thrust(c, tip, goal, 1), func(c): thrust(c, tip, goal, 2))
		return
	var o := Vector2.ZERO
	if j.kind == "dash":
		o = Vector2(-172, -48)  # 匕首短，要縱身貼到對手面前
		_shot({a: {"f": 2, "o": o * 0.3 + Vector2(0, -10)}}, 45)
		_shot({a: {"f": 3, "o": o * 0.7 + Vector2(0, -12)}}, 45)
	var s := _pt(a, j.a) + o
	e += o
	_shot({a: {"f": h, "o": o}}, 50, {"fx": func(c): fan(c, 0, 0.62, s, e, a == 0), "snd": "swing"})
	_hit(b, h, hold, o, func(c): fan(c, 0.12, 1, s, e, a == 0), func(c): fan(c, 0.6, 1, s, e, a == 0))
	if j.kind == "dash":  # 跳回原位
		_shot({a: {"f": 0, "o": o * 0.6 + Vector2(0, -12)}}, 45)
		_shot({a: {"f": 0, "o": o * 0.25 + Vector2(0, -8)}}, 45)


## 法術：手上聚光 → 對手腳下張開法陣 → 落下。三種：flame 紫焰、holy 聖光柱、lance 光槍
func _magic(b: Dictionary, j: Dictionary, a: int) -> void:
	var col := _cols(j)
	var p := _pt(a, j.a)
	var at := Vector2(478, 336) if a == 1 else Vector2(142, 286)
	var body := at - Vector2(0, 98)
	_tone(_end() + 160, 1750, 0.5)
	for i in j.pre.size():
		if i == 2:
			_ev(_end(), j.pre[2][1] + j.pre[3][1] + 90, func(c, ms, n): Vfx.charge(c, p, 10, ms, n, col))
		_shot({a: {"f": int(j.pre[i][0])}}, j.pre[i][1])
	var t0 := _end()
	_ev(t0, 200, func(c, _ms, n): Vfx.burst(c, p, 30, 1, n, col))
	_ev(t0, 1150, func(c, ms, n): Vfx.circle(c, at, 96, ms, n, col, SPELL.values().find(who[a].spell) % 3), true)
	_shot({a: {"f": j.hit}}, 280, {"snd": "magic"})
	var t1 := _end()
	match who[a].spell:
		"flame":
			_ev(t1, 720, func(c, ms, n): Vfx.flame(c, at, 78, ms, n, col, false), true)
			_ev(t1, 720, func(c, ms, n): Vfx.flame(c, at, 78, ms, n, col, true))
			_shot({a: {"f": j.hit}}, 150, {"snd": "fire"})
		"wind":
			_ev(t1, 860, func(c, ms, n): Vfx.wind(c, at, 74, ms, n, col, false), true)
			_ev(t1, 860, func(c, ms, n): Vfx.wind(c, at, 74, ms, n, col, true))
			_shot({a: {"f": j.hit}}, 340, {"snd": "wind"})
		"holy":
			for i in 3:  # 三道細光先落，再收成一道
				var q := at + Vector2([-62, 58, 0][i], [6, -6, 4][i])
				_ev(t1 + i * 70, 260, func(c, ms, n): Vfx.pillar(c, q, 9, ms, n, col, true))
			_shot({a: {"f": j.hit}}, 220, {"snd": "holy"})
			_ev(_end() - 40, 640, func(c, ms, n): Vfx.pillar(c, at, 48, ms, n, col, false), true)
			_ev(_end() - 40, 640, func(c, ms, n): Vfx.pillar(c, at, 48, ms, n, col, true))
		"lance":
			for i in 5:
				var q := at + Vector2([-58, 50, -20, 72, 4][i], [4, 10, -10, -6, 6][i])
				_ev(t1 + i * 70, 420, func(c, _ms, n): Vfx.lance(c, q, n, col))
			_shot({a: {"f": j.hit}}, 380, {"snd": "holy"})
			_ev(_end() - 30, 460, func(c, ms, n): Vfx.pillar(c, at, 40, ms, n, col, false), true)
			_ev(_end() - 30, 460, func(c, ms, n): Vfx.pillar(c, at, 40, ms, n, col, true))
	var t2 := _end()
	_ev(t2, 380, func(c, _ms, n): Vfx.ring(c, at, 170, n, col), true)
	if b.hit:
		_ev(t2, 260, func(c, _ms, n): Vfx.burst(c, body, 62, 3, n, col))
		_tone(t2, 170, 0, 3)
	_hit(b, j.hit, j.hold, Vector2.ZERO, null, null, -1, 480)


## 雷擊：掌心聚電 → 推掌，一道粗閃電貫穿對手 → 天雷連落三道 → 身上殘電
func _bolt(b: Dictionary, j: Dictionary, a: int) -> void:
	var col := _cols(j)
	var p := _pt(a, j.a)
	var q := _pt(a, j.b)
	var at := Vector2(478, 336) if a == 1 else Vector2(142, 286)
	var goal := Vector2(474, 232) if a == 1 else Vector2(146, 190)
	_tone(_end(), 2950, 0.62)
	for i in j.pre.size() - 1:
		_shot({a: {"f": int(j.pre[i][0])}}, j.pre[i][1])
	var t0 := _end()
	_ev(t0, 780, func(c, ms, n): Vfx.charge(c, p, 15, ms, n, col, true))
	_ev(t0 + 200, 2300, func(c, ms, n): Vfx.circle(c, at, 104, ms, n, col, 2), true)
	_shot({a: {"f": int(j.pre[-1][0])}}, 780, {"snd": "charge"})
	var t1 := _end()
	_ev(t1, 60, func(c, _ms, _n): c.draw_rect(Rect2(-20, -20, 680, 400), Color(0.62, 0.45, 1, 0.5)))
	_ev(t1, 640, func(c, ms, n): Vfx.charge(c, q, 9, ms, 1 - n * 0.8, col, true))
	_ev(t1, 300, func(c, _ms, n): Vfx.burst(c, q, 46, 5, n, col))
	var reach := func(c, ms, n):  # 前 45 毫秒伸過去，之後每 45 毫秒換一條路徑、明暗跳動
		var f := int(ms / 45)
		var k: float = 1.0 if n < 0.6 else (1 - n) / 0.4
		Vfx.bolt(c, q, q.lerp(goal, 0.55) if f == 0 else goal, 60 + f, 11.0 if f % 3 else 14.0, k * [1.0, 0.75, 1.0, 0.6][f % 4], col, 7)
		if f > 0:
			Vfx.burst(c, goal, 52, f, 0.15 + 0.5 * n, col)
	_ev(t1, 560, reach)
	_tone(t1, 520, 0, 2)
	_shot({a: {"f": j.hit}}, 420, {"snd": "bolt"})
	for i in 3:
		var g := at + Vector2([-46, 52, 0][i], [2, -4, 4][i])
		var t := t1 + 340 + i * 130.0
		_ev(t, 260 if i < 2 else 420, func(c, ms, n): Vfx.sky(c, g, 20 + i, ms, n, 9.0 if i < 2 else 17.0, col))
		_ev(t, 45, func(c, _ms, _n): c.draw_rect(Rect2(-20, -20, 680, 400), Color(0.55, 0.42, 1, 0.22 if i < 2 else 0.5)))
	_shot({a: {"f": j.hit}}, 180, {"snd": "bolt"})
	var t2 := _end()
	_ev(t2, 460, func(c, _ms, n): Vfx.ring(c, at, 230, n, col), true)
	_tone(t2, 260, 0, 5)
	if b.hit:
		_ev(t2, 340, func(c, _ms, n): Vfx.burst(c, goal, 96, 7, n, col))
		_ev(t2 + 60, 820, func(c, ms, n): Vfx.residue(c, goal, ms, n, col))
	_hit(b, j.hit, j.hold, Vector2.ZERO, null, null, -1, 620)


func _bow(b: Dictionary) -> void:
	var a: int = b.side
	var t := 1 - a
	var j: Dictionary = who[a].j
	var h: int = j.hit
	var hold: int = j.hold
	var sg := -1.0 if a == 0 else 1.0
	var an := deg_to_rad(189 if a == 0 else 9)
	var p := _pt(a, j.b)
	var w := Vector2.from_angle(an)
	for q in j.pre:
		_shot({a: {"f": int(q[0])}}, q[1], {"only": a})
	for i in 3:
		var r: float = [30, 130, 250][i]
		_shot({a: {"f": h if i < 2 else hold}}, 50, {"only": a, "fx": func(c): arrow(c, p + w * r, an)})
	shots[-3].snd = "arrow"
	_shot({a: {"f": hold}}, 120, {"only": a})
	for i in 5:  # 第二鏡：鏡頭快速橫移，背景拉成橫線
		var x: float = [80, 300, 560, 840, 1120][i]
		var q := Vector2(320 + sg * (30 - i * 6), 180 - (4 - i) * sg * 2)
		_shot({}, 50, {"blur": 1200 - x if a == 0 else x, "fx": func(c): arrow(c, q, an, 58)})
	var goal := Vector2(478, 235) if t == 0 else Vector2(142, 190)
	for r in [260.0, 140.0, 40.0]:
		_shot({}, 50, {"only": t, "fx": func(c): arrow(c, goal - w * r, an)})
	if b.hit:
		var k := Vector2(44, 16) * sg
		_hit(b, h, hold, Vector2.ZERO, func(c): arrow(c, goal + k, an), func(c): arrow(c, goal + k, an), t, 420)
	else:
		_hit(b, h, hold, Vector2.ZERO, func(c): arrow(c, goal + w * 110, an), null, t, 420)


# ---- 光影（全部單色色塊，不用透明） ----
static func tri(c: CanvasItem, a: Vector2, b: Vector2, d: Vector2, col: Color) -> void:
	c.draw_primitive(PackedVector2Array([a, b, d]), PackedColorArray([col, col, col]), PackedVector2Array())


static func bez(a: Vector2, m: Vector2, b: Vector2, t: float) -> Vector2:
	return a * (1 - t) * (1 - t) + m * 2 * t * (1 - t) + b * t * t


static func fan(c: CanvasItem, t0: float, t1: float, a: Vector2, b: Vector2, ally: bool) -> void:
	var l := a.distance_to(b)
	var s := -1.0 if ally else 1.0
	var n := Vector2(b.y - a.y, a.x - b.x) / l * s
	if n.y > 0 or (n.x * s < 0 and n.y > -0.2):
		n = -n
	var m := (a + b) / 2
	var o := m + n * l * 0.95
	var i := m + n * l * 0.35
	for q in [[o, i, AMBER], [o.lerp(i, 0.05), i.lerp(o, 0.06), LIGHT]]:
		var pp := Vector2.ZERO
		var pq := Vector2.ZERO
		for k in 49:
			var u := k / 48.0
			var f := 0.75 * pow(sin(PI * pow(u, 1.25)), 1.1) if k > 0 and k < 48 else 0.0
			var t := t0 + (t1 - t0) * u
			var p := bez(a, q[0], b, t)
			var r := p.lerp(bez(a, q[1], b, t), f)
			if k > 0:
				tri(c, pp, p, pq, q[2])
				tri(c, p, r, pq, q[2])
			pp = p
			pq = r


static func thrust(c: CanvasItem, tip: Vector2, goal: Vector2, ph: int) -> void:
	var l := tip.distance_to(goal)
	var u := (goal - tip) / l
	var v := Vector2(-u.y, u.x)
	var a: float = [-46.0, -10.0, l * 0.45][ph]
	var b: float = [l * 0.6, l + 34, l + 34][ph]
	var m := b - (b - a) * 0.35
	for q in [[12.0, AMBER], [7.0, LIGHT]]:
		var w: float = q[0] * (0.5 if ph == 2 else 1.0)
		tri(c, tip + u * a, tip + u * m - v * w, tip + u * m + v * w, q[1])
		tri(c, tip + u * b, tip + u * m - v * w, tip + u * m + v * w, q[1])
	if ph == 1:
		for k in 8:
			var d := Vector2.from_angle(k * PI / 4)
			var s := Vector2(-d.y, d.x) * 4
			tri(c, goal + d * (32 if k % 2 == 0 else 18), goal + s, goal - s, LIGHT)


static func arrow(c: CanvasItem, p: Vector2, ang: float, l := 44.0) -> void:
	var u := Vector2.from_angle(ang)
	var v := Vector2(-u.y, u.x)
	c.draw_line(p - u * 4, p - u * l, Color8(24, 14, 10), 4)
	c.draw_line(p - u * 4, p - u * l, Color8(150, 98, 56), 2)
	tri(c, p + u * 6, p - u * 9 + v * 6, p - u * 9 - v * 6, Color8(20, 18, 24))
	tri(c, p + u * 4, p - u * 7 + v * 4, p - u * 7 - v * 4, Color8(222, 224, 232))
	for h in [-3, 3]:
		c.draw_line(p - u * (l - 10), p - u * (l + 3) + v * h, Color8(236, 230, 214), 2)
