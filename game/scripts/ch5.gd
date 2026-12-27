extends "res://scripts/chapter.gd"
## 第五章：呼嘯高原。循著父親的行蹤上山 → 兩線作戰，趕去石環救菲歐 → 擊敗黃昏會祭司 → 風的封印鬆動，菲歐同行

const DAY := Color(0.97, 0.96, 1.0)
const SUNSET := Color(1.0, 0.80, 0.66)
const NIGHT := Color(0.62, 0.66, 0.98)
const STONE := Vector2i(6, 5)  # 西側孤單的立石：父親十年前留下的刻痕
const GATE := Vector2i(17, 4)
## 援兵：回合 → [兵種, 進場的格子, 從哪個方向走進來, 等級]
const WAVES := {
	4: [["merc", Vector2i(27, 7), Vector2i(1, 0), 9], ["merc", Vector2i(27, 8), Vector2i(1, 0), 9], ["rabble", Vector2i(27, 6), Vector2i(1, 0), 9]],
	6: [["merc", Vector2i(27, 14), Vector2i(1, 0), 9], ["hunter", Vector2i(27, 15), Vector2i(1, 0), 9], ["heavy", Vector2i(27, 13), Vector2i(1, 0), 9], ["rabble", Vector2i(26, 14), Vector2i(1, 0), 9], ["rabble", Vector2i(26, 15), Vector2i(1, 0), 9]],
}

var vs := ""  # 正在和祭司交手的人
var gale: Gale


## 強風：橫過畫面的風線。畫在地圖之上、介面之下
class Gale extends Node2D:
	var power := 0.0
	var goal := 0.0
	var t := 0.0
	var line: Array = []

	func _ready() -> void:
		for i in 34:
			line.append([randf() * 700, randf() * 288, randf_range(50, 150), randf_range(380, 720), randf_range(0.25, 0.7)])

	func _process(d: float) -> void:
		t += d
		power = move_toward(power, goal, d * (1.4 if goal > power else 0.5))
		visible = power > 0.01
		for l in line:
			l[0] += l[3] * d
			if l[0] - l[2] > 520:
				l[0] = randf_range(-60, 0)
				l[1] = randf() * 288
		if visible:
			queue_redraw()

	func _draw() -> void:
		for i in line.size():
			var l: Array = line[i]
			if i > line.size() * power:
				break
			for k in 8:  # 前亮後淡，中段微微上下起伏
				var x: float = l[0] - l[2] * k / 8.0
				draw_rect(Rect2(roundf(x - l[2] / 8), roundf(l[1] + sin(x * 0.02 + i) * 4), ceilf(l[2] / 8), 1), Color(0.92, 1.0, 0.97, l[4] * (1 - k / 8.0)))


func _init() -> void:
	ID = "ch5"
	NEXT = "ch6"
	GOAL = ["勝利：擊敗黃昏會祭司", "失敗：洛恩或菲歐倒下", "每三回合起風：弓箭變近，菲歐變遠", "寶箱兩只。西側有塊孤單的立石"]
	TITLE = "第五章　呼嘯高原"
	LOST = "風停了。石環上的刻紋，一個也沒有留下……"
	NEXT_TITLE = "第六章"


# ---- 上山 ----
func prologue() -> void:
	st.load_map("ch5")
	dress()
	st.dlg.black = 1.0
	st.scene_begin()
	G.bgm("story")
	for a in [["lorn", 5, 15], ["neo", 5, 14], ["gray", 2, 15], ["nicole", 3, 14], ["chip", 4, 16], ["serene", 3, 16]]:
		st.add_unit(a[0], Vector2i(a[1], a[2]))
	st.cam = st.center_of(Vector2i(5, 14))
	await st.dlg.card(["五天後", "王國北境　呼嘯高原"])
	await st.dlg.fade(0.0, 0.8)
	await _say([
		["", "北境的風整年不停。這裡的樹，全都往同一個方向彎。"],
		["chip", "山腳驛站的舊帳本，花了我三枚銀幣。十年前，灰鷹的人在那裡買過半個月的乾糧，然後就上了這片高原。"],
		["lorn", "羊皮紙上寫的遺跡……父親來過這裡。"],
		["gray", "上面什麼都沒有。只有風，和幾塊石頭。"],
		["neo", "父親來過？"],
		["gray", "……聽人說的。"],
		["nicole", "說得倒像親眼見過。"]])
	st.dlg.close()
	await _gust()
	await _say([
		["serene", "站穩！……這風，是一陣一陣來的。"],
		["chip", "驛站的人提過。每隔一陣就有一道大風，風一起，連箭都飛不遠。"]])
	st.dlg.close()
	var w = st.add_unit("warden", Vector2i(9, 11))
	if not st.dlg.skip:
		await w.walk_path(_line(Vector2i(9, 11), Vector2i(9, 14)) + _line(Vector2i(9, 14), Vector2i(7, 14)))
	w.place_at(Vector2i(7, 14))
	await _say([
		["", "一個披白斗篷的人從坡上跌跌撞撞走下來，半邊袖子都是血。"],
		["warden", "別上去……他們在找風門。石環那裡，只剩孫小姐一個人……", "披白斗篷的人"]])
	st.dlg.close()
	if not st.dlg.skip and not G.turbo:
		G.sfx("heal")
		await w.flash(Color8(190, 255, 214), 0.7)
	await _say([
		["serene", "血止住了。您慢慢說，「他們」是誰？"],
		["warden", "旗子上……繡著一輪落日。帶了上百把刀，說要借風的鑰匙。", "披白斗篷的人"],
		["neo", "落日？公爵的家徽是弦月，對不上。"],
		["lorn", "先救人，再問話。灰鷹，上坡！"]])
	await st.dlg.fade(1.0, 0.5)
	st.scene_end()


# ---- 戰鬥 ----
func dress() -> void:
	st.tint.color = DAY
	if gale == null:
		var l := CanvasLayer.new()
		l.layer = 5
		st.add_child(l)
		gale = Gale.new()
		l.add_child(gale)


func _gust(hold := 1.6) -> void:
	if G.turbo or st.dlg.skip:
		return
	gale.goal = 1.0
	G.sfx("gale")
	await G.wait(hold)
	gale.goal = 0.0


func restored() -> void:
	if st.find("fio"):
		st.find("fio").mark = true


func windy(n: int) -> bool:
	return n % 3 == 0


## 起風的回合：弓箭只能射 2 格，菲歐的攻擊力變成 1.5 倍。讀檔、援兵進場後都要重算
func _wind(n: int) -> void:
	for u in st.units:
		var r: Array = DB.CHAR[u.id].rng.duplicate()
		if windy(n):
			if r[0] > 1:
				r[1] = 2
		u.rng = r
		u.boost = 1.5 if u.id == "fio" and windy(n) else 1.0


func setup(team := {}) -> void:
	st.load_map("ch5")
	dress()
	for a in [["lorn", 5, 15, 10], ["neo", 6, 14, 10], ["gray", 4, 15, 9], ["nicole", 3, 15, 9], ["chip", 4, 16, 9], ["serene", 3, 16, 9], ["fio", 17, 6, 9]]:
		if st.absent(a[0], team):
			continue
		var u = st.add_ally(a[0], Vector2i(a[1], a[2]), team, a[3])
		u.train(a[3])
		if u.items.is_empty():
			u.items = ["potion"]
	st.find("fio").items = ["potion2", "potion"]
	st.find("fio").mark = true
	var w = st.add_unit("warden", Vector2i(16, 5))
	w.train(9)
	w.items = ["potion"]
	for e in [["merc", 9, 11, 8, ["potion"]], ["merc", 8, 10, 8, []], ["heavy", 9, 9, 8, ["potion2"]], ["mage", 8, 8, 8, []], ["friar", 9, 7, 8, ["potion2"]],
			["hunter", 14, 12, 8, ["potion"]], ["hunter", 12, 8, 8, []], ["merc", 25, 6, 8, []], ["merc", 25, 7, 8, ["potion"]], ["mage", 27, 7, 8, []], ["dusk", 27, 6, 11, ["potion2"]],
			["rabble", 10, 12, 8, []], ["rabble", 9, 13, 8, ["potion"]], ["rabble", 24, 7, 8, []], ["rabble", 26, 5, 8, []]]:
		var u = st.add_unit(e[0], Vector2i(e[1], e[2]), 1)
		u.train(e[3])
		u.items = e[4]
		u.awake = e[1] >= 24
		u.hold = e[0] in ["hunter", "dusk"]  # 弓手守著崖上的位置；祭司第六回合才上前
		u.way = "gate" if u.awake else "road"
	st.find("dusk").awake = false
	st.add_chest(Vector2i(13, 12), ["bow2"])
	st.add_chest(Vector2i(26, 11), ["lance1"], false, true)


func intro() -> void:
	st.scene_begin()
	st.cam = st.center_of(Vector2i(17, 5))
	await st.dlg.card([], G.tex("ui/ch5"), 0.2)
	await st.dlg.card(["呼嘯高原"], G.tex("ui/ch5"), 1.6)
	G.bgm("tense")
	var dusk = st.find("dusk")
	dusk.place_at(Vector2i(22, 6))
	await st.dlg.fade(0.0, 0.5)
	await _say([
		["dusk", "守風一族的孩子，把門打開。太陽總要下山，擋是擋不住的。", "披紫袍的男人"],
		["fio", "這道門關了一千年。它不認得你。", "白斗篷少女"],
		["dusk", "它認得妳的血。這就夠了。", "披紫袍的男人"],
		["warden", "孫小姐，請退到門邊。我擋得住一陣子。"],
		["fio", "不用退。風快要轉向了，它會站在我們這邊。", "白斗篷少女"]])
	st.dlg.close()
	dusk.place_at(Vector2i(27, 6))
	if not st.dlg.skip:
		await st.pan_to(Vector2i(12, 9), true)
		await G.wait(0.4)
		await st.pan_to(Vector2i(6, 14), true)
	await _say([
		["chip", "彎刀，黑皮甲。跟要塞那晚的私兵，是同一批貨。"],
		["neo", "公爵的兵，替落日的旗子做事。總算有條線，把兩邊連起來了。"],
		["chip", "他們的弓手占了崖上。等風起來再衝，箭就射不到路上。"],
		["lorn", "石環的人聽著！再撐一會，灰鷹馬上到！"]])
	st.scene_end()
	st.cam = st.center_of(Vector2i(6, 14))
	st.dlg.black = 0.0
	await st.hud.goal(GOAL)


func banner(n: int) -> String:
	return "第 %d 回合　%s" % [n, "強風" if windy(n) else "下回合起風" if windy(n + 1) else "我方行動"]


func notice() -> String:
	return "強風：弓箭射程 2 格，菲歐攻擊力 1.5 倍" if windy(st.turn) else "風向變了，下一回合會起強風" if windy(st.turn + 1) else ""


func hint(u) -> String:
	if u == null:
		return "崖上的弓手射程 3 格。先等等，第三回合起風時再衝過去" if st.turn == 1 else "下一回合起強風，弓箭只剩 2 格射程"
	return {"fio": "菲歐怕近身。站在立石之間，讓守風人擋在前面", "warden": "守風人能替三格內的同伴治療", "chip": "奇普能打開東南邊上了鎖的寶箱", "neo": "尼奧跑得最快，可以先趕去石環",
		"lorn": "西側高地有塊孤單的立石，像是有人刻過字", "serene": "瑟琳的聖光不怕重甲", "gray": "葛雷走在最前面，替後面的人擋箭", "nicole": "崖下的窪地裡，有只寶箱"}.get(u.id, "")


func on_turn(n: int) -> void:
	if not st.flags.has("t%d" % n):
		st.flags["t%d" % n] = true
		await _event(n)
	_wind(n)
	gale.goal = 0.32 if windy(n) else 0.0
	if windy(n) and not G.turbo:
		gale.goal = 1.0
		G.sfx("gale")
		await G.wait(1.1)
		gale.goal = 0.32


func _event(n: int) -> void:
	if n == 2:
		await _talk([["fio", "風在轉向。……下一刻，會有一陣大的。"]])
	elif n == 3 and st.find("fio"):
		await _talk([["fio", "來了。風起的時候，它會把力氣借給我。"]])
	if n == 6 and st.find("dusk"):
		st.find("dusk").hold = false
		st.find("dusk").awake = true
		await _talk([["dusk", "太陽要下山了。……讓開，我親自敲門。"]])
	var w: Array = WAVES.get(n, [])
	if w.is_empty():
		return
	st.scene_begin()
	G.sfx("horn")
	for e in w:
		var u = await _enter(e[0], e[1], e[2])
		if u:
			u.train(e[3])
			if n == 4:
				u.way = "gate"
	await _say([["dusk", "火還不夠旺。再添些柴。"]] if n == 4 else [["nicole", "東南邊的路上，又來了一隊。"], ["lorn", "別管人數。先打倒那個穿紫袍的！"]])
	st.scene_end()


func on_act(u) -> void:
	var at_stone: bool = st.dist(u.cell, STONE) == 1
	if u.id == "gray" and at_stone and not st.flags.has("carve") and not st.flags.has("scrape"):
		st.flags["scrape"] = true
		st.story["scrape"] = true
		await _talk([
			["", "葛雷在立石前站了一會，用鐵手套往石面上抹了兩下。"],
			["gray", "……風化得厲害，什麼也看不清。走吧。"]])
	elif u.id == "lorn" and at_stone and not st.flags.has("carve"):
		await _carve(u)
	if not st.flags.has("meet") and u.id == "lorn" and st.find("fio") and st.dist(u.cell, st.find("fio").cell) <= 3:
		st.flags["meet"] = true
		await _talk([
			["fio", "你的胸針……是一隻鷹。", "白斗篷少女"],
			["lorn", "灰鷹傭兵團，洛恩。來幫忙的。"],
			["fio", "風說過會有人來。……它沒說，會來得這麼吵。", "白斗篷少女"]])


## 隱藏：洛恩在西側的立石旁停下
func _carve(lorn) -> void:
	st.flags["carve"] = true
	st.story["carve"] = true
	st.scene_begin()
	await _say([["lorn", "石面被人刮花了。石粉還是新的……底下刻著一隻鷹。" if st.flags.has("scrape") else "這塊石頭上有刻痕……是一隻鷹。"]])
	await st.dlg.card(["鷹的底下，刻著兩個名字", "巴洛　賽爾裘"], null, 2.2)
	await _say([
		["lorn", "父親的名字。旁邊這個賽爾裘，是誰？"],
		["", "石縫裡塞著一只油布包。包的是一把獵刀，刀柄上也刻著鷹。"],
		["lorn", "……藏在這種地方，是打算回來拿的吧。"]])
	var chip = st.find("chip")
	if chip:
		await _say([
			["chip", "好刀。開個價吧。"],
			["lorn", "不賣。借你。"],
			["chip", "……那我欠的，就不只一份人情了。"]])
		chip.equip("dagger1")
		G.sfx("levelup")
		st.dlg.close()
		await st.hud.toast("奇普 換上了巴洛的獵刀　AP +8")
	else:
		lorn.items.append("dagger1")
		G.sfx("chest")
		st.dlg.close()
		await st.hud.toast("洛恩 得到了巴洛的獵刀")
	st.scene_end()


func on_engage(a, t) -> void:
	var foe = a if a.side == 1 else t
	var u = t if a.side == 1 else a
	if foe.id != "dusk":
		return
	vs = u.id
	if st.flags.has("d_" + u.id):
		return
	st.flags["d_" + u.id] = true
	await _talk({
		"lorn": [["dusk", "那枚鷹徽……你是巴洛的兒子。難怪門在發抖。"], ["lorn", "你認識我父親？"], ["dusk", "十年前，他關上了一扇不該關的門。我們只是來把它打開。"]],
		"neo": [["neo", "拿落日當旗子，可不怎麼吉利。"], ["dusk", "日落之後，才看得見真正的天空。"]],
		"nicole": [["nicole", "穿成這樣站在高處，是怕我射不中？"], ["dusk", "不信的人，話總是特別多。"]],
		"chip": [["chip", "貴會的帳，是奧德蘭公爵在付吧？"], ["dusk", "孩子，有些消息，知道了就走不掉。"]],
		"serene": [["serene", "那些受傷的人，你就丟在坡上不管？"], ["dusk", "黑夜裡，每個人都得自己走。"]],
		"gray": [["dusk", "……是你？你居然還活著。"], ["gray", "你認錯人了。"]],
		"fio": [["fio", "把路讓開。這裡的風，不歡迎你。"], ["dusk", "那就讓它再吹大一點。把門，吹開。"]]}.get(u.id, []))


func last_words(u) -> void:
	if u.id == "dusk":
		await _talk([
			["dusk", "……太遲了。你們守的，只是一把外鎖……"],
			["dusk", "另一隊人，早就進了遺跡。黃昏……終究……會來……"]])
		return
	var l: Array = {"lorn": ["lorn", "石環……還沒到……"], "nicole": ["nicole", "……這風，害我偏了半寸。剩下的，交給你們。"], "neo": ["neo", "團長……別停下來，往石環去……"],
		"gray": ["gray", "……這地方，果然不該再來……"], "chip": ["chip", "這筆生意……虧大了……"], "serene": ["serene", "對不起……藥，留給還站著的人……"],
		"fio": ["fio", "風……停了……"], "warden": ["warden", "孫小姐……門，就託付給您了……"]}.get(u.id, [])
	if not l.is_empty():
		await _talk([l])


func on_down(u, _by) -> void:
	if u.id in ["lorn", "fio"]:
		st.result = "lose"
	elif u.id == "dusk":
		st.result = "win"
		G.bgm("")
		if G.turbo:
			return
		gale.goal = 0.0
		for e in st.side(1):
			if e.hp > 0:
				e.leave()
		st.create_tween().tween_property(st.tint, "color", SUNSET, 1.6)
		await G.wait(1.8)


## 東邊來的人攻向石環；守坡道的人只對付從西邊上來的隊伍；其他人找最近的對手
func foe_flow(u) -> Dictionary:
	if u.way == "gate" and st.find("fio"):
		return st.flow(st.find("fio").cell, u.horse)
	var near = null
	for o in st.side(0):
		if u.way == "road" and not o.id in ["fio", "warden"] and (near == null or st.dist(o.cell, u.cell) < st.dist(near.cell, u.cell)):
			near = o
	return st.flow(near.cell, u.horse) if near else {}


func bot_flow(u) -> Dictionary:  # 測試用：菲歐和守風人守在門前，其他人上坡趕過去
	if u.id == "fio":
		return st.flow(Vector2i(15, 5), false)
	if u.id == "warden":
		return st.flow(Vector2i(16, 5), false)
	var d = st.find("dusk")
	return st.flow(d.cell if d and st.turn >= 6 else Vector2i(17, 6), u.horse)


# ---- 戰後：日落，石環 ----
func epilogue() -> void:
	await st.dlg.fade(1.0, 0.8)
	st.load_map("ch5")
	st.scene_begin()
	dress()
	st.tint.color = SUNSET
	gale.goal = 0.0
	var u := {}
	for a in [["fio", 17, 6], ["warden", 17, 4], ["lorn", 16, 6], ["neo", 15, 6], ["nicole", 15, 7], ["serene", 18, 6], ["chip", 16, 7], ["gray", 19, 7]]:
		u[a[0]] = st.add_unit(a[0], Vector2i(a[1], a[2]))
	st.cam = st.center_of(Vector2i(17, 5))
	G.bgm("story")
	await st.dlg.card(["日落時分", "高原上的石環"], null, 1.4)
	await st.dlg.fade(0.0, 1.0)
	await _say([
		["", "最後一個私兵逃下坡的時候，太陽正好碰到地平線。"],
		["fio", "我叫菲歐。守風一族裡，聽得見風的人……大概只剩我了。"],
		["chip", "奇普，專賣消息。看在今天這一仗的份上，算妳半價。"],
		["fio", "半價，是多少風？"],
		["chip", "……這筆生意，恐怕不好談。"]])
	await _say([
		["fio", "（看著洛恩和尼奧）一個劍士，一個騎士。……跟大法師說的一樣。"],
		["lorn", "大法師？"],
		["warden", "族裡的老故事了。三百年前，坡下還有我們的村子。", "守風族長"],
		["warden", "村子遭難的那一夜，有一位劍士和一位騎士路過，替素不相識的人守到了天亮。", "守風族長"]]
		+ ([["lorn", "……老德說的，原來是他們。"]] if st.story.get("ted", false) else []) + [
		["lorn", "他們叫什麼名字？"],
		["warden", "沒有留下。天一亮，就往南走了。", "守風族長"],
		["fio", "大法師說，風到現在，還記得他們的腳步聲。"],
		["neo", "沒留名字，八成也沒收錢。……聽起來，很像某位團長會接的委託。"]])
	await _say([
		["warden", "年輕人，你的胸針，我認得。十年前，也有個別著鷹徽的劍士，走到這道門前。", "守風族長"],
		["lorn", "那是我父親。"],
		["warden", "他們一共三個人。一個劍士，一個學者，還有一個穿重甲的，站得遠遠的，始終沒有報上名字。", "守風族長"],
		["", "誰也沒有說話。風從石環中間穿過，聲音像哨子。"],
		["gray", "……我去四周巡一圈。"]])
	st.dlg.close()
	if not st.dlg.skip:
		u.gray.walk_path(_line(Vector2i(19, 7), Vector2i(23, 7)))
		await G.wait(1.2)
	await _say([["", "尼奧望著父親的背影，把話吞了回去。"]])
	await _say([
		["lorn", "西邊的石頭上，刻著父親和那個學者的名字。賽爾裘。"],
		["warden", "對，學者是叫這個名字。他在這裡問了整整三天，問的全是門的事。", "守風族長"]] if st.story.get("carve", false) else [
		["warden", "學者名叫賽爾裘。他在這裡問了整整三天，問的全是門的事。", "守風族長"]])
	await _say([
		["lorn", "羊皮紙上的「護送學者」……說的就是他。"],
		["nicole", "那扇門後面，到底關著什麼？"]])
	await st.dlg.card(["空、火、水、地、風", "古帝國封住的　五元魔神"], null, 2.4)
	await _say([
		["warden", "古帝國亡國之前，把五元魔神封在五個地方，各由一族看守。我們看守的，是風。", "守風族長"],
		["warden", "百年前門開過一次，是五位英雄重新關上的。", "守風族長"],
		["warden", "這道門只是外鎖。真正的封印，在北邊的風蝕遺跡。", "守風族長"],
		["serene", "那個祭司說，另一隊人早就進了遺跡……"]])
	st.dlg.close()
	if not st.dlg.skip and not G.turbo:
		G.bgm("")
		await _gust(1.8)
	for s in st.world.get_children():  # 刻紋熄滅：換成另一張同樣的地圖
		if s is Sprite2D and s.texture in [G.tex("maps/ch5"), G.tex("maps/ch5_over")]:
			s.texture = G.tex("maps/ch5n" if s.texture == G.tex("maps/ch5") else "maps/ch5n_over")
	await _say([
		["", "北邊傳來一聲長長的呼嘯。石環上的刻紋，一個接一個暗了下去。"],
		["fio", "……風在哭。有人動了封印。"],
		["warden", "菲歐，去吧。能把封印重新關上的，只有守風一族的血。", "守風族長"],
		["fio", "我從來沒離開過高原。外面的風，也會跟我說話嗎？"],
		["lorn", "不知道。不過，我們會跟妳說話。"],
		["nicole", "團長，你偶爾也說得出像樣的話。"],
		["fio", "……那麼，請多指教。"]])
	G.bgm("oath")
	await st.dlg.card(["菲歐　加入了灰鷹"], null, 2.0)
	await st.dlg.fade(1.0, 1.0)
	await _dusk()
	st.scene_end()
	st.tint.color = Color.WHITE


## 當晚：黃昏會的人在門前會合
func _dusk() -> void:
	st.load_map("ch5n")
	st.tint.color = NIGHT
	_light(Vector2(17 * 40 + 20, 4 * 40), 420, Color(0.62, 0.70, 1.0), 0.55)
	st.add_unit("masked", Vector2i(17, 4))
	st.cam = st.center_of(Vector2i(17, 3))
	G.bgm("tense")
	await st.dlg.card(["當天深夜"], null, 1.2)
	await st.dlg.fade(0.0, 0.9)
	await _say([
		["masked", "祭司死了。不過，封印已經鬆開。"],
		["", "石門的橫樑上，坐著一個晃著腳的少女，懷裡抱著沒有臉的人偶。"],
		["", "真可惜。替他縫的人偶，才做到一半呢。", "抱人偶的少女"],
		["", "巴洛的兒子，劍使得如何？", "背大劍的男人"],
		["masked", "像他父親。"],
		["", "那就好。先讓風裡的那位招待他。活著走出來，再輪到我。", "背大劍的男人"],
		["", "夜風掀起三個人的斗篷。內側，都繡著同一輪沉到一半的落日。"]])
	await st.dlg.fade(1.0, 1.4)
