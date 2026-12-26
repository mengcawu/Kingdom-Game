extends "res://scripts/chapter.gd"
## 第三章：騎士與遺物。劍鞘裡的羊皮紙 → 奇普加入 → 森林裡撐過八回合或擊退薇拉 → 決定前往要塞

const LAST := 8
const DAWN := Color(0.86, 0.90, 1.0)
const FOG := Color(0.74, 0.80, 0.90)
## 援兵：回合 → [兵種, 進場的格子, 從哪個方向走進來, 等級]
const WAVES := {
	3: [["guard", Vector2i(0, 15), Vector2i(-1, 0), 5], ["bowman", Vector2i(0, 14), Vector2i(-1, 0), 5], ["squire", Vector2i(0, 16), Vector2i(-1, 0), 5]],
	5: [["knight", Vector2i(27, 8), Vector2i(1, 0), 6], ["knight", Vector2i(27, 9), Vector2i(1, 0), 6], ["squire", Vector2i(27, 7), Vector2i(1, 0), 6]],
}


func _init() -> void:
	ID = "ch3"
	NEXT = "ch4"
	GOAL = ["勝利：撐過 8 回合，或擊退薇拉", "失敗：洛恩倒下", "樹林會大幅拖慢騎士，奇普不受影響", "寶箱兩只，其中一只上了鎖"]
	TITLE = "第三章　騎士與遺物"
	LOST = "森林裡，灰鷹的旗倒下了……"
	NEXT_TITLE = "第四章"


# ---- 清晨：劍鞘裡的羊皮紙 ----
func prologue() -> void:
	st.load_map("ch3")
	dress()
	st.dlg.black = 1.0
	st.scene_begin()
	G.bgm("story")
	st.add_unit("lorn", Vector2i(11, 10))
	st.add_unit("neo", Vector2i(12, 10))
	st.add_unit("gray", Vector2i(10, 10))
	st.add_unit("nicole", Vector2i(12, 9))
	st.cam = st.center_of(Vector2i(12, 9))
	await st.dlg.card(["次日清晨", "王都西郊的森林"])
	await st.dlg.fade(0.0, 0.8)
	await _say([
		["", "洛恩把父親的行李全攤在地上，想弄清楚匕首是怎麼被偷走的。"],
		["lorn", "行囊沒破，繩結也是我綁的樣子。拿走匕首的人，很清楚它放在哪裡。"],
		["nicole", "昨晚我就想問了。你們之間，有誰手腳不乾淨？"],
		["neo", "這話由你來說，倒是很有份量。……團長，劍鞘的夾層裡，好像有東西。"]])
	await st.dlg.card(["劍鞘的夾層裡", "藏著一張燒掉一半的羊皮紙"], G.tex("ui/paper_big"), 2.4)
	await _say([
		["lorn", "「……於古帝國遺跡……護送學者……酬金……」後面全燒掉了。"],
		["neo", "巴洛叔叔居然藏了這種東西？"],
		["gray", "……那是十年前的委託書。把它燒了。"],
		["lorn", "為什麼？葛雷叔叔，您知道什麼嗎？"],
		["gray", "我只知道，跟那件事扯上關係的人，都沒有好下場。"],
		["nicole", "……先別吵。樹上有人。"]])
	st.dlg.close()
	var chip = st.add_unit("chip", Vector2i(9, 9))
	if not st.dlg.skip and not G.turbo:  # 從樹上跳下來
		var y: float = chip.position.y
		chip.position.y = y - 90
		var tw: Tween = chip.create_tween()
		tw.tween_property(chip, "position:y", y, 0.32).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
		await tw.finished
		G.sfx("swing")
		await G.wait(0.3)
	await _say([
		["chip", "王都懸賞最高的通緝犯，原來躲在這裡。別緊張，我是來談生意的。", "綠斗篷少年"],
		["chip", "騎士團的搜索路線，一百金幣。", "綠斗篷少年"],
		["lorn", "……全團的積蓄，只有八十。"],
		["chip", "那剩下的二十，就記作一份人情。我向來不做虧本的買賣。", "綠斗篷少年"],
		["chip", "奇普，專賣消息。騎士團沿著東邊的大路過來，領頭的是隊長薇拉，全團最難纏的一位。照我的估算，還有半天。"]])
	st.dlg.close()
	if not st.dlg.skip:
		G.bgm("")
		G.sfx("horn")
		await G.wait(1.5)
	await _say([
		["nicole", "這就是八十金幣的「半天」？"],
		["chip", "……這筆算我的疏失。我留下來，直到各位脫身為止。"]])
	await st.dlg.fade(1.0, 0.5)
	st.scene_end()


# ---- 戰鬥 ----
func dress() -> void:
	st.tint.color = DAWN


func setup(team := {}) -> void:
	st.load_map("ch3")
	dress()
	for a in [["lorn", 12, 9, 7], ["neo", 12, 10, 7], ["gray", 13, 9, 7], ["nicole", 10, 10, 5], ["chip", 11, 8, 5]]:
		if st.absent(a[0], team):
			continue
		var u = st.add_ally(a[0], Vector2i(a[1], a[2]), team, a[3])
		if u.items.is_empty():
			u.items = ["potion"]
	for e in [["guard", 20, 8, 5, []], ["guard", 20, 10, 5, ["potion"]], ["knight", 23, 7, 5, ["potion2"]], ["knight", 23, 9, 5, []],
			["knight", 24, 11, 5, []], ["friar", 25, 9, 5, ["potion2"]], ["vera", 26, 8, 8, ["potion2"]],
			["squire", 21, 9, 5, []], ["squire", 22, 7, 5, []], ["squire", 22, 11, 5, ["potion"]], ["squire", 24, 8, 5, []], ["squire", 25, 7, 5, []]]:
		var u = st.add_unit(e[0], Vector2i(e[1], e[2]), 1)
		u.train(e[3])
		u.items = e[4]
		u.awake = true
	st.find("vera").awake = false  # 第四回合起才親自上前
	st.find("vera").hold = true
	st.add_chest(Vector2i(5, 4), ["spear"], false, true)
	st.add_chest(Vector2i(20, 5), ["potion2"])


func intro() -> void:
	st.scene_begin()
	st.cam = st.center_of(Vector2i(24, 9))
	var vera = st.find("vera")
	vera.place_at(Vector2i(21, 9))  # 先站到隊伍前面說話，頭像才不會擋住她
	await st.dlg.card([], G.tex("ui/ch3"), 0.2)
	await st.dlg.card(["騎士與遺物"], G.tex("ui/ch3"), 1.6)
	G.bgm("tense")
	await st.dlg.fade(0.0, 0.5)
	await _say([
		["knight", "隊長，足跡進了林子。裡頭太密，騎士團施展不開。"],
		["vera", "那就慢慢收緊。兩人去西側，把後路封住。刺客一個也不許放走。"]])
	st.dlg.close()
	if not st.dlg.skip:
		await st.pan_to(Vector2i(12, 9), true)
	vera.place_at(Vector2i(26, 8))
	await _say([
		["chip", "這一帶入冬後，近午必定起霧。霧一起，騎士團就只能收隊。"],
		["neo", "也就是說，撐到起霧就行。大約八個回合。"],
		["chip", "他們一進樹林就慢得像在泥裡走。我倒是如履平地。"],
		["lorn", "守住林邊，別追出去。灰鷹，一個都不准少！"]])
	st.scene_end()
	st.cam = st.center_of(Vector2i(12, 9))
	st.dlg.black = 0.0
	await st.hud.goal(GOAL)


func banner(n: int) -> String:
	return "第 %d 回合　最後一回合" % n if n == LAST else "第 %d 回合　再撐 %d 回合" % [n, LAST - n + 1]


func hint(u) -> String:
	if u == null:
		return "不必主動出擊。讓敵人走進樹林，再圍上去打" if st.turn == 1 else "僧侶會替騎士治療，有機會就先解決"
	return {"chip": "奇普能偷相鄰敵人的道具，也能打開上鎖的寶箱。在樹林裡不會變慢", "neo": "尼奧進樹林也會變慢，留在路上比較靈活",
		"gray": "葛雷最耐打，讓他堵住大路", "nicole": "妮可躲在樹林後面放箭，敵人很難靠近", "lorn": "站在樹林裡，敵人比較打不中"}.get(u.id, "")


func on_turn(n: int) -> void:
	if st.flags.has("t%d" % n):
		return
	st.flags["t%d" % n] = true
	if n == 4 and st.find("vera"):
		st.find("vera").hold = false
		st.find("vera").awake = true
	var w: Array = WAVES.get(n, [])
	if w.is_empty() and n != 7:
		return
	st.scene_begin()
	if n == 7:
		await _say([["chip", "風停了。……霧要來了，再撐一下！"] if st.find("chip") else ["lorn", "霧要來了。再撐一下！"]])
	else:
		G.sfx("horn")
		for e in w:
			var u = await _enter(e[0], e[1], e[2])
			if u:
				u.train(e[3])
		if n == 3:
			await _say([["bowman", "西側就位！把他們往大路上趕！"]])
	st.scene_end()


func on_engage(a, t) -> void:
	var foe = a if a.side == 1 else t
	var u = t if a.side == 1 else a
	if foe.id != "vera" or st.flags.has("v_" + u.id):
		return
	st.flags["v_" + u.id] = true
	await _talk({
		"lorn": [["vera", "殺害陛下的刺客，我會親手把你押回王都！"], ["lorn", "我們是被陷害的！"], ["vera", "每個犯人都這麼說。"]],
		"neo": [["neo", "好俐落的騎術。可惜，你追錯了人。"], ["vera", "……巧言令色。"]],
		"nicole": [["nicole", "真正的兇手我親眼見過。隊長想聽，還是只想交差？"], ["vera", "……有話，到法庭上說。"]],
		"gray": [["vera", "重劍葛雷。以你的名聲，何苦替刺客賣命？"], ["gray", "……讓路。"]],
		"chip": [["vera", "又是你。這次賣的是誰的消息？"], ["chip", "這次不賣。這次，欠的是人情。"]]}.get(u.id, []))


func last_words(u) -> void:
	if u.id == "vera":
		await _talk([["vera", "……全員後撤！"], ["vera", "奇怪……刺客的劍法，怎麼會這麼「正」？"]])
		return
	var l: Array = {"lorn": ["lorn", "羊皮紙……還沒弄清楚……"], "nicole": ["nicole", "……我先躲一會。別把我忘在這裡。"],
		"neo": ["neo", "抱歉，團長……我先退到後頭……"], "gray": ["gray", "……走。我來斷後。"], "chip": ["chip", "這筆買賣……虧大了……"]}.get(u.id, [])
	if not l.is_empty():
		await _talk([l])


func on_down(u, _by) -> void:
	if u.id == "lorn":
		st.result = "lose"
	elif u.id == "vera":
		st.story["vera_beaten"] = true
		await _win()


func on_end(n: int) -> void:
	if n < LAST:
		return
	if not G.turbo:
		G.bgm("")
		_fog()
		await G.wait(1.3)
	if st.find("vera"):
		var k: String = "knight" if st.find("knight") else "vera"
		await _talk([["knight", "隊長，霧太濃了！再追下去會走散的！"] if k == "knight" else ["vera", "霧太濃了。再追下去會走散。"], ["vera", "……收隊。"], ["vera", "奇怪……刺客的劍法，怎麼會這麼「正」？"]])
	await _win(false)


func _win(fog := true) -> void:
	st.result = "win"
	G.bgm("")
	if G.turbo:
		return
	for e in st.side(1):
		if e.hp > 0:
			e.leave()
	if fog:
		_fog()
	await G.wait(1.4)


## 起霧：畫面慢慢泛白
func _fog(t := 1.2, a := 0.34) -> void:
	var r := ColorRect.new()
	r.size = Vector2(st.W, st.H) * 40
	r.color = Color(0.80, 0.85, 0.92, 0.0)
	r.z_index = 400
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	st.world.add_child(r)
	r.create_tween().tween_property(r, "color:a", a, t)


func bot_flow(u) -> Dictionary:  # 測試用：奇普和妮可跟在葛雷後面
	var g = st.find("gray") if st.find("gray") else st.find("lorn")
	return st.flow(g.cell + Vector2i(-2, 0), false) if u.id in ["nicole", "chip"] and st.terrain(g.cell + Vector2i(-2, 0))[1] > 0 else {}


# ---- 戰後：霧裡 ----
func epilogue() -> void:
	await st.dlg.fade(1.0, 0.6)
	st.load_map("ch3")
	st.scene_begin()
	st.tint.color = FOG
	_fog(0.01, 0.2)
	st.add_unit("lorn", Vector2i(5, 14))
	st.add_unit("neo", Vector2i(6, 13))
	st.add_unit("nicole", Vector2i(7, 13))
	st.add_unit("chip", Vector2i(6, 14))
	var gray = st.add_unit("gray", Vector2i(4, 14))
	st.cam = st.center_of(Vector2i(5, 13))
	G.bgm("story")
	await st.dlg.card(["森林深處　霧中"], null, 1.3)
	await st.dlg.fade(0.0, 0.8)
	await _say([
		["neo", "號角聲遠了。這回是真的甩開了。"],
		["chip", "那張羊皮紙，能讓我看一眼嗎？看一眼不收錢。"],
		["", "奇普捏著紙角，對著光翻過來又翻過去。"],
		["chip", "這是王宮用的上等羊皮紙。整座王都，用得起的人，兩隻手就數得完。"],
		["lorn", "……父親，你當年究竟接下了什麼？"]])
	st.dlg.close()
	if not st.dlg.skip:
		await st.pan_to(Vector2i(4, 14), true)
		await G.wait(0.6)
	await _say([
		["gray", "……往南走。巴洛的舊部，在山裡守著一座廢棄的要塞。"],
		["neo", "父親從沒提過這個地方。"],
		["gray", "那裡只有灰鷹的人知道。安全。"],
		["lorn", "好。先去那裡，再把這張紙查個清楚。"],
		["nicole", "你呢？人情不是還完了？"],
		["chip", "還有二十金幣的帳沒收。債主跟著欠債的人走，天經地義。"]])
	st.dlg.close()
	if not st.dlg.skip:
		gray.walk_path(_line(gray.cell, Vector2i(2, 14)))
		await G.wait(1.2)
	await st.dlg.fade(1.0, 1.2)
	st.scene_end()
	st.tint.color = Color.WHITE
