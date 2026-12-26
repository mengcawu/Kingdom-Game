extends Node2D
## 人物在地圖上要最跳：提高彩度與反差，外面多加四分之一像素的黑邊（地景一律沒有黑框）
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
var mp := 0: set = _set_mp
var mp_max := 0
var cls := ""
var promoted := false
var boost := 1.0  # 章節給的攻擊倍率（強風時的菲歐）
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
var foot := Node2D.new()  # 蓋過鞋底的草
var ground: Image  # 這張地圖的地面圖；腳邊的草直接取那個位置的顏色
var _blades: Array = []
var _bcell := Vector2i(-99, -99)
var wid := ""  # 目前兵器的道具 id（能換兵器的人才有）
var wpn := ""
var wic := ""
var wap := 0
var aid := ""  # 防具，同上
var arm := ""
var adp := 0


func setup(uid: String, c: Vector2i, s := 0) -> void:
	id = uid
	art = DB.CHAR[uid].get("art", uid) if DB.CHAR.has(uid) else uid
	side = s
	cell = c
	position = Vector2(c * TILE)
	if DB.CHAR.has(uid):
		var d: Dictionary = DB.CHAR[uid]
		uname = d.name
		cls = d.cls
		mp_max = d.get("mp", 0)
		mp = mp_max
		aid = d.get("aid", "")
		arm = d.arm
		adp = d.adp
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
		_mat.code = "shader_type canvas_item; uniform float grey=0.0; uniform vec4 flash:source_color=vec4(1.0,1.0,1.0,0.0); uniform float cut=0.0; uniform float pop=1.20;\n" + G.CRISP + "
void fragment(){ vec4 c=texture(TEXTURE,crisp(UV,TEXTURE_PIXEL_SIZE)); c.rgb=c.rgb/max(c.a,0.01); vec2 e=TEXTURE_PIXEL_SIZE*0.25; float n=max(max(texture(TEXTURE,crisp(UV+vec2(e.x,0.0),TEXTURE_PIXEL_SIZE)).a,texture(TEXTURE,crisp(UV-vec2(e.x,0.0),TEXTURE_PIXEL_SIZE)).a),max(texture(TEXTURE,crisp(UV+vec2(0.0,e.y),TEXTURE_PIXEL_SIZE)).a,texture(TEXTURE,crisp(UV-vec2(0.0,e.y),TEXTURE_PIXEL_SIZE)).a)); float g=dot(c.rgb,vec3(0.3,0.55,0.15)); c.rgb=clamp(mix(vec3(g),c.rgb,pop),0.0,1.0); c.rgb=mix(c.rgb,c.rgb*c.rgb*(3.0-2.0*c.rgb),0.45)*1.06+0.012; c.rgb=mix(c.rgb,vec3(g)*0.72,grey); c.rgb=mix(c.rgb,flash.rgb,flash.a);
c.rgb*=mix(vec3(1.0),vec3(0.80,0.84,0.70),smoothstep(0.74,1.0,UV.y)*0.6); ivec2 p=ivec2(UV/TEXTURE_PIXEL_SIZE); float th=float((p.x*5+p.y*3+(p.x*p.y)%7)%16)/16.0; c.rgb=mix(vec3(0.045,0.030,0.040),c.rgb,c.a); c.a=max(c.a,n); if(th<cut) c.a=0.0; COLOR=c; }"
	sprite.material = ShaderMaterial.new()
	sprite.material.shader = _mat
	sprite.centered = false
	sprite.scale = Vector2(SIZE, SIZE)
	sprite.position = Vector2(TILE * (1.0 - SIZE) / 2.0, TILE - 1.0 - FEET * SIZE)
	sprite.texture_filter = TEXTURE_FILTER_LINEAR
	sprite.sprite_frames = _frames(art)
	add_child(sprite)
	foot.draw.connect(_draw_foot)
	add_child(foot)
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
	queue_redraw()
	bar.queue_redraw()


func _set_mp(v: int) -> void:
	mp = clampi(v, 0, mp_max)


func face(dir: String) -> void:
	facing = dir
	sprite.animation = dir


## 腳下的影子：往右下拉長的落影，加上貼著鞋底的一圈暗。方向和地圖上的樹、房子一致
func _draw() -> void:
	if hp <= 0:
		return
	var c := Color(0.02, 0.04, 0.10, 0.30)
	for e in [[24.0, 36.5, 15.0, 4.5], [20.5, 37.5, 11.0, 3.0]]:
		if fly:
			e = [22.0, 38.0, 11.0, 3.0]
		for k in range(-5, 6):
			var y: float = e[1] + k
			var q: float = 1.0 - pow(k / e[3], 2)
			if q > 0:
				var w := roundf(e[2] * sqrt(q))
				draw_rect(Rect2(roundf(e[0] - w), floorf(y), w * 2, 1), c)


func _draw_foot() -> void:
	if ground == null or moving or fly or hp <= 0:
		return
	if _bcell != cell:
		_bcell = cell
		_blades.clear()
		for x in range(7, 34):
			var p := cell * TILE + Vector2i(x, 39)
			if p.y + 1 >= ground.get_height() or p.x >= ground.get_width() or p.x < 0 or p.y < 0:
				continue
			var g := ground.get_pixelv(p)
			if g.g < g.r * 1.12 or g.g < g.b * 1.5:  # 只有草地才會長上來
				continue
			var n := absi((p.x * 7919 + p.y * 104729) % 9)
			for j in [0, 1, 2, 2, 3, 3, 4, 1, 5][n]:
				_blades.append([Vector2(x, 39 - j), g.darkened(0.28 - j * 0.09) if j < 3 else g.lightened(0.06 * j - 0.08)])
	for b in _blades:
		foot.draw_rect(Rect2(b[0], Vector2.ONE), b[1])


func _process(_delta: float) -> void:
	foot.visible = not moving
	if _bcell != cell and not moving:
		foot.queue_redraw()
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


func walk_path(path: Array, step := STEP) -> void:
	if G.turbo:
		if not path.is_empty():
			place_at(path[-1])
		return
	moving = true
	for c in path:
		var d: Vector2i = c - cell
		face("left" if d == Vector2i.LEFT else "right" if d == Vector2i.RIGHT else "up" if d == Vector2i.UP else "down")
		var tw := create_tween()
		tw.tween_property(self, "position", Vector2(c * TILE), step)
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
	var d: Dictionary = DB.ITEM[it]
	if d.has("dp"):
		aid = it
		arm = d.name
		adp = d.dp
		return
	wid = it
	wpn = d.name
	wic = d.ic
	wap = d.ap


## 換上之後 AP／DP 會差多少
func gear_diff(it: String) -> int:
	return DB.ITEM[it].ap - wap if DB.ITEM[it].has("ap") else DB.ITEM[it].dp - adp


func can_wear(it: String) -> bool:
	return id in DB.ITEM[it].get("by", [])


## 換兵器或防具：數值跟著變，舊的那件收進道具
func equip(it: String) -> void:
	var old := wid if DB.ITEM[it].has("ap") else aid
	if old != "":
		items.append(old)
	if DB.ITEM[it].has("ap"):
		ap += gear_diff(it)
	else:
		dp += gear_diff(it)
	_wield(it)


## 轉職：換稱號，能力一次提高；回傳增加的數值
func promote() -> Dictionary:
	var p: Array = DB.PROMO[id]
	promoted = true
	cls = p[0]
	var r := {"hp": p[1], "mp": p[2], "ap": p[3], "dp": p[4], "dx": p[5], "mv": p[6]}
	hp_max += r.hp
	mp_max += r.mp
	ap += r.ap
	dp += r.dp
	dx += r.dx
	mv += r.mv
	hp = hp_max
	mp = mp_max
	return r


func _mp_grow(n: int) -> int:
	return (4 + int(promoted) * 2) * n if mp_max > 0 else 0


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
	var r := {"hp": g[0] + randi() % 3, "ap": g[1] + randi() % 2, "dp": g[2], "dx": g[3], "mp": _mp_grow(1)}
	hp_max += r.hp
	hp += r.hp
	mp_max += r.mp
	mp += r.mp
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
	mp_max += _mp_grow(n)
	hp = hp_max
	mp = mp_max


func to_dict() -> Dictionary:
	return {"id": id, "side": side, "x": cell.x, "y": cell.y, "hp": hp, "hp_max": hp_max, "ap": ap, "dp": dp, "dx": dx, "lv": lv, "xp": xp, "items": items, "awake": awake, "hold": hold, "wid": wid, "aid": aid, "mp": mp, "mp_max": mp_max, "promoted": promoted, "way": way}


func from_dict(d: Dictionary) -> void:
	for k in ["hp_max", "ap", "dp", "dx", "lv", "xp"]:
		set(k, int(d[k]))
	hp = int(d.hp)
	items = d["items"]
	awake = d.awake
	hold = d.hold
	way = d.get("way", "")
	promoted = d.get("promoted", false)
	if promoted:
		cls = DB.PROMO[id][0]
		mv = DB.CHAR[id].mv + DB.PROMO[id][6]
	mp_max = int(d.get("mp_max", mp_max + _mp_grow(maxi(0, lv - DB.CHAR[id].lv))))  # 舊存檔沒有魔力：照等級補
	mp = int(d.get("mp", mp_max))
	for k in ["wid", "aid"]:
		if d.get(k, "") not in ["", get(k)]:
			_wield(d[k])
