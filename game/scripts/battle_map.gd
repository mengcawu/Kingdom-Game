extends Node2D
## 戰棋地圖原型：格子地形、點選單位、顯示移動範圍、沿最短路徑移動。

signal unit_moved(unit: Node2D, cell: Vector2i)

const TILE := 40  # 一格剛好站一人；640×360 畫面正好 16×9 格
const MAP_W := 20
const MAP_H := 11

enum Terrain { GRASS, ROAD, FOREST, WATER, ROCK }

const TERRAIN_COST := {
	Terrain.GRASS: 1,
	Terrain.ROAD: 1,
	Terrain.FOREST: 2,
	Terrain.WATER: -1,  # -1 = 無法通過
	Terrain.ROCK: -1,
}

const TERRAIN_COLOR := {
	Terrain.GRASS: Color("5c8a3a"),
	Terrain.ROAD: Color("b89a6a"),
	Terrain.FOREST: Color("2f5e2a"),
	Terrain.WATER: Color("3a6ea5"),
	Terrain.ROCK: Color("6b6b6b"),
}

# 佔位地圖：. 草地  = 道路  T 森林  ~ 水  # 岩石
const LAYOUT := [
	"....TT......~~~.....",
	"...TTT.....~~~~..#..",
	"..........~~~~...##.",
	"====......~~~.......",
	"...=====...=====....",
	".......=====...=====",
	"..TT.......##.......",
	".TTTT.......#...TT..",
	"..TT...........TTT..",
	"......~~~..........#",
	".....~~~~~.........#",
]

enum State { IDLE, SELECTED, MOVING }

var state: State = State.IDLE
var selected: Node2D = null
var reachable: Dictionary = {}  # Vector2i -> 前一格（用來回推路徑）
var hover_cell := Vector2i(-1, -1)
var terrain: Array = []
var camera: Camera2D


func _ready() -> void:
	_build_terrain()
	for u in units():
		u.place_at(u.start_cell)
	_setup_camera()


func _setup_camera() -> void:
	camera = Camera2D.new()
	camera.limit_left = 0
	camera.limit_top = 0
	camera.limit_right = MAP_W * TILE
	camera.limit_bottom = MAP_H * TILE
	camera.position = Vector2(TILE, TILE) / 2
	if not units().is_empty():
		units()[0].add_child(camera)  # 先跟著第一個單位，之後改為跟游標與行動者


func _build_terrain() -> void:
	terrain.clear()
	var keys := {".": Terrain.GRASS, "=": Terrain.ROAD, "T": Terrain.FOREST, "~": Terrain.WATER, "#": Terrain.ROCK}
	for y in MAP_H:
		var row: Array = []
		var line: String = LAYOUT[y]
		for x in MAP_W:
			row.append(keys.get(line[x], Terrain.GRASS))
		terrain.append(row)


func units() -> Array:
	return $Units.get_children()


func in_bounds(c: Vector2i) -> bool:
	return c.x >= 0 and c.y >= 0 and c.x < MAP_W and c.y < MAP_H


func terrain_at(c: Vector2i) -> int:
	return terrain[c.y][c.x]


func move_cost(c: Vector2i) -> int:
	return TERRAIN_COST[terrain_at(c)]


func unit_at(c: Vector2i) -> Node2D:
	for u in units():
		if u.cell == c:
			return u
	return null


func cell_from_pos(p: Vector2) -> Vector2i:
	return Vector2i(floori(p.x / TILE), floori(p.y / TILE))


## 以移動力計算可到達的格子（Dijkstra），回傳 {格子: 前一格}。
func compute_reachable(u: Node2D) -> Dictionary:
	var best := {u.cell: 0}
	var prev := {u.cell: u.cell}
	var frontier: Array = [u.cell]
	while not frontier.is_empty():
		frontier.sort_custom(func(a, b): return best[a] < best[b])
		var cur: Vector2i = frontier.pop_front()
		for d in [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]:
			var n: Vector2i = cur + d
			if not in_bounds(n):
				continue
			var cost := move_cost(n)
			if cost < 0:
				continue
			var other := unit_at(n)
			if other != null and other != u:
				continue
			var total: int = best[cur] + cost
			if total > u.move_range:
				continue
			if not best.has(n) or total < best[n]:
				best[n] = total
				prev[n] = cur
				if not frontier.has(n):
					frontier.append(n)
	return prev


func path_to(target: Vector2i) -> Array:
	var path: Array = []
	if not reachable.has(target):
		return path
	var c := target
	while c != selected.cell:
		path.push_front(c)
		c = reachable[c]
	return path


func select_unit(u: Node2D) -> void:
	selected = u
	reachable = compute_reachable(u)
	state = State.SELECTED
	queue_redraw()


func deselect() -> void:
	selected = null
	reachable = {}
	state = State.IDLE
	queue_redraw()


## 要求選取中的單位移到指定格子；成功開始移動回傳 true。
func request_move(target: Vector2i) -> bool:
	if state != State.SELECTED or not reachable.has(target):
		return false
	var path := path_to(target)
	var u := selected
	state = State.MOVING
	reachable = {}
	queue_redraw()
	await u.walk_path(path, TILE)
	unit_moved.emit(u, u.cell)
	deselect()
	return true


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseMotion:
		var c := cell_from_pos(get_local_mouse_position())
		if c != hover_cell:
			hover_cell = c
			queue_redraw()
	elif event is InputEventMouseButton and event.pressed:
		if event.button_index == MOUSE_BUTTON_RIGHT:
			if state == State.SELECTED:
				deselect()
			return
		if event.button_index != MOUSE_BUTTON_LEFT:
			return
		var c := cell_from_pos(get_local_mouse_position())
		if not in_bounds(c):
			return
		match state:
			State.IDLE:
				var u := unit_at(c)
				if u != null:
					select_unit(u)
			State.SELECTED:
				if c == selected.cell:
					deselect()
				elif reachable.has(c):
					request_move(c)
				else:
					var u := unit_at(c)
					if u != null:
						select_unit(u)
					else:
						deselect()


func _draw() -> void:
	for y in MAP_H:
		for x in MAP_W:
			var r := Rect2(x * TILE, y * TILE, TILE, TILE)
			draw_rect(r, TERRAIN_COLOR[terrain[y][x]])
	for c in reachable.keys():
		draw_rect(Rect2(c.x * TILE, c.y * TILE, TILE, TILE), Color(0.3, 0.55, 1.0, 0.45))
	for y in MAP_H + 1:
		draw_line(Vector2(0, y * TILE), Vector2(MAP_W * TILE, y * TILE), Color(0, 0, 0, 0.25))
	for x in MAP_W + 1:
		draw_line(Vector2(x * TILE, 0), Vector2(x * TILE, MAP_H * TILE), Color(0, 0, 0, 0.25))
	if in_bounds(hover_cell):
		draw_rect(Rect2(hover_cell.x * TILE, hover_cell.y * TILE, TILE, TILE), Color(1, 1, 1, 0.9), false, 2.0)
