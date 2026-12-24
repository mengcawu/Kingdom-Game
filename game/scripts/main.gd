extends Node
## 標題與章節流程

const Stage := preload("res://scripts/stage.gd")
const CH := {"ch1": preload("res://scripts/ch1.gd"), "ch2": preload("res://scripts/ch2.gd"), "ch3": preload("res://scripts/ch3.gd"), "ch4": preload("res://scripts/ch4.gd"), "ch5": preload("res://scripts/ch5.gd")}
const Title := preload("res://scripts/title.gd")

var stage
var loop_once := false  # 測試用：玩到回標題就停
var done := false


func _ready() -> void:
	DisplayServer.window_set_title("灰鷹騎士團")  # project.godot 的 config/name 不改：存檔資料夾跟著它走
	if not OS.get_cmdline_user_args().has("--manual"):
		loop()


func loop() -> void:
	var first := not G.turbo
	while true:
		var t := Title.new()
		t.film = first  # 片頭只在開遊戲時放一次
		first = false
		t.has = CH.has(G.load_save().get("chapter", ""))
		add_child(t)
		var m: String = await t.pick()
		t.queue_free()
		var d: Dictionary = G.load_save() if m == "" else {"chapter": m, "start": true}
		while CH.has(d.get("chapter", "")):
			d = await play(d)
		if loop_once:
			done = true
			return


## 玩一章。存檔有兩種：章節開頭（start＝true，帶著隊伍與劇情旗標）和戰鬥中途。回傳下一章的開頭存檔；沒過關回傳空的
func play(save: Dictionary) -> Dictionary:
	stage = Stage.new()
	add_child(stage)
	var ch = CH[save.chapter].new()
	ch.st = stage
	stage.chapter = ch
	if save.get("start", false):
		stage.story = save.get("story", {})
		await ch.prologue()
		ch.setup(save.get("party", {}))
		await ch.intro()
	else:
		stage.load_map(save.chapter)
		ch.dress()
		stage.restore(save)
		ch.restored()
		stage.cam = stage.center_of(stage.find("lorn").cell)
		stage.resume_acted = save.get("acted", [])
	var r: String = await stage.run()
	var next := {}
	if r == "win":
		var team: Dictionary = stage.party()  # 結尾劇情會換地圖，先把隊伍收起來
		await ch.epilogue()
		next = {"chapter": ch.NEXT, "start": true, "party": team, "story": stage.story}
		G.save(next)
		await ending(ch, CH.has(ch.NEXT))
	else:  # 回標題；「讀取進度」會從這一回合開頭再來
		G.bgm("")
		await stage.dlg.fade(1.0, 1.0)
		await stage.dlg.card([ch.LOST, "", "選「讀取進度」，可以從這一回合重新來過"], null, 2.4)
	stage.queue_free()
	return next


func ending(ch, more: bool) -> void:
	G.bgm("oath")
	var s: Dictionary = stage.stats
	var a := [ch.TITLE + "　完", "%d 回合　擊倒 %d 人　%s" % [stage.turn, s.kill, "全員平安" if s.lost == 0 else "撤退 %d 人" % s.lost]]
	if more:
		await stage.dlg.card(a, null, 2.6)
	else:
		await stage.dlg.card(a + ["", "試玩版到此為止。隊伍已經存檔，%s做好後可以接著玩" % ch.NEXT_TITLE], G.tex("ui/fin"), 5.0)
	G.bgm("")
