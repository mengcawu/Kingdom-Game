extends SceneTree
## 電腦自動打一章多次，檢查能破關與平衡。godot --headless --path game -s tests/balance.gd -- 次數 [ch1|ch2|ch3|ch4] [起始亂數]
## 後面章節的隊伍，先由電腦打贏前面的章節帶過來


func _initialize() -> void:
	_run()


func _run() -> void:
	await process_frame
	var G = root.get_node("G")
	G.turbo = true
	G.bot = true
	var arg := OS.get_cmdline_user_args()
	var n := int(arg[0]) if arg.size() > 0 else 30
	var id: String = arg[1] if arg.size() > 1 else "ch1"
	var from := int(arg[2]) if arg.size() > 2 else 1
	var win := 0
	var turns := []
	var lose_turns := []
	var lost := {}
	var kills := 0
	var mask := 0
	var lv := []
	for i in n:
		seed(from + i)
		var team := {}
		for pre in ["ch1", "ch2", "ch3", "ch4"]:
			if pre == id:
				break
			for k in 20:
				var a = await _play(pre, team.duplicate(true))
				var won: bool = a[0] == "win"
				if won:
					team = a[1].party()
				a[1].queue_free()
				if won:
					break
		var q = await _play(id, team)
		var st = q[1]
		for k in st.fallen:
			lost[k] = lost.get(k, 0) + 1
		kills += st.stats.kill
		mask += int(st.story.has("mask"))
		if q[0] == "win":
			win += 1
			turns.append(st.turn)
			var p: Dictionary = st.party()
			lv.append("/".join(p.keys().map(func(k): return "%s%d" % [k[0], p[k].lv])))
		else:
			lose_turns.append("%d%s" % [st.turn, "" if st.find("lorn") else "洛恩倒下"])
			if st.turn > 40:
				print("卡住 ", st.units.map(func(u): return [u.id, u.cell, u.hp, u.items.size()]))
		st.queue_free()
		await process_frame
	turns.sort()
	print("%s 勝 %d/%d　過關回合 %s　落敗回合 %s　撤退 %s　平均擊倒 %.1f　撿到蒙面布 %d　過關等級 %s" % [id, win, n, turns, lose_turns, lost, float(kills) / n, mask, lv])
	quit()


func _play(id: String, team: Dictionary) -> Array:
	var st = load("res://scripts/stage.gd").new()
	root.add_child(st)
	var ch = load("res://scripts/%s.gd" % id).new()
	ch.st = st
	st.chapter = ch
	ch.setup(team)
	st.turn_cap = 40  # 電腦卡住就算輸
	return [await st.run(), st]
