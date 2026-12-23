extends SceneTree
## 電腦自動打第一章多次，檢查能破關與平衡。godot --headless --path game -s tests/balance.gd -- 次數


func _initialize() -> void:
	_run()


func _run() -> void:
	await process_frame
	var G = root.get_node("G")
	G.turbo = true
	G.bot = true
	var n := int(OS.get_cmdline_user_args()[0]) if OS.get_cmdline_user_args().size() > 0 else 30
	var win := 0
	var turns := []
	var lost := 0
	var lv := []
	for i in n:
		seed(i + 1)
		var st = load("res://scripts/stage.gd").new()
		root.add_child(st)
		var ch = load("res://scripts/ch1.gd").new()
		ch.st = st
		st.chapter = ch
		ch.setup()
		var r: String = await st.run()
		if r == "win":
			win += 1
			turns.append(st.turn)
			lost += st.stats.lost
			lv.append(st.find("lorn").lv)
		st.queue_free()
		await process_frame
	turns.sort()
	print("勝 %d/%d　回合數 %s　撤退總人次 %d　洛恩等級 %s" % [win, n, turns, lost, lv])
	quit()
