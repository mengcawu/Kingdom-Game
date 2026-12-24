extends SceneTree
## 有動畫的完整流程（開場 → 戰鬥 → 營火 → 完）：電腦代打、整體加速。godot --headless --path game -s tests/playthrough.gd -- [ch1|ch2]

var G


func _initialize() -> void:
	_run()


func _run() -> void:
	await process_frame
	G = root.get_node("G")
	G.bot = true
	G.speed = 12.0
	seed(5)
	var from: String = OS.get_cmdline_user_args()[0] if OS.get_cmdline_user_args().size() > 0 else "ch1"
	G.save({"chapter": from, "start": true})
	var main = load("res://scripts/main.gd").new()
	process_frame.connect(func(): G.inp.emit({"k": "ok", "mouse": false}))
	main.loop_once = true
	root.add_child(main)
	var t0 := Time.get_ticks_msec()
	var t1 := t0  # 每一章各自計時，整章超過 70 秒才算卡住
	var seen := ""
	while not main.done:
		await process_frame
		if is_instance_valid(main.stage) and main.stage.chapter and main.stage.result != "" and seen != main.stage.chapter.ID:
			seen = main.stage.chapter.ID
			t1 = Time.get_ticks_msec()
			print("%s 結果 %s，第 %d 回合，%.0f 秒" % [seen, main.stage.result, main.stage.turn, (Time.get_ticks_msec() - t0) / 1000.0])
		if Time.get_ticks_msec() - t1 > 70000:
			print("FAIL 卡住")
			quit(1)
			return
	var d: Dictionary = G.load_save()
	print("PASS 回到標題，%.0f 秒，存檔：%s %s" % [(Time.get_ticks_msec() - t0) / 1000.0, d.get("chapter"), d.get("party", {}).keys()])
	G.clear_save()
	quit()
