extends Node2D
## 戰棋場景：地圖、鏡頭、選取與移動、攻擊、敵方行動。章節內容在 ch*.gd。

const T := 40
const VIEW := Vector2(512, 288)
const Unit := preload("res://scripts/unit.gd")
const Hud := preload("res://scripts/hud.gd")
const Dialog := preload("res://scripts/dialog.gd")
const Battle := preload("res://scripts/battle.gd")
const MapFx := preload("res://scripts/mapfx.gd")
const DIR4 := [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]

var rows: Array = []
var W := 0
var H := 0
var map_id := ""
var world := Node2D.new()
var tint := CanvasModulate.new()
var ground: Image
var marks := Node2D.new()
var units: Array = []
var chests: Array = []  # {cell, items, open, node}
var hud := Hud.new()
var dlg := Dialog.new()
var battle := Battle.new()
var mapfx := MapFx.new()
var cam := Vector2.ZERO
var _pan: Tween
var follow: Node2D = null
var cursor := Vector2i.ZERO
var show_cursor := false
var free_cam := false  # 玩家操作中：可拖曳、可貼邊捲動
var mouse := Vector2(-1, -1)
var range_cells: Dictionary = {}: set = _set_range
var range_from := Vector2i.ZERO  # 範圍從誰身上攤開
var range_t := 0.0
var pick_white := false  # 正在選目標：攻擊範圍也用白底
var aim := Vector2i(-1, -1)  # 敵人出手前，先框住要打的那一格
var gold := 0
var hit_cells: Dictionary = {}
var chapter
var turn := 1
var flags := {}
var result := ""  # win / lose
var stats := {"kill": 0, "lost": 0}
var goal_cells: Dictionary = {}  # 要抵達的格子（金色）
var story := {}  # 跨章節的劇情旗標
var fallen := {}  # 撤退的同伴：下一章帶著原本的等級回來
var reserve := {}  # 還沒到場的同伴
var turn_cap := 0  # 測試用
var resume_acted: Array = []  # 讀中途存檔時，已經行動過的人


func _ready() -> void:
	add_child(world)
	add_child(tint)
	marks.z_index = 1
	marks.material = CanvasItemMaterial.new()
	marks.material.light_mode = CanvasItemMaterial.LIGHT_MODE_UNSHADED  # 選取框與範圍不受夜色影響
	marks.draw.connect(_draw_marks)
	for d in [[hud, 10], [dlg, 15]]:
		var l := CanvasLayer.new()
		l.layer = d[1]
		add_child(l)
		l.add_child(d[0])
	hud.stage = self
	add_child(battle)
	mapfx.st = self
	add_child(mapfx)
	G.drag_cb = func(rel: Vector2):
		if free_cam:
			if _pan:
				_pan.kill()
			cam = _clamp(cam - rel)


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_MOUSE_EXIT:
		mouse = Vector2(-1, -1)


# ---- 地圖與單位 ----
func load_map(id: String) -> void:
	map_id = id
	for c in world.get_children():
		world.remove_child(c)
		if c != marks:
			c.queue_free()
	units.clear()
	chests.clear()
	goal_cells.clear()
	rows = JSON.parse_string(FileAccess.get_file_as_string("res://assets/maps/%s.json" % id))
	H = rows.size()
	W = rows[0].length()
	var g := Sprite2D.new()
	g.centered = false
	g.texture = G.tex("maps/%s" % id)
	ground = g.texture.get_image()
	G.crisp(g)
	world.add_child(g)
	var alive := Node2D.new()
	alive.set_script(preload("res://scripts/mapalive.gd"))
	world.add_child(alive)
	alive.setup(self, id)
	world.add_child(marks)
	var ov: Texture2D = G.tex("maps/%s_over" % id)
	for r in H:  # 第 r 列物件高出自己那格的部分：蓋住站在上一列的人
		var s := Sprite2D.new()
		s.centered = false
		s.texture = ov
		G.crisp(s)
		s.region_enabled = true
		s.region_rect = Rect2(0, r * T * 2, W * T, T * 2)
		s.position = Vector2(0, r * T - T * 2)
		s.z_index = 10 + r * 2
		world.add_child(s)
	cam = Vector2.ZERO


func add_unit(id: String, c: Vector2i, side := 0) -> Unit:
	var u := Unit.new()
	u.setup(id, c, side)
	u.ground = ground
	world.add_child(u)
	units.append(u)
	return u


func add_prop(tex: String, pos: Vector2, z: int) -> Sprite2D:
	var s := Sprite2D.new()
	s.centered = false
	s.texture = G.tex(tex)
	s.position = pos
	s.z_index = z
	G.crisp(s)
	world.add_child(s)
	return s


func add_chest(c: Vector2i, items: Array, open := false, lock := false) -> void:
	var n := add_prop("ui/ic_chest_open" if open else "ui/ic_chest", Vector2(c * T) + Vector2(2, 5), 2)
	chests.append({"cell": c, "items": items, "open": open, "lock": lock, "node": n})


func find(id: String) -> Unit:
	for u in units:
		if u.id == id:
			return u
	return null


func side(s: int) -> Array:
	return units.filter(func(u): return u.side == s)


func unit_at(c: Vector2i) -> Unit:
	for u in units:
		if u.cell == c:
			return u
	return null


func inside(c: Vector2i) -> bool:
	return c.x >= 0 and c.y >= 0 and c.x < W and c.y < H


func terrain(c: Vector2i) -> Array:
	return DB.terrain(rows[c.y][c.x])


# ---- 鏡頭 ----
func _clamp(p: Vector2) -> Vector2:
	return Vector2(clampf(p.x, 0, W * T - VIEW.x), clampf(p.y, 0, H * T - VIEW.y))


func center_of(c: Vector2i) -> Vector2:
	return _clamp(Vector2(c * T) + Vector2(20, 20) - VIEW / 2)


func pan_to(c: Vector2i, force := false) -> void:
	follow = null
	var p := Vector2(c * T) + Vector2(20, 20) - cam
	if G.turbo or not force and Rect2(96, 64, 320, 152).has_point(p):
		return
	await pan_xy(center_of(c))


func pan_xy(to: Vector2) -> void:
	if _pan:
		_pan.kill()
	var tw := create_tween()
	_pan = tw
	tw.tween_property(self, "cam", to, clampf(cam.distance_to(to) / 900.0, 0.12, 0.7)).set_trans(Tween.TRANS_SINE)
	await tw.finished


func screen(c: Vector2i) -> Vector2:
	return Vector2(c * T) + Vector2(20, 20) - cam.round()


func cell_at(p: Vector2) -> Vector2i:
	return Vector2i(((p + cam.round()) / T).floor())


func _set_range(v: Dictionary) -> void:
	range_cells = v
	range_t = 0.0


func _process(delta: float) -> void:
	range_t += delta
	if follow:
		var p := follow.position + Vector2(20, 20)
		var to := _clamp(Vector2(clampf(cam.x, p.x - 352, p.x - 160), clampf(cam.y, p.y - 184, p.y - 104)))
		cam = cam.move_toward(to, 420 * delta)
	elif free_cam and mouse.x >= 0:
		var v := Vector2(int(mouse.x > 498) - int(mouse.x < 14), int(mouse.y > 274) - int(mouse.y < 14))
		if v != Vector2.ZERO:
			cam = _clamp(cam + v * 300 * delta)
			_hover(mouse)
	world.position = -cam.round()
	G.fast_ok = not free_cam
	marks.queue_redraw()


func _hover(p: Vector2) -> void:
	mouse = p
	var c := cell_at(p)
	if inside(c) and c != cursor:
		cursor = c


func _draw_marks() -> void:
	var a := 0.30 + 0.12 * sin(Time.get_ticks_msec() / 1000.0 * 4.5)
	var gc: Color = chapter.GOAL_COL if chapter else Color(1.0, 0.76, 0.20)
	for c in goal_cells:
		marks.draw_rect(Rect2(c.x * T, c.y * T, T, T), Color(gc, a + 0.06))
	for c in goal_cells:
		marks.draw_rect(Rect2(c.x * T + 1, c.y * T + 1, T - 2, T - 2), Color(gc.lightened(0.25), 0.5 + a), false, 2.0)
	_zone(range_cells, Color(0.96, 0.95, 0.90))
	_zone(hit_cells, Color(0.96, 0.95, 0.90) if pick_white else Color(1.0, 0.26, 0.16), 1.0 if pick_white else 1.15)
	if aim.x >= 0:
		for e in [[-1.0, Color(0.06, 0.05, 0.08, 0.8), 3.0], [0.5, Color(0.93, 0.95, 1.0), 1.5]]:
			marks.draw_rect(Rect2(Vector2(aim * T) + Vector2(1, 1) * e[0], Vector2(T, T) - Vector2(2, 2) * e[0]), e[1], false, e[2])
	if show_cursor:  # 四角金扣，平滑地一張一縮
		var g := 1.6 * (0.5 + 0.5 * sin(Time.get_ticks_msec() / 1000.0 * 5.6)) - 0.8
		for q in 4:
			var f := Vector2(q % 2, q / 2)
			marks.draw_set_transform(Vector2(cursor * T) + f * T + (Vector2(1, 1) - f * 2) * g, 0, Vector2(1, 1) - f * 2)
			marks.draw_texture(G.tex("ui/k_cur"), Vector2.ZERO)
		marks.draw_set_transform(Vector2.ZERO)


## 範圍格：整片均勻的半透明白，沒有格線也沒有外框。從人物身上一圈一圈往外攤開，之後慢慢一明一暗
func _zone(cells, col: Color, k := 1.0) -> void:
	var a := k * (0.30 - 0.15 * cos(minf(range_t, 0.6) / 0.6 * PI) * float(range_t < 0.6) + 0.15 * cos((range_t - 0.6) * 2.9) * float(range_t >= 0.6))
	for c in cells:
		if range_t > dist(c, range_from) * 0.022:
			marks.draw_rect(Rect2(c.x * T, c.y * T, T, T), Color(col, a))


func reach(u) -> Dictionary:
	var r := _reach(u, true)
	r.merge(_reach(u, false), true)  # 繞得過去就繞，不從同伴身上穿過
	return r


func _reach(u, through: bool) -> Dictionary:
	var best := {u.cell: 0}
	var prev := {u.cell: u.cell}
	var occ := {}
	for o in units:
		occ[o.cell] = o
	var bucket := [[u.cell]]
	for i in u.mv:
		bucket.append([])
	for d in u.mv + 1:
		for c in bucket[d]:
			if best[c] != d:
				continue
			for q in DIR4:
				var n: Vector2i = c + q
				if not inside(n) or not DB.step(rows[c.y][c.x], rows[n.y][n.x], u.fly):
					continue
				var k := DB.cost(rows[n.y][n.x], u.horse, u.fly, u.light)
				if k < 0 or d + k > u.mv or occ.has(n) and (not through or occ[n].side != u.side):
					continue
				if not best.has(n) or d + k < best[n]:
					best[n] = d + k
					prev[n] = c
					bucket[d + k].append(n)
	return prev


func stops(u, r: Dictionary) -> Dictionary:
	var out := {}
	for c in r:
		var o := unit_at(c)
		if o == null or o == u:
			out[c] = true
	return out


func path(r: Dictionary, to: Vector2i, from: Vector2i) -> Array:
	var p: Array = []
	while to != from:
		p.push_front(to)
		to = r[to]
	return p


func dist(a: Vector2i, b: Vector2i) -> int:
	return absi(a.x - b.x) + absi(a.y - b.y)


func ring(cells: Dictionary, r: Array) -> Dictionary:
	var out := {}
	for c in cells:
		for y in range(-r[1], r[1] + 1):
			for x in range(-r[1], r[1] + 1):
				var n: Vector2i = c + Vector2i(x, y)
				if absi(x) + absi(y) >= r[0] and absi(x) + absi(y) <= r[1] and inside(n) and (terrain(n)[1] >= 0 or unit_at(n)):
					out[n] = true
	return out


## 從目標往外算的路程表（給電腦接近目標用，不管單位擋路）
func flow(to: Vector2i, horse: bool, fly := false, avoid := {}) -> Dictionary:  # avoid：{格子: 額外的代價}
	var best := {to: 0}
	var bucket := {0: [to]}
	var d := 0
	while d < 160:
		for c in bucket.get(d, []):
			if best[c] != d:
				continue
			var k: int = maxi(1, DB.cost(rows[c.y][c.x], horse, fly)) + avoid.get(c, 0)
			for q in DIR4:
				var n: Vector2i = c + q
				if inside(n) and DB.step(rows[c.y][c.x], rows[n.y][n.x], fly) and DB.cost(rows[n.y][n.x], horse, fly) >= 0 and (not best.has(n) or d + k < best[n]):
					best[n] = d + k
					bucket.get_or_add(d + k, []).append(n)
		d += 1
	return best


# ---- 對話 ----
func say(who: String, s: String, label := "") -> void:
	if dlg.skip or G.turbo:
		return
	var u := find(who)
	var o := Vector2(-1, -1)
	if u:
		var p := Vector2(u.cell * T) + Vector2(20, 20) - Vector2(190, 110)  # 說話的人放在畫面左上，右邊留給立繪、下面留給文字
		if follow == null and not Rect2(60, 50, 210, 120).has_point(screen(u.cell)):
			await pan_xy(_clamp(p))
		o = screen(u.cell)
	await dlg.say(who, s, label if label != "" else DB.CHAR[who].name if DB.CHAR.has(who) else DB.NPC.get(who, ""), o)


func scene_begin() -> void:
	show_cursor = false
	dlg.skippable = true
	dlg.skip = false


func scene_end() -> void:
	dlg.close()
	dlg.skippable = false
	dlg.skip = false


# ---- 回合 ----
func run() -> String:
	while result == "":
		await _phase(0)
		if result != "":
			break
		await _phase(1)
		if result == "":
			await chapter.on_end(turn)
		if result != "":
			break
		turn += 1
		if turn_cap > 0 and turn > turn_cap and result == "":
			result = "lose"
	free_cam = false
	show_cursor = false
	hud.hint = ""
	return result


func snapshot() -> Dictionary:
	return {"chapter": chapter.ID, "turn": turn, "flags": flags, "stats": stats, "story": story, "fallen": fallen, "reserve": reserve, "gold": gold, "units": units.map(func(u): return u.to_dict()),
		"chests": chests.map(func(c): return {"x": c.cell.x, "y": c.cell.y, "items": c.items, "open": c.open, "lock": c.lock})}


func restore(d: Dictionary) -> void:
	turn = int(d.turn)
	flags = d.flags
	stats = d.stats
	story = d.get("story", {})
	fallen = d.get("fallen", {})
	reserve = d.get("reserve", {})
	gold = int(d.get("gold", 0))
	for q in d.units:
		add_unit(q.id, Vector2i(q.x, q.y), int(q.side)).from_dict(q)
	for q in d.chests:
		add_chest(Vector2i(q.x, q.y), q.items, q.open, q.get("lock", false))


func _phase(s: int) -> void:
	for u in units:
		u.acted = false
	if s == 0:
		if not G.turbo and resume_acted.is_empty():
			G.save(snapshot())
		await chapter.on_turn(turn)
		if result != "":
			return
	G.bgm(chapter.MUSIC[s])
	await hud.phase(s, turn, chapter.banner(turn).get_slice("　", 1) if s == 0 else "")
	for i in resume_acted.size():
		units[i].acted = resume_acted[i]
	resume_acted = []
	if s == 0 and not G.bot:
		await _player()
	else:
		for u in side(s):
			if is_instance_valid(u) and u.hp > 0 and result == "":
				await _ai(u)
	for u in units:
		u.acted = false


func ready_units() -> Array:
	return side(0).filter(func(u): return not u.acted)


func _player() -> void:
	var first: Array = ready_units()
	if not first.is_empty():
		cursor = first[0].cell
		await pan_to(cursor)
	show_cursor = true
	free_cam = true
	while result == "" and not ready_units().is_empty():
		hud.hint = chapter.hint(null) if turn <= 2 else chapter.notice()
		free_cam = true
		show_cursor = true  # 劇情對話會把選取框關掉，每次都要打開
		var e: Dictionary = await G.inp
		_nav(e)
		if e.k == "ok":
			if e.mouse:
				cursor = cell_at(e.pos).clamp(Vector2i.ZERO, Vector2i(W - 1, H - 1))
			var u := unit_at(cursor)
			if u and u.side == 0 and not u.acted:
				G.sfx("ok")
				await _command(u)
			elif u and u.side == 0:
				G.sfx("ok")
				await hud.status(u, side(0))
			elif u:
				G.sfx("cursor")
				await _inspect(u)
			else:
				G.sfx("ok")
				if await _system():
					break
		elif e.k == "back":  # 跳到下一位還沒行動的同伴
			G.sfx("cursor")
			_next()
	free_cam = false
	show_cursor = false
	hud.hint = ""


## 選取框跳到下一位還沒行動的同伴（從目前這位往後輪）
func _next(from = null) -> void:
	var al := side(0)
	var i := al.find(from if from else unit_at(cursor))
	for k in al.size():
		var u = al[(i + 1 + k + al.size()) % al.size()]
		if not u.acted:
			mouse = Vector2(-1, -1)  # 滑鼠沒動之前不要貼邊捲動、也不要把選取框拉回去
			cursor = u.cell
			pan_to(cursor)  # 不等鏡頭：連按 Esc 才不會漏掉
			return


func _nav(e: Dictionary) -> void:
	if e.k == "hover":
		_hover(e.pos)
	elif e.k == "dir":
		mouse = Vector2(-1, -1)
		cursor = (cursor + e.dir).clamp(Vector2i.ZERO, Vector2i(W - 1, H - 1))
		G.sfx("cursor")
		var p := screen(cursor)
		var c := cam
		c.x += minf(0, p.x - 80) + maxf(0, p.x - 432)
		c.y += minf(0, p.y - 50) + maxf(0, p.y - 238)
		cam = _clamp(c)


func _inspect(u) -> void:
	range_cells = stops(u, reach(u)) if not u.hold else {u.cell: true}
	range_from = u.cell
	hit_cells = ring(range_cells, u.rng)
	for c in range_cells:
		hit_cells.erase(c)
	while true:
		var e: Dictionary = await G.inp
		_nav(e)
		if e.k in ["ok", "back"]:
			if e.k == "ok" and (cell_at(e.pos) if e.mouse else cursor) == u.cell:  # 再點一次：看狀態
				G.sfx("ok")
				await hud.status(u, side(1))
			break
	range_cells = {}
	hit_cells = {}


func _command(u) -> void:
	var home: Vector2i = u.cell
	while true:
		free_cam = true
		var r := reach(u)
		var st := stops(u, r)
		range_from = u.cell
		range_cells = st.duplicate()
		hit_cells = {}
		var threat := ring(st, u.rng)
		for o in side(1):
			if threat.has(o.cell):
				hit_cells[o.cell] = true
		hud.hint = chapter.hint(u) if turn <= 2 else ""
		var to := Vector2i(-1, -1)
		var skip := false
		var strike = null
		while true:
			var e: Dictionary = await G.inp
			_nav(e)
			if e.k == "ok":
				if e.mouse:
					cursor = cell_at(e.pos)
				var foe := unit_at(cursor)
				if foe and foe.side == 1 and DB.in_range(u, dist(foe.cell, u.cell)):  # 站在原地就打得到：直接點敵人
					strike = foe
					to = u.cell
				elif st.has(cursor):
					to = cursor
				break
			if e.k == "back":
				skip = true
				break
		range_cells = {}
		hit_cells = {}
		if skip:  # Esc／右鍵：直接換下一位
			G.sfx("cursor")
			_next(u)
			return
		if to.x < 0:
			G.sfx("cancel")
			cursor = u.cell
			return
		G.sfx("ok")
		free_cam = false
		show_cursor = false
		if to != u.cell:
			follow = u
			await u.walk_path(path(r, to, u.cell))
			follow = null
		await pan_to(u.cell)
		show_cursor = true
		cursor = u.cell
		if await _action(u, strike):
			u.acted = true
			await _open_chest(u)
			await chapter.on_act(u)
			if result == "":
				_next(u)
			return
		u.place_at(home)  # 取消：回到出發點重選
		cursor = home
		await pan_to(home)


func targets(u) -> Array:
	return units.filter(func(o): return o.side != u.side and DB.in_range(u, dist(o.cell, u.cell)))


## 指令：攻擊／魔法／道具／待機，右上角另有狀態。站在原地（再點自己）和移動後都會出現
func _action(u, strike = null) -> bool:
	if strike:
		var t = await _pick(u, targets(u), true, strike)
		if t:
			await attack(u, t)
			return true
	while true:
		var foes := targets(u)
		var thief: bool = DB.CHAR[u.id].has("thief")
		var holy: bool = DB.CHAR[u.id].has("holy")
		var hurt := units.filter(func(o): return holy and o.side == u.side and u.mp >= DB.HEAL_MP and dist(o.cell, u.cell) <= DB.HEAL_RNG and o.hp < o.hp_max)
		var loot := units.filter(func(o): return o.side != u.side and dist(o.cell, u.cell) == 1 and not o.items.is_empty())
		hud.hint = "選擇指令。按右鍵、Esc 或點選單外面可以取消移動" if turn <= 2 else ""
		var m: int = await hud.cross(screen(u.cell), [
			{"ic": "atk", "s": "攻擊", "on": not foes.is_empty()}, {"ic": "steal", "s": "偷竊", "on": not loot.is_empty()} if thief else {"ic": "magic", "s": "治療" if holy else "魔法", "on": not hurt.is_empty()},
			{"ic": "item", "s": "道具", "on": not u.items.is_empty()}, {"ic": "wait", "s": "待機", "on": true}, {"ic": "skill", "s": "狀態", "on": true}], 3 if foes.is_empty() else 0)
		match m:
			-1:
				return false
			0:
				var t = await _pick(u, foes, true)
				if t:
					await attack(u, t)
					return true
			1 when holy:
				var t = await _pick(u, hurt, false, null, func(o): return "治療術 -MP %02d　%s 恢復 %d" % [DB.HEAL_MP, o.uname, mini(DB.heal_amt(u), o.hp_max - o.hp)], DB.HEAL_RNG)
				if t:
					await cast_heal(u, t)
					return true
			1:
				var t = await _pick(u, loot, false, null, func(o): return "偷「%s」　成功率 %d%%" % [DB.ITEM[o.items[0]].name, DB.steal_rate(u, o)])
				if t:
					await steal(u, t)
					return true
			4:
				await hud.status(u, [u])
			2:
				var k: int = await hud.choose(u.items)
				if k >= 0 and DB.ITEM[u.items[k]].has("by"):
					var by: Array = DB.ITEM[u.items[k]].by
					var who := units.filter(func(o): return o.side == u.side and dist(o.cell, u.cell) <= 1 and o.id in by)
					if who.is_empty():
						await hud.toast("要由%s裝備，站到相鄰的格子再用" % "、".join(by.map(func(i): return DB.CHAR[i].name)))
						continue
					await give_weapon(u, who[0], k)
					if who[0] != u:
						return true
				elif k >= 0:
					var mp: bool = DB.ITEM[u.items[k]].has("mp")
					var al := units.filter(func(o): return o.side == u.side and dist(o.cell, u.cell) <= 1 and (o.mp < o.mp_max if mp else o.hp < o.hp_max))
					if al.is_empty():
						await hud.toast("沒有人需要恢復魔力" if mp else "大家都沒有受傷")
						continue
					var t = await _pick(u, al, false)
					if t:
						await use_item(u, t, k)
						return true
			3:
				return true
	return true


## 選目標：滑鼠移上去看預測，點一下攻擊；觸控第一下看預測、第二下攻擊
func _pick(u, list: Array, fight: bool, want = null, tip = null, rad := 1):
	var i := maxi(0, list.find(want))
	for k in list.size():
		if want == null and fight and list[k].hp < list[i].hp:
			i = k
	range_from = u.cell
	pick_white = true
	range_cells = ring({u.cell: true}, u.rng if fight else [0, rad])
	hud.hint = ""
	var got = null
	while true:
		cursor = list[i].cell
		await pan_to(cursor)
		if fight:
			hud.forecast = {"a": u, "t": list[i]}
		elif tip:
			hud.hint = tip.call(list[i])
		var e: Dictionary = await G.inp
		if e.k == "dir":
			i = posmod(i + (1 if e.dir.x + e.dir.y > 0 else -1), list.size())
			G.sfx("cursor")
		elif e.k == "back":
			G.sfx("cancel")
			break
		elif e.k == "hover" or e.k == "ok" and e.mouse:
			var c := cell_at(e.pos)
			var hitk := -1
			for k in list.size():
				if list[k].cell == c:
					hitk = k
			if hitk >= 0 and hitk != i:
				i = hitk
				G.sfx("cursor")
			elif e.k == "ok" and hitk == i:
				got = list[i]
				break
			elif e.k == "ok" and hud.forecast_rect().has_point(e.pos):
				got = list[i]
				break
			elif e.k == "ok":
				G.sfx("cancel")
				break
		elif e.k == "ok":
			got = list[i]
			break
	hud.forecast = {}
	hud.hint = ""
	pick_white = false
	hit_cells = {}
	range_cells = {}
	if got:
		G.sfx("ok")
	return got


func _system() -> bool:
	while true:
		var m: int = await hud.cross(VIEW / 2, [{"ic": "goal", "s": "任務", "on": true}, {"ic": "config", "s": "設定", "on": true}, {"ic": "save", "s": "存檔", "on": true}, {"ic": "end", "s": "結束回合", "on": true}], 3)
		match m:
			-1:
				return false
			0:
				await hud.goal(chapter.GOAL, true)
				return false
			1:
				while true:
					var k: int = await hud.cross(VIEW / 2, [{"ic": "music", "s": "音樂" + ("開" if G.music else "關"), "on": true}, {}, {}, {"ic": "anim", "s": "戰鬥動畫" + ("開" if G.anim else "關"), "on": true}], 0)
					if k == 0:
						G.toggle_music()
					elif k == 3:
						G.anim = not G.anim
					else:
						break
			2:
				G.save(snapshot_mid())
				await hud.toast("已存檔")
				return false
			3:
				if await hud.ask("neo" if find("neo") else "lorn", "還有 %d 個人沒有行動。要結束這一回合嗎？" % ready_units().size()):
					return true
				return false
	return false


func snapshot_mid() -> Dictionary:
	var d := snapshot()
	d["acted"] = units.map(func(u): return u.acted)
	return d


# ---- 行動結算 ----
func attack(a, t) -> void:
	await chapter.on_engage(a, t)
	t.awake = true
	a.awake = true
	var ta := terrain(a.cell)
	var tt := terrain(t.cell)
	var d := dist(a.cell, t.cell)
	var ally = a if a.side == 0 else t
	var foe = t if a.side == 0 else a
	var hp := {0: ally.hp, 1: foe.hp}
	var hp0 := hp.duplicate()
	var blows: Array = []
	var dealt := 0
	for p in [[a, t, ta, tt], [t, a, tt, ta]]:
		if hp[p[0].side] <= 0 or blows.size() == 1 and not DB.in_range(p[0], d):
			break
		var b := {"side": p[0].side, "hit": randi() % 100 < DB.hit_rate(p[0], p[1], p[3], p[2]), "crit": false, "dmg": 0}
		if b.hit:
			var r := DB.damage(p[0], p[1], p[2], p[3])
			b.dmg = randi_range(r[0], r[1])
			b.crit = randi() % 100 < 5
			if b.crit:
				b.dmg = int(b.dmg * 1.5)
			hp[p[1].side] = maxi(0, hp[p[1].side] - b.dmg)
			if p[0].side == 0:
				dealt += b.dmg
		b.hp = hp.duplicate()
		blows.append(b)
	if G.anim and battle.can(ally) and battle.can(foe):
		await _dim(1.0, 0.2)
		hud.hide_all = true
		await battle.play(ally, foe, blows, chapter.battle_bg(foe.cell), hp0)
		hud.hide_all = false
		await _dim(0.0, 0.2)
	elif G.anim and not G.turbo:
		show_cursor = false
		await pan_to(t.cell)
		for b in blows:
			await mapfx.blow(ally if b.side == 0 else foe, foe if b.side == 0 else ally, b)
	else:
		show_cursor = false
		for b in blows:
			var v = foe if b.side == 0 else ally
			G.sfx("hit" if b.hit else "miss")
			hud.pop(screen(v.cell), str(b.dmg) if b.hit else "落空", G.RED if b.hit else G.PAPER)
			await v.flash(Color8(200, 30, 20) if b.hit else Color.WHITE, 0.3)
			await G.wait(0.25)
	hud.hide_all = false
	ally.hp = hp[0]
	foe.hp = hp[1]
	var dead = ally if ally.hp <= 0 else foe if foe.hp <= 0 else null
	if dead:
		if dead.boss or dead.side == 0:
			await chapter.last_words(dead)
		if chapter.flees(dead):
			await dead.leave()
		else:
			await dead.vanish()
		units.erase(dead)
		if dead.side == 0:
			dead.hp = dead.hp_max
			if not DB.CHAR[dead.id].has("guest"):
				fallen[dead.id] = dead.to_dict()
		stats["kill" if dead.side == 1 else "lost"] += 1
	if ally.hp > 0 and dealt > 0:
		if dead == foe and not foe.items.is_empty() and ally.items.size() < 8:
			ally.items.append(foe.items[0])
			G.sfx("chest")
			await hud.toast("%s 得到了%s" % [ally.uname, DB.ITEM[foe.items[0]].name])
		var e := DB.exp_gain(ally, foe, mini(dealt, hp0[1]), dead == foe)
		var up: Dictionary = ally.gain(e)
		var pay: int = DB.gold(foe) if dead == foe else 0
		gold += pay
		await hud.reward(ally, e, pay)
		if not up.is_empty():
			G.sfx("levelup")
			await hud.levelup(ally, up)
	if dead:
		await chapter.on_down(dead, ally if dead.side == 1 else foe)
		dead.queue_free()


## 地圖變暗、變亮，分四階，像翻頁一樣俐落
func _dim(to: float, sec: float) -> void:
	if G.turbo:
		return
	var from := dlg.black
	for i in 4:
		dlg.black = lerpf(from, to, (i + 1) / 4.0)
		await G.wait(sec / 4)


## 治療一律演在地圖上：聖光從天上照到受傷的人身上，不進戰鬥畫面
func cast_heal(u, t) -> void:
	var v: int = mini(DB.heal_amt(u), t.hp_max - t.hp)
	u.mp -= DB.HEAL_MP
	if G.anim and not G.turbo:
		await mapfx.heal(u, t, v)
	else:
		t.hp += v
		G.sfx("heal")
		hud.pop(screen(t.cell), "+%d" % v, G.GREEN)
		await t.flash(Color8(255, 240, 180), 0.5)
		await G.wait(0.3)
	if u.side == 0:
		var e := clampi(int(60.0 * v / t.hp_max), 8, 30)
		var up: Dictionary = u.gain(e)
		await hud.reward(u, e, 0)
		if not up.is_empty():
			G.sfx("levelup")
			await hud.levelup(u, up)


func use_item(u, t, k: int) -> void:
	var it: Dictionary = DB.ITEM[u.items[k]]
	u.items.remove_at(k)
	var v := mini(it.mp, t.mp_max - t.mp) if it.has("mp") else mini(it.heal, t.hp_max - t.hp)
	G.sfx("heal")
	if it.has("mp"):
		t.mp += v
	else:
		t.hp += v
	hud.pop(screen(t.cell), "+%d" % v, Color8(120, 190, 250) if it.has("mp") else G.GREEN)
	await t.flash(Color.WHITE, 0.5)
	await G.wait(0.3)


func steal(u, t) -> void:
	if randi() % 100 < DB.steal_rate(u, t):
		var it: String = t.items.pop_front()
		u.items.append(it)
		G.sfx("chest")
		await hud.toast("得手！%s 偷到了%s" % [u.uname, DB.ITEM[it].name])
		var up: Dictionary = u.gain(20)
		await hud.reward(u, 20, 0)
		if not up.is_empty():
			G.sfx("levelup")
			await hud.levelup(u, up)
	else:
		G.sfx("miss")
		await hud.toast("失手了，%s 有了防備" % t.uname)
	t.awake = true


func give_weapon(u, t, k: int) -> void:
	var it: String = u.items[k]
	u.items.remove_at(k)
	var d: int = t.gear_diff(it)
	t.equip(it)
	G.sfx("ok")
	await hud.toast("%s 換上了%s　%s %+d" % [t.uname, DB.ITEM[it].name, DB.effect(DB.ITEM[it])[0], d])


func _open_chest(u) -> void:
	for c in chests:
		if c.cell == u.cell and not c.open and u.hp > 0:
			if c.lock and not DB.CHAR[u.id].has("thief"):
				G.sfx("cancel")
				await hud.toast("寶箱上了鎖，要奇普才打得開")
				continue
			c.open = true
			c.node.texture = G.tex("ui/ic_chest_open")
			G.sfx("chest")
			u.items.append_array(c.items)
			await hud.toast("打開寶箱，%s 得到了%s ×%d" % [u.uname, DB.ITEM[c.items[0]].name, c.items.size()])


# ---- 電腦行動 ----
func _ai(u) -> void:
	var r := reach(u)
	var st := stops(u, r)
	var foes := side(1 - u.side)
	var home: Dictionary = chapter.bot_flow(u) if u.side == 0 else {}  # 測試用：我方要去的地方
	if foes.is_empty() and home.is_empty():
		return
	var pot: int = range(u.items.size()).filter(func(i): return DB.ITEM[u.items[i]].has("heal")).pop_front() if u.items.any(func(i): return DB.ITEM[i].has("heal")) else -1
	if u.side == 0 and u.hp < u.hp_max * 0.45 and pot >= 0:
		await use_item(u, u, pot)
		u.acted = true
		return
	if DB.CHAR[u.id].has("holy") and u.mp >= DB.HEAL_MP and await _ai_heal(u, r, st, foes):
		return
	var best := -999.0
	var to: Vector2i = u.cell
	var tgt = null
	if u.side == 1 and not u.hold:
		for c in st:  # 有空隙就直接衝進去
			if chapter.breach(c):
				await pan_to(u.cell)
				follow = u
				await u.walk_path(path(r, c, u.cell))
				follow = null
				u.acted = true
				await chapter.on_breach(u)
				return
	var post: int = st.keys().map(func(c): return home.get(c, 0)).min()  # 測試用：守位置的章節，只從離崗位最近的格子出手
	for c in st:
		if u.hold and c != u.cell and not u.awake or chapter.BOT_POST and home.get(c, 0) > post:
			continue
		for t in foes:
			var d := dist(c, t.cell)
			if not DB.in_range(u, d):
				continue
			var dm := DB.damage(u, t, terrain(c), terrain(t.cell))
			var v: float = dm[1] * DB.hit_rate(u, t, terrain(t.cell), terrain(c)) / 100.0 + (60 if dm[0] >= t.hp else 0) + terrain(c)[4] * 0.25
			if DB.in_range(t, d) and dm[0] < t.hp:
				v -= DB.damage(t, u, terrain(t.cell), terrain(c))[1] * 0.4
			for o in foes:  # 弓手避免貼近別人
				if u.rng[0] > 1 and dist(c, o.cell) == 1:
					v -= 6
			v -= dist(c, u.cell) * 0.05
			v -= home.get(c, 0) * 1.2
			if v > best:
				best = v
				to = c
				tgt = t
	for c in st:  # 測試用：能走到目的地就先走
		if chapter.ID == "ch2" and u.id == "lorn" and home.get(c, 1) == 0:
			to = c
			tgt = null
			best = 999.0
	if tgt == null and best < 999.0:
		var near: int = foes.map(func(t): return dist(t.cell, u.cell)).min() if not foes.is_empty() else 0
		if not u.awake and u.side == 1 and near > u.mv + 4 or u.hold:
			return
		u.awake = true
		var f: Dictionary = home if u.side == 0 else chapter.foe_flow(u)
		if f.is_empty():
			var goal = foes[0]
			for t in foes:
				if dist(t.cell, u.cell) < dist(goal.cell, u.cell):
					goal = t
			f = flow(goal.cell, u.horse, u.fly)
		for c in st:
			if f.get(c, 999) < f.get(to, 999):
				to = c
	if to != u.cell:
		await pan_to(u.cell)
		follow = u
		await u.walk_path(path(r, to, u.cell))
		follow = null
	if tgt:
		await pan_to(u.cell)
		aim = tgt.cell
		G.sfx("cursor")
		await G.wait(0.4)
		aim = Vector2i(-1, -1)
		await attack(u, tgt)
	if is_instance_valid(u) and u.hp > 0:
		u.acted = true
		if u.side == 0:
			await _open_chest(u)
			await chapter.on_act(u)


## 僧侶：施法距離內有人體力低於七成就先治療，沒有才照一般方式攻擊
func _ai_heal(u, r: Dictionary, st: Dictionary, foes: Array) -> bool:
	var t = null
	var to: Vector2i = u.cell
	var best := -999.0
	for o in side(u.side):
		if o.hp >= o.hp_max * 0.7:
			continue
		for c in st:
			var d := dist(c, o.cell) if o != u else 0
			if d > DB.HEAL_RNG:
				continue
			var v: float = (1.0 - float(o.hp) / o.hp_max) * 100 + minf(5, foes.map(func(f): return dist(f.cell, c)).min()) * 3
			if v > best:
				best = v
				t = o
				to = c
	if t == null:
		return false
	u.awake = true
	await pan_to(u.cell)
	if to != u.cell:
		follow = u
		await u.walk_path(path(r, to, u.cell))
		follow = null
	aim = t.cell
	await G.wait(0.35)
	aim = Vector2i(-1, -1)
	await cast_heal(u, t)
	u.acted = true
	if u.side == 0:
		await _open_chest(u)
		await chapter.on_act(u)
	return true


## 下一章的隊伍：在場的、撤退的、還沒到場的，都補滿體力帶走
func party() -> Dictionary:
	var out := {}
	for id in fallen:  # 倒下的人要到教堂復活，才能再上場
		fallen[id]["down"] = true
	out.merge(fallen)
	out.merge(reserve)
	for u in side(0):
		u.hp = u.hp_max
		u.mp = u.mp_max
		if not DB.CHAR[u.id].has("guest"):  # 只幫一場的人不帶走
			out[u.id] = u.to_dict()
	return out


## 倒下還沒復活的人：這一章不上場，名字繼續留在名單裡
func absent(id: String, team: Dictionary) -> bool:
	if team.get(id, {}).get("down", false):
		fallen[id] = team[id]
		return true
	return false


## 把隊伍名單裡的人放上地圖；名單裡沒有就用新的
func add_ally(id: String, c: Vector2i, team: Dictionary, lv: int) -> Unit:
	var u := add_unit(id, c)
	if team.has(id):
		u.from_dict(team[id])
	else:
		u.train(lv)
		u.items = ["potion"]
	u.awake = false
	u.hold = false
	return u
