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


func _cast(a, t, sp: String, col: Array) -> void:
	var hand := _feet(a) - Vector2(0, 24)
	var at := _feet(t)
	G.sfx("magic")
	_ev(hand, 0, 420, func(c, ms, u): Vfx.charge(c, Vector2.ZERO, 10, ms, u, col))
	_ev(at, 160, 1150, func(c, ms, u): Vfx.circle(c, Vector2.ZERO, 82, ms, u, col, maxi(0, Battle.SPELL.values().find(sp)) % 3))
	await G.wait(0.46)
	match sp:
		"flame":
			G.sfx("fire")
			_ev(at, 0, 700, func(c, ms, u): Vfx.flame(c, Vector2.ZERO, 66, ms, u, col, true))
			await G.wait(0.24)
		"holy", "lance":
			G.sfx("holy")
			_ev(at + Vector2(0, -250 * Z), 0, 640, func(c, ms, u): Vfx.pillar(c, Vector2(0, 250), 40, ms, u, col, true))
			await G.wait(0.26)
		_:
			G.sfx("wind")
			_ev(at, 0, 900, func(c, ms, u): Vfx.wind(c, Vector2.ZERO, 62, ms, u, col, false))
			_ev(at, 0, 900, func(c, ms, u): Vfx.wind(c, Vector2.ZERO, 62, ms, u, col, true))
			await G.wait(0.42)
	_ev(at, 0, 380, func(c, _ms, u): Vfx.ring(c, Vector2.ZERO, 130, u, col))


func heal(a, t, v: int) -> void:
	_ev(_feet(a) - Vector2(0, 24), 0, 360, func(c, ms, u): Vfx.charge(c, Vector2.ZERO, 9, ms, u, COL.heal))
	G.sfx("magic")
	await G.wait(0.34)
	_ev(_feet(t), 0, 1000, func(c, ms, u): Vfx.circle(c, Vector2.ZERO, 82, ms, u, COL.heal, 1))
	_ev(_feet(t), 80, 950, func(c, ms, u): Vfx.bless(c, Vector2.ZERO, ms, u, COL.heal, true))
	await G.wait(0.3)
	t.hp += v
	G.sfx("heal")
	st.hud.pop(st.screen(t.cell), "+%d" % v, G.GREEN)
	await G.wait(0.7)
