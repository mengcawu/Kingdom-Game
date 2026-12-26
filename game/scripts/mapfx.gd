extends Node2D
## 直接演在地圖上的攻擊與治療：還沒有戰鬥圖的人（菲歐、守風人、黑衣人）用這一套，其他人用 battle.gd。

const Vfx := preload("res://scripts/vfx.gd")
const Battle := preload("res://scripts/battle.gd")
const Z := 0.40  # 法術光影原本是給戰鬥畫面用的尺寸，縮到地圖上
const COL := {"wind": [Color8(244, 255, 250), Color8(150, 240, 214), Color8(24, 120, 116)], "heal": [Color8(255, 255, 255), Color8(190, 255, 214), Color8(64, 190, 140)]}

var st


class Ev extends Node2D:
	var t := 0.0
	var t0 := 0.0
	var ms := 1.0
	var f: Callable

	func _process(d: float) -> void:
		t += d * 1000.0
		queue_redraw()
		if t > t0 + ms:
			queue_free()

	func _draw() -> void:
		if t >= t0:
			f.call(self, t - t0, minf(1, (t - t0) / ms))


## p：地圖座標；f(畫布, 毫秒, 進度) 以原點為中心畫
func _ev(p: Vector2, t0: float, ms: float, f: Callable, glow := true) -> void:
	var e := Ev.new()
	e.t0 = t0
	e.ms = ms
	e.f = f
	e.position = p
	e.z_index = 120
	e.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	e.material = CanvasItemMaterial.new()
	e.material.light_mode = CanvasItemMaterial.LIGHT_MODE_UNSHADED
	if glow:
		e.scale = Vector2(Z, Z)
		e.material.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	st.world.add_child(e)


func _feet(u) -> Vector2:
	return Vector2(u.cell * 40) + Vector2(20, 36)


## 一擊：出手 → 命中（變紅、後退、跳數字）或落空
func blow(a, t, b: Dictionary) -> void:
	var j: Dictionary = Battle.info.get(a.art, {})
	var kind: String = j.get("kind", "magic" if DB.CHAR[a.id].has("magic") else "cut")
	var dir := (Vector2(t.cell - a.cell)).normalized()
	var home: Vector2 = a.sprite.position
	if kind in ["magic", "bolt"]:
		await _cast(a, t, Battle.spell(a), COL.wind if j.is_empty() else j.colors.map(func(c): return Color8(c[0], c[1], c[2])))
	elif kind == "bow":
		var p := _feet(a) - Vector2(0, 18)
		var q := _feet(t) - Vector2(0, 18)
		G.sfx("arrow")
		_ev(Vector2.ZERO, 0, 260, func(c, _ms, u): Battle.arrow(c, p.lerp(q, u), (q - p).angle(), 22), false)
		await G.wait(0.26)
	else:
		G.sfx("swing")
		var tw := create_tween()
		tw.tween_property(a.sprite, "position", home + dir * 12, 0.09)
		await tw.finished
	if not b.hit:
		G.sfx("miss")
		st.hud.pop(st.screen(t.cell), "落空", G.PAPER)
		await _shove(t, dir.orthogonal() * 9)
	else:
		G.sfx("crit" if b.crit else "hit")
		t.hp = b.hp[t.side]
		st.hud.pop(st.screen(t.cell), str(b.dmg), G.RED)
		t.flash(Color8(200, 30, 20), 0.35)
		await _shove(t, dir * (11 if b.crit else 7))
	a.sprite.position = home
	await G.wait(0.3)


func _shove(u, v: Vector2) -> void:
	var p: Vector2 = u.sprite.position
	var tw := create_tween()
	tw.tween_property(u.sprite, "position", p + v, 0.05)
	tw.tween_property(u.sprite, "position", p, 0.16)
	await tw.finished


## 沒有戰鬥圖的施法者打一下：手邊一團光飛過去炸開。守風人和菲歐多一道旋風
func _cast(a, t, sp: String, col: Array) -> void:
	var hand := _feet(a) - Vector2(0, 24)
	var at := _feet(t)
	var body := at - Vector2(0, 16)
	G.sfx("magic")
	_ev(hand, 0, 320, func(c, ms, u): Vfx.charge(c, Vector2.ZERO, 9, ms, u, col))
	await G.wait(0.34)
	if sp == "wind":
		G.sfx("wind")
		_ev(at, 0, 520, func(c, ms, u): Vfx.wind(c, Vector2.ZERO, 44, ms, u, col, false))
		_ev(at, 0, 520, func(c, ms, u): Vfx.wind(c, Vector2.ZERO, 44, ms, u, col, true))
		await G.wait(0.24)
	_ev(body, 0, 300, func(c, _ms, u): Vfx.burst(c, Vector2.ZERO, 58, 3, u, col))


const RAY := [Color8(236, 246, 255), Color8(150, 200, 255)]


## 治療，全部演在地圖上：施法的人舉手 → 聖光從天上照下來、照到人身上一圈 → 光環往人身上收 → 人變成白影閃四下 → 補回的數字
func heal(a, t, v: int) -> void:
	var at := _feet(t) + Vector2(0, -2)
	var up: float = at.y - st.cam.y + 200  # 光柱頂端高出畫面
	G.sfx("magic")
	_ev(_feet(a) - Vector2(0, 24), 0, 420, func(c, ms, u): Vfx.charge(c, Vector2.ZERO, 8, ms, u, COL.heal))
	await G.wait(0.42)
	G.sfx("holy")
	_ev(at, 0, 620, func(c, ms, u): _ray(c, up, ms, u), false)
	await G.wait(0.46)
	for i in 3:
		_ev(at, i * 110, 300, func(c, _ms, u): _halo(c, 26.0 * (1 - u) + 5, -14.0 * u, minf(1, u * 4) * (1 - u * u)), false)
	await G.wait(0.44)
	G.sfx("heal")
	_ev(at, 0, 900, func(c, ms, u): _motes(c, ms, u), false)
	for i in 4:
		await t.flash(Color(0.92, 0.97, 1.0), 0.12)
	t.hp += v
	st.hud.pop(st.screen(t.cell), "+%d" % v, G.GREEN)
	await G.wait(0.75)


## 聖光：從一條線張開到一格半寬。中間亮、兩側淡，腳下是一片橢圓光斑
func _ray(c: CanvasItem, up: float, ms: float, u: float) -> void:
	var k := minf(1, ms / 110.0)
	var w := 4 + 21 * ease(k, 0.5) - 6 * maxf(0, u - 0.75) * 4
	var al := 1.0 if u < 0.7 else (1 - u) / 0.3
	for q in [[1.0, 0.16, 1], [0.78, 0.20, 1], [0.52, 0.26, 0], [0.24, 0.34, 0]]:
		var hw: float = w * q[0]
		var col := Color(RAY[q[2]], q[1] * al)
		c.draw_colored_polygon(PackedVector2Array([Vector2(-hw * 0.72, -up), Vector2(hw * 0.72, -up), Vector2(hw, 0), Vector2(-hw, 0)]), col)
		c.draw_colored_polygon(_oval(hw, hw * 0.34, true), col)  # 光柱底邊的弧
		c.draw_colored_polygon(_oval(hw * 1.35, hw * 0.46), Color(col, col.a * 0.8))


func _oval(rx: float, ry: float, half := false) -> PackedVector2Array:
	var p := PackedVector2Array()
	for i in 25:
		var g := (PI if half else TAU) * i / 24.0
		p.append(Vector2(cos(g) * rx, sin(g) * ry))
	if not half:
		p.remove_at(24)
	return p


func _halo(c: CanvasItem, r: float, y: float, al: float) -> void:
	var p := _oval(r, r * 0.42)
	p.append(p[0])
	for i in p.size():
		p[i].y += y
	c.draw_polyline(p, Color(RAY[1], al * 0.45), 4.0)
	c.draw_polyline(p, Color(RAY[0], al), 1.5)


func _motes(c: CanvasItem, ms: float, u: float) -> void:  # 往上飄的光點，走像素格
	for i in 9:
		var g := fmod(u * 1.3 + i * 0.37, 1.0)
		var x := roundf(sin(i * 2.4) * 15 + sin(ms / 160.0 + i) * 2)
		var s := 2.0 if i % 3 == 0 else 1.0
		c.draw_rect(Rect2(x - s / 2, roundf(-g * 34), s, s + 1), Color(RAY[0], sin(g * PI) * (1 - u * u)))
