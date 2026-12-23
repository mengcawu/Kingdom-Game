extends Node
## 標題與章節流程

const Stage := preload("res://scripts/stage.gd")
const Ch1 := preload("res://scripts/ch1.gd")
const Title := preload("res://scripts/title.gd")

var stage


func _ready() -> void:
	if not OS.get_cmdline_user_args().has("--manual"):
		loop()


func loop() -> void:
	while true:
		var t := Title.new()
		add_child(t)
		var load_it: bool = await t.pick()
		t.queue_free()
		await play(G.load_save() if load_it else {})


func play(save: Dictionary) -> String:
	stage = Stage.new()
	add_child(stage)
	var ch := Ch1.new()
	ch.st = stage
	stage.chapter = ch
	if save.is_empty():
		await ch.prologue()
		ch.setup()
		await ch.intro()
	else:
		stage.load_map("ch1")
		stage.restore(save)
		stage.cam = stage.center_of(stage.find("lorn").cell)
		stage.resume_acted = save.get("acted", [])
	var r: String = await stage.run()
	if r == "win":
		await ch.epilogue()
		G.clear_save()
		await ending(ch)
	else:  # 回標題；「繼續遊戲」會從這一回合開頭再來
		G.bgm("")
		await stage.dlg.fade(1.0, 1.0)
		await stage.dlg.card(["灰鷹的旗，倒在了山道上……", "", "選「繼續遊戲」，可以從這一回合重新來過"], null, 2.4)
	stage.queue_free()
	return r


func ending(_ch) -> void:
	G.bgm("oath")
	var s: Dictionary = stage.stats
	await stage.dlg.card(["第一章　山道　完", "%d 回合　擊倒 %d 人　%s" % [stage.turn, s.kill, "全員平安" if s.lost == 0 else "撤退 %d 人" % s.lost], "", "下一章：王都，慶典之夜"], G.tex("ui/fin"), 5.0)
	G.bgm("")
