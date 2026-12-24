extends Node2D
## 地圖單位：四方向踏步圖（每方向 4 格）與戰鬥數值。待機也原地踏步，全體共用同一個時鐘。

const DIRS := {"down": "front", "up": "back", "left": "side", "right": "right"}
# 著色器裡 COLOR 進來時已經乘過貼圖，不可以再乘一次（會整個變暗）；pow 的 0.9 是統一微調亮
const IDLE_BEAT := 0.28
const WALK_BEAT := 0.15
const STEP := 0.30  # 每走一格的秒數
const SIZE := 1.15  # 人物占滿整格（圖高 38 → 44），腳踩在格子下緣，選取框剛好框住全身
const FEET := 39.0  # 圖裡腳底的 y
const TILE := 40

static var _cache := {}
static var _mat: Shader

var id := ""
var uname := ""
var art := ""  # 用誰的圖；通常就是自己
var side := 0  # 0 我方 1 敵方
var cell := Vector2i.ZERO
var facing := "down"
var sprite := AnimatedSprite2D.new()
var moving := false
var acted := false: set = _set_acted
var awake := false
var hold := false  # 守在原地，有人進入攻擊範圍才動
var items: Array = []
var hp := 1: set = _set_hp
var hp_max := 1
var ap := 1
var dp := 1
var dx := 1
var mv := 1
var hit := 90
var rng: Array = [1, 1]
var lv := 1
var xp := 0
var boss := false
var horse := false
var fly := false
var light := false  # 樹林不減速
var mark := false: set = _set_mark  # 頭上的金色箭頭：倒下就會失敗、又和別人長得像的人
var way := ""  # 敵方的進攻路線（章節自訂）
var bar := Node2D.new()
var wid := ""  # 目前兵器的道具 id（能換兵器的人才有）
var wpn := ""
var wic := ""
var wap := 0


func setup(uid: String, c: Vector2i, s := 0) -> void:
	id = uid
	art = DB.CHAR[uid].get("art", uid) if DB.CHAR.has(uid) else uid
	side = s
	cell = c
	position = Vector2(c * TILE)
	if DB.CHAR.has(uid):
		var d: Dictionary = DB.CHAR[uid]
		uname = d.name
		hp_max = d.hp
		for k in ["ap", "dp", "dx", "mv", "hit", "rng", "lv"]:
			set(k, d[k])
		boss = d.get("boss", false)
		horse = d.get("horse", false)
		fly = d.get("fly", false)
		light = d.get("light", false)
		wid = d.get("wid", "")
		wpn = d.wpn
		wic = d.ic
		wap = d.wap
		hp = hp_max


func _ready() -> void:
	if _mat == null:
		_mat = Shader.new()
		_mat.code = "shader_type canvas_item; uniform float grey=0.0; uniform vec4 flash:source_color=vec4(1.0,1.0,1.0,0.0); uniform float cut=0.0;\n" + G.CRISP + "
void fragment(){ vec4 c=texture(TEXTURE,crisp(UV,TEXTURE_PIXEL_SIZE)); c.rgb=pow(c.rgb/max(c.a,0.01),vec3(0.9)); float g=dot(c.rgb,vec3(0.3,0.55,0.15)); c.rgb=mix(c.rgb,vec3(g)*0.72,grey); c.rgb=mix(c.rgb,flash.rgb,flash.a);
ivec2 p=ivec2(UV/TEXTURE_PIXEL_SIZE); float th=float((p.x*5+p.y*3+(p.x*p.y)%7)%16)/16.0; if(th<cut) c.a=0.0; COLOR=c; }"
	sprite.material = ShaderMaterial.new()
	sprite.material.shader = _mat
	sprite.centered = false
	sprite.scale = Vector2(SIZE, SIZE)
	sprite.position = Vector2(TILE * (1.0 - SIZE) / 2.0, TILE - 1.0 - FEET * SIZE)
	sprite.texture_filter = TEXTURE_FILTER_LINEAR
	sprite.sprite_frames = _frames(art)
	add_child(sprite)
	bar.z_index = 2  # 血條不被垛口、下一列的樹冠蓋住
	bar.draw.connect(_draw_bar)
	add_child(bar)
	face("down")


static func _frames(uid: String) -> SpriteFrames:
	if _cache.has(uid):
		return _cache[uid]
	var fr := SpriteFrames.new()
	fr.remove_animation("default")
	for dir in DIRS:
		fr.add_animation(dir)
		for i in 4:
			fr.add_frame(dir, load("res://assets/units/%s/%s_walk_%s_%d.png" % [uid, uid, DIRS[dir], i]))
	_cache[uid] = fr
	return fr


func _set_acted(v: bool) -> void:
	acted = v
	if sprite.material:
		sprite.material.set_shader_parameter("grey", 1.0 if v else 0.0)


func _set_hp(v: int) -> void:
	hp = clampi(v, 0, hp_max)
	bar.queue_redraw()


func face(dir: String) -> void:
	facing = dir
	sprite.animation = dir


func _process(_delta: float) -> void:
	var beat := WALK_BEAT if moving else IDLE_BEAT
	sprite.frame = 1 if acted and not moving else int(Time.get_ticks_msec() / 1000.0 * Engine.time_scale / beat) % 4
	z_index = 11 + 2 * ceili(position.y / TILE - 0.01)


func _set_mark(v: bool) -> void:
	mark = v
	bar.queue_redraw()


func _draw_bar() -> void:
	if mark:
		for k in 5:
			bar.draw_rect(Rect2(14 + k, -12 + k, 12 - k * 2, 1), Color8(20, 14, 16))
		for k in 4:
			bar.draw_rect(Rect2(16 + k, -11 + k, 8 - k * 2, 1), Color8(255, 214, 92))
	if hp < hp_max and hp > 0:  # 受傷才顯示腳邊小血條
		bar.draw_rect(Rect2(7, 37, 26, 4), Color8(20, 14, 16))
		bar.draw_rect(Rect2(8, 38, 24, 2), Color8(110, 20, 18))
		bar.draw_rect(Rect2(8, 38, ceilf(24.0 * hp / hp_max), 2), Color8(238, 186, 62) if side == 0 else Color8(214, 96, 70))


func place_at(c: Vector2i) -> void:
	cell = c
	position = Vector2(c * TILE)


func walk_path(path: Array) -> void:
	if G.turbo:
		if not path.is_empty():
			place_at(path[-1])
		return
	moving = true
	for c in path:
		var d: Vector2i = c - cell
		face("left" if d == Vector2i.LEFT else "right" if d == Vector2i.RIGHT else "up" if d == Vector2i.UP else "down")
		var tw := create_tween()
		tw.tween_property(self, "position", Vector2(c * TILE), STEP)
		await tw.finished
		cell = c
	moving = false
	face("down")  # 規則：側面與背面只在移動中出現，抵達後一律正面


func flash(col: Color, t := 0.35) -> void:
	if G.turbo:
		return
	var tw := create_tween()
	tw.tween_method(func(v): sprite.material.set_shader_parameter("flash", Color(col, v)), 1.0, 0.0, t)
	await tw.finished


## 倒下：閃白兩下後像沙一樣淡掉
func vanish() -> void:
	if G.turbo:
		return
	G.sfx("down")
	for i in 2:
		await flash(Color.WHITE, 0.14)
	var tw := create_tween()
	tw.tween_method(func(v): sprite.material.set_shader_parameter("cut", v), 0.0, 1.0, 0.45)
	await tw.finished


func _wield(it: String) -> void:
	wid = it
	wpn = DB.ITEM[it].name
	wic = DB.ITEM[it].ic
	wap = DB.ITEM[it].ap


## 換兵器：AP 跟著變，舊的那把收進道具
func equip(it: String) -> void:
	items.append(wid)
	ap += DB.ITEM[it].ap - wap
	_wield(it)


## 頭目敗退：往外跑開，不是倒下
func leave() -> void:
	if G.turbo:
		return
	moving = true
	face("right")
	var tw := create_tween().set_parallel()
	tw.tween_property(self, "position:x", position.x + 130, 0.75)
	tw.tween_property(self, "modulate:a", 0.0, 0.75)
	await tw.finished


func gain(e: int) -> Dictionary:  # 回傳升級增加的數值；沒升級為空
	xp += e
	if xp < 100:
		return {}
	xp -= 100
	lv += 1
	var g: Array = DB.CHAR[id].grow
	var r := {"hp": g[0] + randi() % 3, "ap": g[1] + randi() % 2, "dp": g[2], "dx": g[3]}
	hp_max += r.hp
	hp += r.hp
	ap += r.ap
	dp += r.dp
	dx += r.dx
	return r


## 不經戰鬥直接升到某一級（從後面的章節開始玩時用）：取成長的平均值
func train(to: int) -> void:
	var g: Array = DB.CHAR[id].grow
	var n := maxi(0, to - lv)
	hp_max += n * (g[0] + 1)
	ap += n * g[1] + n / 2
	dp += n * g[2]
	dx += n * g[3]
	lv += n
	hp = hp_max


func to_dict() -> Dictionary:
	return {"id": id, "side": side, "x": cell.x, "y": cell.y, "hp": hp, "hp_max": hp_max, "ap": ap, "dp": dp, "dx": dx, "lv": lv, "xp": xp, "items": items, "awake": awake, "hold": hold, "wid": wid, "way": way}


func from_dict(d: Dictionary) -> void:
	for k in ["hp_max", "ap", "dp", "dx", "lv", "xp"]:
		set(k, int(d[k]))
	hp = int(d.hp)
	items = d["items"]
	awake = d.awake
	hold = d.hold
	way = d.get("way", "")
	if d.get("wid", "") not in ["", wid]:
		_wield(d.wid)
