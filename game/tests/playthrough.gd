extends SceneTree
## 有動畫的完整流程（開場 → 戰鬥 → 營火 → 完）：電腦代打、整體加速。godot --headless --path game -s tests/playthrough.gd

var G


func _initialize() -> void:
	_run()


func _run() -> void:
	await process_frame
	G = root.get_node("G")
	G.bot = true
	G.speed = 12.0
	seed(5)
	var main = load("res://scripts/main.gd").new()
	var t0 := Time.get_ticks_msec()
	process_frame.connect(func(): G.inp.emit({"k": "ok", "mouse": false}))
	root.add_child(main)
	while main.stage == null or main.stage.result == "":
		await process_frame
		if Time.get_ticks_msec() - t0 > 80000:
			print("FAIL 卡住：回合 %s" % main.stage.turn)
			quit(1)
			return
	print("戰鬥結果 %s，第 %d 回合，%.0f 秒" % [main.stage.result, main.stage.turn, (Time.get_ticks_msec() - t0) / 1000.0])
	var s = main.stage
	while is_instance_valid(s):
		await process_frame
		if Time.get_ticks_msec() - t0 > 100000:
			print("FAIL 結尾卡住")
			quit(1)
			return
	print("PASS 回到標題，%.0f 秒，存檔已清除：%s" % [(Time.get_ticks_msec() - t0) / 1000.0, G.load_save().is_empty()])
	quit()
