extends Node2D
## 地圖單位：讀取 40×40（剛好一格）四方向踏步圖（每方向 4 格：抬左腳、站、抬右腳、站），沿路徑逐格移動。
## 待機時也原地踏步；全體共用同一個時鐘，所以步伐整齊。

@export var unit_id := "lorn"
@export var display_name := ""
@export var start_cell := Vector2i.ZERO
@export var move_range := 5
@export var step_time := 0.30  # 每走一格的秒數

const DIRS := {"down": "front", "up": "back", "left": "side", "right": "right"}
const IDLE_BEAT := 0.28  # 待機踏步每拍秒數（量自參考影片）
const WALK_BEAT := 0.15  # 移動時每拍秒數：走一格換兩拍
const FOOT_OFFSET := -9  # 往上提約 1/4 格：腳在格子約 3/4 高處，人看起來站在格子中間

var cell := Vector2i.ZERO
var facing := "down"
var sprite: AnimatedSprite2D
var moving := false


func _ready() -> void:
	sprite = AnimatedSprite2D.new()
	sprite.centered = false
	sprite.offset = Vector2(0, FOOT_OFFSET)
	sprite.sprite_frames = _build_frames()
	add_child(sprite)
	face("down")


func _build_frames() -> SpriteFrames:
	var frames := SpriteFrames.new()
	frames.remove_animation("default")
	for dir in DIRS:
		frames.add_animation(dir)
		frames.set_animation_loop(dir, true)
		for i in 4:
			var path := "res://assets/units/%s/%s_walk_%s_%d.png" % [unit_id, unit_id, DIRS[dir], i]
			frames.add_frame(dir, load(path))
	return frames


func face(dir: String) -> void:
	facing = dir
	sprite.animation = dir


func _process(_delta: float) -> void:
	var beat := WALK_BEAT if moving else IDLE_BEAT
	sprite.frame = int(Time.get_ticks_msec() / 1000.0 / beat) % 4


func place_at(c: Vector2i, tile := 40) -> void:
	cell = c
	position = Vector2(c * tile)


func walk_path(path: Array, tile := 40) -> void:
	moving = true
	for c in path:
		var d: Vector2i = c - cell
		if d == Vector2i.LEFT:
			face("left")
		elif d == Vector2i.RIGHT:
			face("right")
		elif d == Vector2i.UP:
			face("up")
		else:
			face("down")
		var tw := create_tween()
		tw.tween_property(self, "position", Vector2(c * tile), step_time)
		await tw.finished
		cell = c
	moving = false
	face("down")  # 規則：側面與背面只在移動中出現，抵達後一律正面
