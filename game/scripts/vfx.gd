extends RefCounted
## 法術光影：全部畫在「疊加發光」的圖層上，越疊越亮。貼圖由 tools/vfx_assets.py 產生（CC0）。
## 共同參數：ms＝這段特效開始後的毫秒數，u＝進度 0→1，col＝[亮芯, 主色, 深色]

const GROUND := 0.27  # 地面上的圓，壓扁的比例


static func img(c: CanvasItem, n: String, p: Vector2, size: Vector2, rot: float, col: Color, tilt := 1.0) -> void:
	var t: Texture2D = G.tex("vfx/" + n)
	var s := size / t.get_size()
	c.draw_set_transform_matrix(Transform2D(Vector2(1, 0), Vector2(0, tilt), p) * Transform2D(rot, s, 0.0, Vector2.ZERO))
	c.draw_texture(t, -t.get_size() / 2, col)
	c.draw_set_transform_matrix(Transform2D.IDENTITY)


static func a(col: Color, k: float) -> Color:
	return Color(col, clampf(k, 0, 1))


static func rnd(sd: int) -> RandomNumberGenerator:
	var r := RandomNumberGenerator.new()
	r.seed = sd * 7919 + 13
	return r


## 先亮後暗的包絡：前 x 段升起，後 y 段淡出
static func env(u: float, x := 0.2, y := 0.4) -> float:
	return minf(clampf(u / x, 0, 1), clampf((1 - u) / y, 0, 1))


static func glow(c: CanvasItem, p: Vector2, r: float, col: Color) -> void:
	img(c, "circle_05", p, Vector2(r, r) * 2.6, 0, col)


## 沿著折線鋪一條柔邊光帶；taper＝尾端收細
static func ribbon(c: CanvasItem, pts: PackedVector2Array, w: float, col: Color, taper := false) -> void:
	var t: Texture2D = G.tex("vfx/ribbon")
	var n := pts.size()
	var l := PackedVector2Array()
	var r := PackedVector2Array()
	for i in n:
		var d := (pts[mini(i + 1, n - 1)] - pts[maxi(i - 1, 0)]).normalized().orthogonal()
		var q := w * 0.5 * (1.0 - 0.85 * i / (n - 1) if taper else 1.0)
		l.append(pts[i] + d * q)
		r.append(pts[i] - d * q)
	var cs := PackedColorArray([col, col, col, col])
	for i in n - 1:
		c.draw_primitive(PackedVector2Array([l[i], l[i + 1], r[i + 1], r[i]]), cs, PackedVector2Array([Vector2(0.5, 0), Vector2(0.5, 0), Vector2(0.5, 1), Vector2(0.5, 1)]), t)


## 中點位移法：真實閃電的走向，大彎裡帶小折
static func path(p: Vector2, q: Vector2, rn: RandomNumberGenerator, amp := 0.13, lv := 5) -> PackedVector2Array:
	var pts := PackedVector2Array([p, q])
	var d := p.distance_to(q) * amp
	for k in lv:
		var o := PackedVector2Array()
		for i in pts.size() - 1:
			var m := pts[i].lerp(pts[i + 1], rn.randf_range(0.4, 0.6)) + (pts[i + 1] - pts[i]).normalized().orthogonal() * rn.randf_range(-d, d)
			o.append(pts[i])
			o.append(m)
		o.append(pts[-1])
		pts = o
		d *= 0.56
	return pts


static func arc(c: CanvasItem, pts: PackedVector2Array, w: float, k: float, col: Array, taper := false) -> void:
	ribbon(c, pts, w * 5.5, a(col[2], 0.55 * k), taper)
	ribbon(c, pts, w * 2.2, a(col[1], 0.85 * k), taper)
	ribbon(c, pts, w * 0.9, a(col[0], k), taper)


## 主閃電：粗主幹、一條纏繞的副電弧、多條會再分岔的支流
static func bolt(c: CanvasItem, p: Vector2, q: Vector2, sd: int, w: float, k: float, col: Array, forks := 6) -> void:
	var rn := rnd(sd)
	var m := path(p, q, rn)
	arc(c, m, w, k, col)
	arc(c, path(p, q, rn, 0.2), w * 0.35, k * 0.8, col)
	var d := (q - p).normalized()
	var l := p.distance_to(q)
	for i in forks:
		var s := m[int(m.size() * (0.12 + 0.76 * i / maxf(1, forks - 1)))]
		var e := s + d.rotated(rn.randf_range(0.35, 0.95) * (1 if i % 2 else -1)) * l * rn.randf_range(0.16, 0.34)
		var b := path(s, e, rn, 0.16, 4)
		arc(c, b, w * 0.42, k * 0.9, col, true)
		var g := b[int(b.size() / 2)]
		arc(c, path(g, g + d.rotated(rn.randf_range(-1.2, 1.2)) * l * 0.12, rn, 0.18, 3), w * 0.22, k * 0.7, col, true)


## 聚氣：光往手上收，中間越來越亮。elec＝電球，否則是旋轉的光
static func charge(c: CanvasItem, p: Vector2, r: float, ms: float, u: float, col: Array, elec := false) -> void:
	var g := ease(u, 0.6)
	var f := int(ms / 45)
	var pulse := 0.9 + 0.1 * sin(ms * 0.045)
	glow(c, p, r * (2.2 + 2.6 * g) * pulse, a(col[2], 0.75 * g + 0.1))
	for i in 12:
		var rn := rnd(i + 40)
		var ph := fposmod(ms / rn.randf_range(260, 420) + rn.randf(), 1.0)
		var an := rn.randf() * TAU + ms * 0.0006
		var at := p + Vector2.from_angle(an) * r * lerpf(6.5, 0.8, ph * ph)
		img(c, "trace_01", at, Vector2(r * 1.1, r * 3.2 * (0.4 + ph)), an + PI / 2, a(col[1], sin(ph * PI) * 0.9 * minf(1, u * 4)))
	if elec:
		var rn := rnd(f)
		img(c, "spark_0%d" % (1 + f % 4), p, Vector2.ONE * r * (3.0 + 3.6 * g), rn.randf() * TAU, a(col[1], 0.95))
		img(c, "spark_0%d" % (1 + (f + 2) % 4), p, Vector2.ONE * r * (2.0 + 2.4 * g), rn.randf() * TAU, a(col[0], 0.9))
		for i in 2 + int(g * 3):
			var d := Vector2.from_angle(rn.randf() * TAU)
			arc(c, path(p + d * r * 0.6, p + d * r * rn.randf_range(2.2, 3.8) * (0.5 + g * 0.6), rn, 0.2, 4), 2.2, 0.9, col, true)
	else:
		img(c, "twirl_02", p, Vector2.ONE * r * (3.0 + 2.2 * g), ms * 0.012, a(col[1], 0.9 * g))
		img(c, "twirl_03", p, Vector2.ONE * r * (2.2 + 1.6 * g), -ms * 0.016, a(col[0], 0.7 * g))
		img(c, "star_07", p, Vector2.ONE * r * (3.2 + 3.4 * g) * pulse, ms * 0.0012, a(col[1], 0.8 * g))
	glow(c, p, r * (0.8 + 0.7 * g), a(col[0], 1))
	img(c, "flare_01", p, Vector2(r * 13, r * 7) * g * pulse, 0, a(col[1], 0.6))


## 地上的法陣：兩圈反向轉，由小張開
static func circle(c: CanvasItem, at: Vector2, r: float, ms: float, u: float, col: Array, rune := 0) -> void:
	var k := env(u, 0.18, 0.3)
	var s := r * (0.35 + 0.65 * ease(minf(1, u / 0.25), 0.3))
	img(c, "circle_05", at, Vector2.ONE * s * 3.0, 0, a(col[2], 0.7 * k), GROUND)
	for q in 2:
		img(c, "rune_%d" % rune, at, Vector2.ONE * s * 2.1, ms * 0.0011, a(col[q], k), GROUND)
	img(c, "magic_02", at, Vector2.ONE * s * 1.7, -ms * 0.0017, a(col[1], 0.8 * k), GROUND)
	img(c, "circle_02", at, Vector2.ONE * s * 2.9, 0, a(col[1], 0.55 * k), GROUND)


## 衝擊波：貼著地面往外擴的一圈光
static func ring(c: CanvasItem, at: Vector2, r: float, u: float, col: Array, tilt := GROUND) -> void:
	var e := 1 - pow(1 - u, 3)
	for q in [[1.0, 2, 0.8], [0.93, 1, 0.9], [0.88, 0, 0.6]]:
		img(c, "circle_02", at, Vector2.ONE * r * 2.6 * (0.15 + 0.85 * e) * q[0], 0, a(col[q[1]], (1 - u) * q[2]), tilt)


## 命中點的爆光
static func burst(c: CanvasItem, p: Vector2, r: float, sd: int, u: float, col: Array) -> void:
	var k := pow(1 - u, 1.4)
	var e := 1 - pow(1 - u, 3)
	glow(c, p, r * (0.9 + 0.7 * e), a(col[2], k))
	img(c, "scorch_01", p, Vector2.ONE * r * (1.6 + 1.6 * e), sd * 1.3, a(col[1], k))
	img(c, "scorch_02", p, Vector2.ONE * r * (1.0 + 1.0 * e), sd * 2.1, a(col[0], k))
	img(c, "flare_01", p, Vector2(r * 6.5, r * 3.2), 0, a(col[1], k))
	glow(c, p, r * 0.6 * (1 - 0.6 * u), a(col[0], k))


## 天雷：雲層那頭先亮一下，粗閃電落地、在地面竄開
static func sky(c: CanvasItem, at: Vector2, sd: int, ms: float, u: float, w: float, col: Array) -> void:
	var f := int(ms / 45)
	var k: float = [1.0, 0.55, 1.0, 0.35, 0.8][f % 5] * minf(1, (1 - u) * 1.6)
	var rn := rnd(sd)
	var x := rn.randf_range(-70, 70)
	var s := at + Vector2(x, -380)
	glow(c, s + Vector2(0, 40), 120, a(col[2], 0.7 * k))
	bolt(c, s, at, sd * 31 + f / 2, w, k, col, 5)
	ground(c, at, 74, sd + f, k, col)
	glow(c, at, 34, a(col[1], k))


## 地面竄電
static func ground(c: CanvasItem, at: Vector2, r: float, sd: int, k: float, col: Array) -> void:
	var rn := rnd(sd)
	img(c, "circle_05", at, Vector2.ONE * r * 2.8, 0, a(col[2], 0.8 * k), GROUND)
	for i in 6:
		var d := Vector2.from_angle(i * TAU / 6 + rn.randf_range(-0.4, 0.4)) * r * rn.randf_range(0.6, 1.2)
		arc(c, path(at, at + d * Vector2(1, GROUND * 1.2), rn, 0.14, 4), 2.6, 0.9 * k, col, true)


## 殘電：命中後在身上爬的小電弧
static func residue(c: CanvasItem, p: Vector2, ms: float, u: float, col: Array) -> void:
	var f := int(ms / 60)
	var rn := rnd(f + 90)
	for i in 3 if f % 3 else 1:
		var s := p + Vector2(rn.randf_range(-42, 42), rn.randf_range(-70, 80))
		var e := s + Vector2.from_angle(rn.randf() * TAU) * rn.randf_range(30, 62)
		arc(c, path(s, e, rn, 0.22, 4), 2.4, 1.0 - u, col, true)
	img(c, "spark_0%d" % (1 + f % 4), p, Vector2(150, 210), rn.randf() * 0.6 - 0.3, a(col[1], 0.55 * (1 - u)))


## 光柱：外層柔光、流動的光絲、亮芯。front＝人物前面那一層，淡一點才看得到人
static func pillar(c: CanvasItem, at: Vector2, w: float, ms: float, u: float, col: Array, front: bool) -> void:
	var k := env(u, 0.12, 0.45)
	var g := w * (0.35 + 0.65 * ease(minf(1, u / 0.2), 0.3)) * (1 - 0.55 * maxf(0, (u - 0.6) / 0.4)) * (1 + 0.04 * sin(ms * 0.06))
	var b := at + Vector2(0, 6)
	var t := Vector2(at.x, -30)
	var col_l := PackedVector2Array([t, b])
	var z := 0.45 if front else 1.0
	ribbon(c, col_l, g * 3.6, a(col[2], 0.85 * k * z))
	ribbon(c, col_l, g * 2.0, a(col[1], 0.8 * k * z))
	ribbon(c, col_l, g * 1.0, a(col[0], 0.95 * k * z))
	for i in 9:  # 往上流的光絲
		var rn := rnd(i + 7)
		var x := rn.randf_range(-0.85, 0.85) * g
		var ph := fposmod(ms / rn.randf_range(320, 560) + rn.randf(), 1.0)
		img(c, "trace_01", Vector2(at.x + x, lerpf(at.y, 0, ph)), Vector2(10, 150), 0, a(col[0], 0.7 * k * sin(ph * PI)))
	if front:
		img(c, "circle_05", at, Vector2.ONE * g * 3.6, 0, a(col[1], 0.9 * k), GROUND)
		img(c, "circle_05", at, Vector2.ONE * g * 1.8, 0, a(col[0], 0.9 * k), GROUND)


## 紫焰：從法陣竄起的火柱
static func flame(c: CanvasItem, at: Vector2, w: float, ms: float, u: float, col: Array, front: bool) -> void:
	var k := env(u, 0.1, 0.5)
	var f := int(ms / 50)
	var h := 300.0 * ease(minf(1, u / 0.22), 0.35)
	var z := 0.45 if front else 1.0
	for i in 3:
		var rn := rnd(f * 3 + i)
		var x := (i - 1) * w * 0.5 + rn.randf_range(-6, 6)
		var hh := h * rn.randf_range(0.75, 1.1) * (1.0 if i == 1 else 0.72)
		img(c, "muzzle_04", at + Vector2(x, 8 - hh * 0.44), Vector2(w * 2.3, hh * 1.1), 0, a(col[2], k * z))
		img(c, "muzzle_04", at + Vector2(x, 8 - hh * 0.36), Vector2(w * 1.3, hh * 0.85), 0, a(col[1], 0.9 * k * z))
	for i in 7:  # 往上捲的火舌
		var rn := rnd(i + 70)
		var ph := fposmod(ms / rn.randf_range(300, 480) + rn.randf(), 1.0)
		var p := at + Vector2(sin(ph * 5 + i * 2.1) * w * 0.55, -ph * h * 0.85)
		img(c, ["flame_01", "flame_02", "flame_04"][i % 3], p, Vector2.ONE * w * (1.7 - ph * 0.8), ms * 0.003 * (1 if i % 2 else -1) + i, a(col[1], k * sin(ph * PI) * z))
	img(c, "muzzle_01", at + Vector2(0, 8 - h * 0.2), Vector2(w * 2.4, h * 0.5), 0, a(col[0], (0.12 if front else 0.4) * k))
	img(c, "circle_05", at, Vector2.ONE * w * 3.4, 0, a(col[1], 0.8 * k), GROUND)


## 旋風：往上張開的渦流，幾條光帶繞著目標盤旋。front＝人物前面那半圈
static func wind(c: CanvasItem, at: Vector2, w: float, ms: float, u: float, col: Array, front: bool) -> void:
	var k := env(u, 0.14, 0.35)
	var h := 250.0 * ease(minf(1, u / 0.3), 0.4)
	if not front:
		for i in 7:
			var ph := fposmod(ms / 620 + i / 7.0, 1.0)
			img(c, "twirl_02" if i % 2 else "twirl_03", at + Vector2(sin(ms * 0.006 + i) * 5, -ph * h), Vector2.ONE * w * (1.3 + ph * 1.9), ms * 0.013 + i, a(col[1], 0.75 * k * sin(ph * PI)), 0.30)
		img(c, "circle_05", at, Vector2.ONE * w * 3.2, 0, a(col[2], 0.8 * k), GROUND)
	for i in 6:  # 螺旋光帶
		var ph := fposmod(ms / 700 + i / 6.0, 1.0)
		var an := ms * 0.011 + i * TAU / 6
		if (sin(an + 0.7) > 0) != front:
			continue
		var pts := PackedVector2Array()
		for q in 10:
			var v := q / 9.0
			var r := w * (0.45 + 0.85 * ph) * (1 + v * 0.12)
			pts.append(at + Vector2(cos(an + v * 1.7) * r, sin(an + v * 1.7) * r * 0.30 - ph * h - v * 16))
		arc(c, pts, 5.0 * (1 - ph * 0.5), k * sin(ph * PI), col, true)


## 光槍：從天上斜射下來釘在地上
static func lance(c: CanvasItem, at: Vector2, u: float, col: Array) -> void:
	var fall := minf(1, u / 0.28)
	var d := Vector2(-0.34, -0.94)
	var p := at + d * 420 * (1 - fall * fall)
	var k := 1.0 if u < 0.28 else pow(1 - (u - 0.28) / 0.72, 1.5)
	var l := PackedVector2Array([p, p + d * (190 if u < 0.28 else 120 * k)])
	arc(c, l, 7, k, col, true)
	if u > 0.28:
		var v := (u - 0.28) / 0.72
		ring(c, at, 46, v, col)
		glow(c, at, 26 * (1 - v), a(col[0], k))


## 治療：柔光、往上升的光圈與星芒
static func bless(c: CanvasItem, at: Vector2, ms: float, u: float, col: Array, front: bool) -> void:
	var k := env(u, 0.15, 0.4)
	for i in 3:
		var ph := fposmod(ms / 900 + i / 3.0, 1.0)
		img(c, "circle_02", at + Vector2(0, -ph * 210), Vector2.ONE * (190 - ph * 60), 0, a(col[1], k * sin(ph * PI) * (0.9 if front else 0.6)), GROUND)
	if not front:
		return
	for i in 14:
		var rn := rnd(i + 11)
		var ph := fposmod(ms / rn.randf_range(700, 1200) + rn.randf(), 1.0)
		var p := at + Vector2(rn.randf_range(-72, 72) + sin(ph * 6 + i) * 6, 6 - ph * 230)
		img(c, "star_06", p, Vector2.ONE * rn.randf_range(16, 38) * sin(ph * PI), 0, a(col[0] if i % 2 else col[1], k))
