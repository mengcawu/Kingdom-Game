extends Node2D
## 地圖上會動的部分：水面波光、岸邊浪花、雲影、夜裡的燈火與符紋。全部對齊像素格、一格一格地動。

const WATER := """shader_type canvas_item;
// 貼圖是灰階遮罩：值＝離岸距離（像素）×6
float h(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float n(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h(i), h(i + vec2(1, 0)), f.x), mix(h(i + vec2(0, 1)), h(i + vec2(1, 1)), f.x), f.y); }
void fragment() {
	vec2 p = floor(UV / TEXTURE_PIXEL_SIZE);
	float d = texture(TEXTURE, (p + 0.5) * TEXTURE_PIXEL_SIZE).r * 255.0 / 6.0;
	float t = floor(TIME * 7.0) / 7.0;
	vec4 c = vec4(0.0);
	if (d > 0.1) {
		float a = n(vec2(p.x / 19.0 + t * 0.22, p.y / 3.4 + t * 0.10));
		float b = n(vec2(p.x / 13.0 - t * 0.16, p.y / 2.8 + 7.0));
		float w = a * b;
		float zone = smoothstep(0.40, 0.70, n(p / 52.0 + t * 0.05));
		if (w > 0.44) c = vec4(0.62, 0.78, 0.98, 0.20 + 0.28 * zone);
		else if (w > 0.36) c = vec4(0.42, 0.60, 0.92, 0.16 + 0.12 * zone);
		else if (w < 0.07) c = vec4(0.05, 0.10, 0.30, 0.16);
		float s = h(p + floor(TIME * 2.5) * 0.37);
		if (s > 0.9988 && d > 5.0) c = vec4(1.0, 1.0, 1.0, 0.85);
		float edge = 3.2 + 1.7 * sin(TIME * 1.5 + n(p / 17.0) * 9.0);
		if (abs(d - edge) < 0.6 && n(p / 5.0 + 3.0) > 0.42) c = vec4(0.80, 0.90, 1.0, 0.55);
	}
	COLOR = c * vec4(COLOR.rgb, 1.0);
}"""

const CLOUD := """shader_type canvas_item;
uniform vec2 size;
float h(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float n(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h(i), h(i + vec2(1, 0)), f.x), mix(h(i + vec2(0, 1)), h(i + vec2(1, 1)), f.x), f.y); }
void fragment() {
	vec2 p = floor(UV * size / 2.0) * 2.0 + vec2(TIME * 9.0, TIME * 3.0);
	float v = n(p / 210.0) * 0.62 + n(p / 84.0 + 5.0) * 0.28 + n(p / 30.0) * 0.10;
	v += (mod(floor(UV.x * size.x / 2.0) + floor(UV.y * size.y / 2.0), 2.0) - 0.5) * 0.012;
	float k = step(0.56, v) * 0.5 + step(0.60, v) * 0.5;
	COLOR = vec4(0.04, 0.07, 0.16, k * 0.11);
}"""

const COL := {"lamp": Color(1.0, 0.72, 0.34), "window": Color(1.0, 0.62, 0.26), "rune": Color(0.42, 0.95, 0.88)}
static var _sh := {}
var lights: Array = []
var stage


static func shader(k: String, code: String) -> ShaderMaterial:
	if not _sh.has(k):
		_sh[k] = Shader.new()
		_sh[k].code = code
	var m := ShaderMaterial.new()
	m.shader = _sh[k]
	return m


func setup(st, id: String) -> void:
	stage = st
	var w := "res://assets/maps/%s_water.png" % id
	if ResourceLoader.exists(w):
		var s := Sprite2D.new()
		s.centered = false
		s.texture = G.tex("maps/%s_water" % id)
		s.material = shader("water", WATER)
		add_child(s)
	if not id in ["hall", "camp"]:
		var c := ColorRect.new()  # 雲影：從人物和樹頂上一起滑過去，整個畫面在同一片天底下
		c.size = Vector2(st.W, st.H) * 40
		c.mouse_filter = Control.MOUSE_FILTER_IGNORE
		c.material = shader("cloud", CLOUD)
		c.material.set_shader_parameter("size", c.size)
		c.z_index = 90
		add_child(c)
	var f := "res://assets/maps/%s_lights.json" % id
	if FileAccess.file_exists(f):
		lights = JSON.parse_string(FileAccess.get_file_as_string(f))
	if lights:
		var g := Node2D.new()
		g.z_index = 91
		var m := CanvasItemMaterial.new()
		m.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
		m.light_mode = CanvasItemMaterial.LIGHT_MODE_UNSHADED
		g.material = m
		g.draw.connect(_glow.bind(g))
		add_child(g)


func _process(_d: float) -> void:
	for c in get_children():
		if c is Node2D and c.z_index == 91:
			c.queue_redraw()


## 光圈分四階，天越暗越亮；白天只有符紋微微發光
func _glow(g: Node2D) -> void:
	var dark: float = clampf(1.15 - stage.tint.color.get_luminance() * 1.15, 0, 1)
	var t := Time.get_ticks_msec() / 1000.0
	for i in lights.size():
		var l: Array = lights[i]
		var a := dark * 0.16
		if l[3] == "rune":
			a = (0.05 + dark * 0.10) * (0.65 + 0.35 * sin(t * 1.7 + i * 1.3))
		else:
			a *= 1.0 + 0.10 * sin(t * 7.0 + i * 2.1) * sin(t * 3.1 + i)
		if a < 0.008:
			continue
		for k in 4:
			g.draw_circle(Vector2(l[0], l[1]), float(l[2]) * (1.0 - k * 0.24), Color(COL[l[3]], a))
