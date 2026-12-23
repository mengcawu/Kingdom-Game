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
var _drag := false
var _held := 0.0
var drag_cb: Callable  # 拖曳地圖時呼叫（位移）


func _ready() -> void:
	process_mode = PROCESS_MODE_ALWAYS
	add_child(_bgm)
	_bgm.volume_db = -9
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


func panel(c: CanvasItem, r: Rect2, fill := INK) -> void:
	c.draw_rect(r, Color8(8, 7, 10))
	c.draw_rect(r.grow(-1), BRONZE)
	c.draw_rect(r.grow(-2), BRONZE_D)
	c.draw_rect(r.grow(-3), fill)
	for p in [r.position, r.position + Vector2(r.size.x - 4, 0), r.position + Vector2(0, r.size.y - 4), r.end - Vector2(4, 4)]:
		c.draw_rect(Rect2(p, Vector2(4, 4)), Color8(8, 7, 10))
		c.draw_rect(Rect2(p + Vector2(1, 1), Vector2(2, 2)), GOLD)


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


func bar(c: CanvasItem, r: Rect2, v: float, m: float, empty := Color8(110, 20, 18)) -> void:
	c.draw_rect(r.grow(1), Color8(8, 7, 10))
	c.draw_rect(r, empty)
	c.draw_rect(Rect2(r.position, Vector2(ceilf(r.size.x * v / m), r.size.y)), Color8(238, 186, 62))
	c.draw_rect(Rect2(r.position, Vector2(ceilf(r.size.x * v / m), 1)), Color8(255, 228, 140))


# ---- 存檔 ----
func save(d: Dictionary) -> void:
	var f := FileAccess.open(SAVE, FileAccess.WRITE)
	f.store_string(JSON.stringify(d))
	f.close()


func load_save() -> Dictionary:
	if not FileAccess.file_exists(SAVE):
		return {}
	var d = JSON.parse_string(FileAccess.get_file_as_string(SAVE))
	return d if d is Dictionary else {}


func clear_save() -> void:
	if FileAccess.file_exists(SAVE):
		DirAccess.remove_absolute(ProjectSettings.globalize_path(SAVE))
