extends Node
## 標題與章節流程

const Stage := preload("res://scripts/stage.gd")
const CH := {"ch1": preload("res://scripts/ch1.gd"), "ch2": preload("res://scripts/ch2.gd"), "ch3": preload("res://scripts/ch3.gd"), "ch4": preload("res://scripts/ch4.gd"), "ch5": preload("res://scripts/ch5.gd")}
const Title := preload("res://scripts/title.gd")
const Town := preload("res://scripts/town.gd")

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
		t.has = playable(G.load_save()) or range(1, G.SLOTS + 1).any(func(n): return playable(G.load_save(n)))
		add_child(t)
		var m: String = await t.pick()
		t.queue_free()
		var d: Dictionary = G.load_save(int(m)) if m.is_valid_int() else {"chapter": m, "start": true}
		while playable(d):
			d = await town(d) if d.get("town", false) else await play(d)
		if loop_once:
			done = true
			return


func playable(d: Dictionary) -> bool:
	return CH.has(d.get("chapter", "")) or d.get("town", false)


## 章節之間的商圈。離開時自動存檔；後面的章節還沒做，就到此為止
func town(save: Dictionary) -> Dictionary:
	var t := Town.new()
	add_child(t)
	var d: Dictionary = await t.run(save)
	t.queue_free()
	if d.get("town", false) or not d.get("start", false):  # 在旅店讀了別的進度
		return d
	if CH.has(d.chapter):
		G.save(d)
		return d
	d.town = true
	G.save(d)
	if not G.turbo:
		var s := Stage.new()
		add_child(s)
		s.dlg.black = 1.0
		G.bgm("")
		await s.dlg.card(["試玩版到此為止", "", "隊伍已經存檔，第六章做好後，從這座城鎮出發"], G.tex("ui/fin"), 4.0)
		s.queue_free()
	return {}


## 玩一章。存檔有兩種：章節開頭（start＝true，帶著隊伍與劇情旗標）和戰鬥中途。回傳下一章的開頭存檔；沒過關回傳空的
func play(save: Dictionary) -> Dictionary:
	stage = Stage.new()
	add_child(stage)
	var ch = CH[save.chapter].new()
	ch.st = stage
	stage.chapter = ch
	if save.get("start", false):
		stage.story = save.get("story", {})
		stage.gold = int(save.get("gold", 0))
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
		next = {"chapter": ch.NEXT, "start": true, "party": team, "story": stage.story, "town": true, "gold": stage.gold + reward(ch.ID)}
		G.save(next)
		await ending(ch)
	else:  # 回標題；「讀取進度」會從這一回合開頭再來
		G.bgm("")
		await stage.dlg.fade(1.0, 1.0)
		await stage.dlg.card([ch.LOST, "", "選「讀取進度」，可以從這一回合重新來過"], null, 2.4)
	stage.queue_free()
	return next


## 過關的酬勞
static func reward(id: String) -> int:
	return 100 + 100 * int(id.substr(2))


func ending(ch) -> void:
	G.bgm("oath")
	var s: Dictionary = stage.stats
	var a := [ch.TITLE + "　完", "%d 回合　擊倒 %d 人　%s" % [stage.turn, s.kill, "全員平安" if s.lost == 0 else "撤退 %d 人" % s.lost]]
	await stage.dlg.card(a + ["", "酬勞 %d 金幣" % reward(ch.ID)], null, 2.6)
	G.bgm("")
