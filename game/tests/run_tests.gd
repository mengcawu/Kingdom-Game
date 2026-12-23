extends SceneTree
## 無畫面測試：godot --headless --path game -s tests/run_tests.gd

var failures := 0


func check(cond: bool, msg: String) -> void:
	if cond:
		print("PASS  ", msg)
	else:
		failures += 1
		printerr("FAIL  ", msg)


func _initialize() -> void:
	_run()


func _run() -> void:
	var map = load("res://scenes/main.tscn").instantiate()
	root.add_child(map)
	await process_frame
	var lorn = map.get_node("Units/Lorn")
	check(lorn.cell == Vector2i(3, 5), "洛恩出生在 (3,5)")
	check(lorn.sprite.sprite_frames.get_frame_count("down") == 4, "走路動畫每方向 4 格")

	var reach: Dictionary = map.compute_reachable(lorn)
	check(reach.has(Vector2i(8, 5)), "道路上 5 格內可到達 (8,5)")
	check(not reach.has(Vector2i(9, 5)), "超過移動力的 (9,5) 不可到達")
	check(not reach.has(Vector2i(6, 9)), "水面 (6,9) 不可進入")
	# 森林每格耗 2 點：(3,6)森林2 + (3,7)森林2 = 4 可到；再進 (3,8)森林 = 6 超過
	check(reach.has(Vector2i(3, 7)), "連續兩格森林（耗 4）可到達 (3,7)")
	check(not reach.has(Vector2i(3, 8)), "第三格森林（耗 6）不可到達 (3,8)")

	map.select_unit(lorn)
	var path: Array = map.path_to(Vector2i(6, 4))
	check(path.size() == 4 and path[-1] == Vector2i(6, 4), "路徑長度 4 且終點正確")
	var ok: bool = await map.request_move(Vector2i(6, 4))
	check(ok, "移動指令被接受")
	check(lorn.cell == Vector2i(6, 4), "移動後位於 (6,4)")
	check(lorn.position == Vector2(6 * map.TILE, 4 * map.TILE), "像素位置對齊格子")
	check(map.state == map.State.IDLE, "移動結束回到待命狀態")
	check(lorn.facing == "down" and lorn.sprite.animation == "down", "抵達後一律轉回正面")
	map.select_unit(lorn)
	map.request_move(Vector2i(5, 4))
	await process_frame
	check(lorn.facing == "left", "移動途中才顯示側面")
	while map.state != map.State.IDLE:
		await process_frame
	check(lorn.facing == "down", "再次抵達後仍是正面")

	var used: Rect2i = lorn.sprite.sprite_frames.get_frame_texture("down", 0).get_image().get_used_rect()
	var foot: float = (used.end.y + lorn.sprite.offset.y) / float(map.TILE)
	check(foot > 0.70 and foot < 0.80, "腳踩在格子約 3/4 高處（%.2f）" % foot)
	var ids := ["lorn", "neo", "gray", "nicole", "chip", "serene", "vera", "brugg", "lucian", "duke", "king", "masked", "dora", "ted", "bandit", "archer", "guard", "knight", "merc", "heavy", "mage", "monk", "bowman", "friar"]
	for id in ids:
		var good := true
		for dir in ["front", "side", "back", "right"]:
			for i in 4:
				var tex: Texture2D = load("res://assets/units/%s/%s_walk_%s_%d.png" % [id, id, dir, i])
				good = good and tex != null and tex.get_size() == Vector2(map.TILE, map.TILE)
		check(good, "%s 的 16 張走路圖都剛好一格" % id)
		# 上半身必須是同一張圖整塊上提 1px，否則踏步時頭髮與輪廓會抖
		var moved := 0
		for dir in ["front", "side", "back", "right"]:
			var stand: Image = load("res://assets/units/%s/%s_walk_%s_1.png" % [id, id, dir]).get_image()
			for i in [0, 2]:
				var step: Image = load("res://assets/units/%s/%s_walk_%s_%d.png" % [id, id, dir, i]).get_image()
				for y in range(1, 28):
					for x in map.TILE:
						var a := stand.get_pixel(x, y)
						var b := step.get_pixel(x, y - 1)
						if a.a != b.a or (a.a > 0 and a != b):
							moved += 1
		check(moved == 0, "%s 踏步時上半身零抖動（差異 %d 像素）" % [id, moved])

	print("\n%d failure(s)" % failures)
	quit(1 if failures > 0 else 0)
