extends Node
## 全域（autoload 名稱 G）：字型、音效、輸入、畫框、存檔。

signal inp(e: Dictionary)  # {k: ok/back/dir/hover, pos: Vector2, dir: Vector2i, mouse: bool}

const VIEW := Vector2(512, 288)  # 基準畫面：地圖約 13×7 格，和 90 年代戰棋的視野相同
const SAVE := "user://save.json"
const INK := Color8(24, 22, 30)
const BRONZE := Color8(150, 112, 62)
const BRONZE_D := Color8(70, 54, 38)
const PAPER := Color8(240, 228, 200)
const DIM := Color8(200, 186, 156)
const GOLD := Color8(246, 206, 110)
const RED := Color8(226, 92, 70)
const GREEN := Color8(148, 206, 110)

var f16: Font = load("res://assets/fonts/unifont.otf")
var f11: Font = load("res://assets/fonts/Cubic_11_1.100_R.ttf")
var music := true
var anim := true
var bot := false  # 測試用：我方也由電腦操作
var speed := 1.0  # 測試用：整體加速
var turbo := false  # 測試用：所有等待立即結束、對話自動略過
var fast_ok := true  # 按住確定鍵是否快轉
var _bgm := AudioStreamPlayer.new()
var _bgm_name := ""
var _sfx: Array[AudioStreamPlayer] = []
var _press := Vector2.ZERO
var _down := false
var _film := AudioStreamPlayer.new()
var _drag := false
var _held := 0.0
var drag_cb: Callable  # 拖曳地圖時呼叫（位移）


func _ready() -> void:
	process_mode = PROCESS_MODE_ALWAYS
	add_child(_bgm)
	_bgm.volume_db = -9
	add_child(_film)
	for i in 6:
		var p := AudioStreamPlayer.new()
		p.volume_db = -4
		add_child(p)
		_sfx.append(p)
	var keys := {
		"ok": [KEY_ENTER, KEY_SPACE, KEY_Z, KEY_KP_ENTER], "back": [KEY_ESCAPE, KEY_X, KEY_BACKSPACE, KEY_TAB],
		"left": [KEY_LEFT, KEY_A], "right": [KEY_RIGHT, KEY_D], "up": [KEY_UP, KEY_W], "down": [KEY_DOWN, KEY_S]}
	var pad := {"ok": JOY_BUTTON_A, "back": JOY_BUTTON_B, "left": JOY_BUTTON_DPAD_LEFT, "right": JOY_BUTTON_DPAD_RIGHT, "up": JOY_BUTTON_DPAD_UP, "down": JOY_BUTTON_DPAD_DOWN}
	for a in keys:
		InputMap.add_action(a)
		for k in keys[a]:
			var e := InputEventKey.new()
			e.physical_keycode = k
			InputMap.action_add_event(a, e)
		var j := InputEventJoypadButton.new()
		j.button_index = pad[a]
		InputMap.action_add_event(a, j)


func _input(e: InputEvent) -> void:
	if e is InputEventMouseMotion:
		if _down and not _drag and e.position.distance_to(_press) > 10:
			_drag = true
		if _drag and drag_cb.is_valid():
			drag_cb.call(e.relative)
		elif not _down:
			inp.emit({"k": "hover", "pos": e.position, "mouse": true})
		return
	if e is InputEventMouseButton:
		if e.button_index == MOUSE_BUTTON_LEFT:
			if e.pressed:
				_press = e.position
				_down = true
				_drag = false
				_held = 0.0
			elif _down:
				_down = false
				if not _drag and _held < 0.6:
					inp.emit({"k": "ok", "pos": e.position, "mouse": true})
				_drag = false
		elif e.button_index == MOUSE_BUTTON_RIGHT and e.pressed:
			inp.emit({"k": "back", "pos": e.position, "mouse": true})
		return
	if e.is_action_pressed("ok"):
		_held = 0.0
		inp.emit({"k": "ok", "mouse": false})
	elif e.is_action_pressed("back"):
		inp.emit({"k": "back", "mouse": false})
	else:
		for a in {"left": Vector2i.LEFT, "right": Vector2i.RIGHT, "up": Vector2i.UP, "down": Vector2i.DOWN}:
			if e.is_action_pressed(a, true):
				inp.emit({"k": "dir", "dir": {"left": Vector2i.LEFT, "right": Vector2i.RIGHT, "up": Vector2i.UP, "down": Vector2i.DOWN}[a], "mouse": false})


func _process(delta: float) -> void:
	var holding := Input.is_action_pressed("ok") or (_down and not _drag)
	_held = _held + delta / Engine.time_scale if holding else 0.0
	if not turbo:
		Engine.time_scale = 4.0 if holding and _held > 0.35 and fast_ok else speed


func wait(t: float) -> void:
	if not turbo:
		await get_tree().create_timer(t).timeout


func bgm(n: String) -> void:
	if n == _bgm_name:
		return
	_bgm_name = n
	if n == "" or not music:
		_bgm.stop()
		return
	var s: AudioStream = load("res://assets/audio/bgm_%s.ogg" % n)
	s.loop = true
	_bgm.stream = s
	_bgm.play()


## 片頭音樂：只播一次；停止時很快淡出
func film_music(on: bool) -> void:
	if on:
		bgm("")
		if music:
			_film.stream = load("res://assets/audio/film.ogg")
			_film.volume_db = -5
			_film.play()
	elif _film.playing:
		var tw := create_tween()
		tw.tween_property(_film, "volume_db", -50.0, 0.25)
		tw.tween_callback(_film.stop)


func toggle_music() -> void:
	music = not music
	var n := _bgm_name
	_bgm_name = "-"
	bgm(n)


func sfx(n: String) -> void:
	if turbo:
		return
	for p in _sfx:
		if not p.playing:
			p.stream = load("res://assets/audio/%s.wav" % n)
			p.play()
			return


var _tex := {}


## 圖要留在快取裡：在 _draw 裡臨時 load 的圖用完就被釋放，會畫成白塊
func tex(p: String) -> Texture2D:
	if not _tex.has(p):
		var f := "res://assets/%s.png" % p
		_tex[p] = load(f if ResourceLoader.exists(f) else "res://assets/%s.webp" % p)
	return _tex[p]


## 高清圖示：貼圖自帶平滑取樣，畫在像素圖層上也不會鋸齒
var _icons := {}


func icon(k: String) -> CanvasTexture:
	if not _icons.has(k):
		var t := CanvasTexture.new()
		t.diffuse_texture = load("res://assets/icons/%s.png" % k)
		t.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		_icons[k] = t
	return _icons[k]


## 六角指令鈕：中心 p、大小 s；on＝選中（背後金光、斜光掃過），w 是掃光進度
func hexbtn(c: CanvasItem, k: String, p: Vector2, s: float, col := Color.WHITE, glow := 0.0, w := 0.0) -> void:
	if glow > 0:
		c.draw_texture_rect(icon("glow"), Rect2(p - Vector2(s, s) * 0.76, Vector2(s, s) * 1.52), false, Color(1, 1, 1, glow))
	c.draw_texture_rect(icon(k), Rect2(p - Vector2(s, s) / 2, Vector2(s, s)), false, col)
	if w > 0 and w < 1:
		var hex := PackedVector2Array()
		for i in 6:
			hex.append(p + Vector2(0, -0.025 * s) + Vector2.UP.rotated(i * TAU / 6) * s * 0.455)
		shine(c, Rect2(p - Vector2(s, s) / 2, Vector2(s, s)), w, 0.34, hex)


## 菱形裝備圖示，中心 p
func itemic(c: CanvasItem, k: String, p: Vector2, s := 28.0, col := Color.WHITE) -> void:
	c.draw_texture_rect(icon("ic_" + k), Rect2(p - Vector2(s, s) / 2, Vector2(s, s)), false, col)


# ---- 繪圖輔助 ----
var _crisp: Shader


## 像素圖用的取樣：放大倍率不是整數時，每個像素仍然一樣大、邊緣銳利（放大 1.25、2.5 倍都不會忽寬忽窄）
const CRISP := "vec2 crisp(vec2 uv, vec2 ps) { vec2 p = uv / ps; vec2 f = max(fwidth(p), vec2(0.0001)); vec2 q = fract(p); vec2 a = clamp(q / f, 0.0, 0.5) + clamp((q - 1.0) / f + 0.5, 0.0, 0.5); return (floor(p) + a) * ps; }\n"


func crisp(n: CanvasItem) -> void:
	if _crisp == null:
		_crisp = Shader.new()
		_crisp.code = "shader_type canvas_item;\nvarying vec4 tint;\n" + CRISP + "void vertex() { tint = COLOR; }\nvoid fragment() { COLOR = texture(TEXTURE, crisp(UV, TEXTURE_PIXEL_SIZE)) * tint; }"
	n.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	n.material = ShaderMaterial.new()
	n.material.shader = _crisp


## 高清圖專用的子節點（平滑縮放）；像素圖一律維持最近鄰
func hd_layer(parent: Node, paint: Callable) -> Node2D:
	var n := Node2D.new()
	n.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	parent.add_child(n)
	n.draw.connect(paint.bind(n))
	return n


var _sb := {}


## 九宮格框飾
func box(c: CanvasItem, k: String, r: Rect2, m: Vector2, mod := Color.WHITE) -> void:
	var id := k + str(m) + str(mod.to_rgba32())
	if not _sb.has(id):
		var s := StyleBoxTexture.new()
		s.texture = tex("ui/" + k)
		for q in 4:
			s.set_texture_margin(q, m.x if q % 2 == 0 else m.y)
		s.modulate_color = mod
		_sb[id] = s
	c.draw_style_box(_sb[id], r)


## 面板：落影、由上而下漸暗的織紋底、金屬倒角框；夠大的面板四角有寶石角牌
func panel(c: CanvasItem, r: Rect2, fill := INK) -> void:
	r = Rect2(r.position.round(), r.size.round())
	c.draw_rect(Rect2(r.position + Vector2(3, 3), r.size), Color(0, 0, 0, 0.34))
	var big := r.size.x >= 60 and r.size.y >= 60
	var q := r.grow(-3)
	var n := clampi(int(q.size.y / 4), 3, 14)
	for k in n:
		var y0 := roundf(q.position.y + q.size.y * k / n)
		var y1 := roundf(q.position.y + q.size.y * (k + 1) / n)
		c.draw_rect(Rect2(q.position.x, y0, q.size.x, y1 - y0), Color(fill.lerp(Color8(58, 70, 122), 0.34), 1.0).lerp(fill.darkened(0.25), float(k) / (n - 1)))
	c.draw_texture_rect(tex("ui/k_tile"), q, true)
	if big:
		box(c, "k_panel", r, Vector2(14, 14))
	else:
		box(c, "k_slim", r, Vector2(5, 5))


## 選取列：金褐漸層、上下亮線，隨時間呼吸
func glow_row(c: CanvasItem, r: Rect2) -> void:
	var a := 0.5 + 0.5 * sin(Time.get_ticks_msec() / 1000.0 * 5.2)
	for k in 16:  # 左濃右淡
		var x := r.size.x * k / 16.0
		c.draw_rect(Rect2(r.position + Vector2(x, 0), Vector2(r.size.x / 16.0, r.size.y)), Color(0.62 + 0.14 * a, 0.36 + 0.08 * a, 0.13, 0.92 - k * 0.045))
	c.draw_rect(Rect2(r.position, Vector2(r.size.x, 1)), Color(1.0, 0.86, 0.46, 0.55 + 0.45 * a))
	c.draw_rect(Rect2(r.position + Vector2(0, r.size.y - 1), Vector2(r.size.x, 1)), Color(1.0, 0.76, 0.36, 0.35 + 0.35 * a))


## 一道斜光掃過 r；p 0～1
func shine(c: CanvasItem, r: Rect2, p: float, a := 0.38, shape := PackedVector2Array()) -> void:
	if p <= 0 or p >= 1:
		return
	var h := r.size.y
	var x := r.position.x - h + (r.size.x + h * 1.6) * p
	var y := r.position.y
	var clip := shape if not shape.is_empty() else PackedVector2Array([r.position, Vector2(r.end.x, y), r.end, Vector2(r.position.x, r.end.y)])
	for w in [[0.0, h * 0.34, a], [h * 0.46, h * 0.10, a * 0.7]]:
		var v: float = x + w[0]
		for poly in Geometry2D.intersect_polygons(clip, PackedVector2Array([Vector2(v + h * 0.5, y), Vector2(v + h * 0.5 + w[1], y), Vector2(v + w[1], y + h), Vector2(v, y + h)])):
			if not Geometry2D.triangulate_polygon(poly).is_empty():  # 剛擦到邊的細條畫不出來，略過
				c.draw_colored_polygon(poly, Color(1, 0.97, 0.84, w[2]))


func text(c: CanvasItem, p: Vector2, s: String, size := 11, col := PAPER, align := HORIZONTAL_ALIGNMENT_LEFT, w := -1.0) -> void:
	var f := f16 if size == 16 else f11
	var b := (p + Vector2(0, f.get_ascent(size))).round()
	c.draw_string(f, b + Vector2(1, 1), s, align, w, size, Color(0.03, 0.02, 0.04))
	c.draw_string(f, b, s, align, w, size, col)


const LAB := Color8(206, 222, 244)  # 能力縮寫：淡藍白
const NUM := Color8(158, 204, 138)  # 能力數字：淡綠


## 粗體縮寫與補零數字，90 年代戰棋的寫法：HIT·103、+AP 014
func bold(c: CanvasItem, p: Vector2, s: String, col := LAB) -> void:
	text(c, p + Vector2(1, 0), s, 16, col)
	c.draw_string(f16, (p + Vector2(0, f16.get_ascent(16))).round(), s, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, col)


## x 是中間那一點的位置：縮寫靠右對齊到點，數字接在點後面
func stat(c: CanvasItem, x: float, y: float, lab: String, val: String, col := NUM) -> void:
	bold(c, Vector2(x - lab.length() * 8 - 2, y), lab)
	c.draw_rect(Rect2(x + 1, y + 7, 2, 2), LAB)
	text(c, Vector2(x + 6, y), val, 16, col)


## 裝備與道具的效果：+AP 014、+HP 030
func effect(c: CanvasItem, p: Vector2, lab: String, v: int) -> void:
	bold(c, p, "+" + lab)
	text(c, p + Vector2(28, 0), "%03d" % v, 16, NUM)


func width(s: String, size := 11) -> float:
	return (f16 if size == 16 else f11).get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x


## 體力條：凹槽、三階金屬光、每 1/4 一道刻痕；剩三成以下轉紅並閃動
func bar(c: CanvasItem, r: Rect2, v: float, m: float, empty := Color8(110, 20, 18), fill = null) -> void:
	c.draw_rect(r.grow(2), Color8(8, 7, 10))
	c.draw_rect(r.grow(1), BRONZE_D)
	c.draw_rect(Rect2(r.position - Vector2(1, 1), Vector2(r.size.x + 2, 1)), BRONZE)
	c.draw_rect(r, empty.darkened(0.45))
	c.draw_rect(Rect2(r.position + Vector2(0, r.size.y - 1), Vector2(r.size.x, 1)), empty)
	var w := ceilf(r.size.x * v / m)
	if w > 0:
		var low: bool = v / m <= 0.3 and fill == null
		var col: Color = fill if fill != null else Color8(236, 178, 56) if not low else Color8(226, 78, 44).lightened(0.12 + 0.12 * sin(Time.get_ticks_msec() / 130.0))
		c.draw_rect(Rect2(r.position, Vector2(w, r.size.y)), col)
		c.draw_rect(Rect2(r.position, Vector2(w, 1)), col.lightened(0.55))
		var k := ceilf(r.size.y * 0.4)
		c.draw_rect(Rect2(r.position + Vector2(0, r.size.y - k), Vector2(w, k)), col.darkened(0.26))
		c.draw_rect(Rect2(r.position + Vector2(w - 1, 0), Vector2(1, r.size.y)), col.lightened(0.7))
	for q in [0.25, 0.5, 0.75]:
		c.draw_rect(Rect2(r.position + Vector2(roundf(r.size.x * q), 0), Vector2(1, r.size.y)), Color(0.06, 0.03, 0.04, 0.45))


const MPC := Color8(96, 176, 74)  # 魔力條：綠


## HP／MP 兩條：不會法術的人，MP 是一條空的暗紅槽、數字 000
func hpmp(c: CanvasItem, p: Vector2, u, w: float, hp: int, full := true) -> void:
	for k in [["HP", hp, u.hp_max, null, 0], ["MP", u.mp, u.mp_max, MPC, 14]]:
		var y: float = p.y + k[4]
		text(c, Vector2(p.x, y), k[0], 11, LAB)
		bar(c, Rect2(p.x + 20, y + 3, w, 6), k[1], maxi(1, k[2]), Color8(110, 20, 18), k[3])
		text(c, Vector2(p.x + 28 + w, y), "%03d/%03d" % [k[1], k[2]] if full else "%03d" % k[1], 11, PAPER if k[1] == k[2] else GREEN)


# ---- 存檔 ----
const SLOTS := 4


func _slot(n: int) -> String:  # 0 是自動記錄，1～4 是旅店裡手動存的
	return SAVE if n == 0 else "user://slot%d.json" % n


func save(d: Dictionary, n := 0) -> void:
	var f := FileAccess.open(_slot(n), FileAccess.WRITE)
	f.store_string(JSON.stringify(d))
	f.close()


func load_save(n := 0) -> Dictionary:
	if not FileAccess.file_exists(_slot(n)):
		return {}
	var d = JSON.parse_string(FileAccess.get_file_as_string(_slot(n)))
	return d if d is Dictionary else {}


func clear_save() -> void:
	if FileAccess.file_exists(SAVE):
		DirAccess.remove_absolute(ProjectSettings.globalize_path(SAVE))
