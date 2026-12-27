extends "res://scripts/chapter.gd"
## 第四章：灰鷹的誓言。逃到要塞、瑟琳加入 → 夜裡守住大門十回合或擊退盧西安 → 天亮時立誓 → 公爵城館

const LAST := 10
const DUSK := Color(1.0, 0.84, 0.74)
const NIGHT := Color(0.72, 0.75, 0.98)
const DAWN := Color(1.0, 0.92, 0.84)
const LINE := [Vector2i(11, 8), Vector2i(12, 8)]  # 大門內側：敵人踩上去就失守
const BARREL := Vector2i(21, 2)
const LADDERS := {3: 6, 6: 16}  # 回合 → 雲梯架在哪一欄
## 援兵：回合 → [兵種, 進場的格子, 等級, 路線]；都從南邊的山路上來
const WAVES := {
	3: [["merc", Vector2i(5, 19), 7, "climb"], ["merc", Vector2i(6, 19), 7, "climb"], ["rabble", Vector2i(8, 19), 7, ""]],
	5: [["heavy", Vector2i(8, 19), 9, ""], ["heavy", Vector2i(9, 19), 9, ""], ["rabble", Vector2i(7, 19), 8, ""], ["rabble", Vector2i(6, 19), 8, ""]],
	6: [["merc", Vector2i(17, 19), 9, "climb"], ["merc", Vector2i(16, 19), 9, "climb"], ["mage", Vector2i(8, 19), 9, ""]],
	8: [["merc", Vector2i(6, 19), 9, "climb"], ["merc", Vector2i(8, 19), 9, ""], ["archer", Vector2i(9, 19), 9, ""], ["rabble", Vector2i(7, 19), 9, ""]],
}
const MAX_FOES := 17

var vs := ""  # 正在和盧西安交手的人


func _init() -> void:
	ID = "ch4"
	NEXT = "ch5"
	GOAL = ["勝利：守住大門 10 回合，或擊敗盧西安", "失敗：敵人踏進大門內側（紅色格子），或洛恩倒下", "弓手站上城牆，命中會提高", "地窖裡有寶箱兩只。那只舊酒桶，似乎有些來歷"]
	TITLE = "第四章　灰鷹的誓言"
	LOST = "要塞的大門，終究沒能守住……"
	NEXT_TITLE = "第五章"
	BOT_POST = true
	GOAL_COL = Color(0.92, 0.26, 0.16)
	MUSIC = ["escape", "enemy"]


# ---- 傍晚：廢棄要塞 ----
func prologue() -> void:
	st.load_map("ch4")
	st.tint.color = DUSK
	_rampart()
	st.dlg.black = 1.0
	st.scene_begin()
	G.bgm("story")
	var lorn = st.add_unit("lorn", Vector2i(11, 7))
	st.add_unit("neo", Vector2i(12, 7))
	st.add_unit("nicole", Vector2i(10, 7))
	st.add_unit("chip", Vector2i(10, 8))
	var gray = st.add_unit("gray", Vector2i(13, 7))
	var serene = st.add_unit("serene", Vector2i(7, 4))
	st.cam = st.center_of(Vector2i(11, 6))
	await st.dlg.card(["三天後　傍晚", "南方山中　廢棄的要塞"])
	await st.dlg.fade(0.0, 0.8)
	await _say([
		["", "十年前散去的灰鷹舊部，在這裡留下了家。如今守著城牆的，多半是他們的遺孀和孩子。"],
		["neo", "城牆比我想的還結實。父親，這裡是誰選的？"],
		["gray", "……巴洛。他說，人總得留個回得去的地方。"]])
	st.dlg.close()
	if not st.dlg.skip:
		await serene.walk_path(_line(Vector2i(7, 4), Vector2i(7, 6)) + _line(Vector2i(7, 6), Vector2i(11, 6)))
	serene.place_at(Vector2i(11, 6))
	await _say([
		["serene", "巴洛叔叔的兒子……你長得跟他好像。", "白袍少女"],
		["lorn", "大家都這麼說。"],
		["serene", "但他不會一進門就把傷口藏起來。把手伸出來，我幫你包紮。", "白袍少女"]])
	st.dlg.close()
	if not st.dlg.skip and not G.turbo:
		G.sfx("heal")
		await lorn.flash(Color8(226, 214, 255), 0.7)
	await _say([
		["serene", "我叫瑟琳。父親跟著巴洛叔叔走了一輩子，我在神殿學了治療術，回來照顧大家。"],
		["neo", "團長，你的耳朵紅了。"],
		["lorn", "……是夕陽。"]])
	await st.dlg.card(["洛恩攤開那張羊皮紙", "角落裡，留著燒掉一半的家徽"], G.tex("ui/paper_big"), 2.2)
	await _say([
		["serene", "這是……奧德蘭公爵家的徽章。"],
		["serene", "父親生前說過，十年前巴洛叔叔接了公爵的委託，回來之後，整個人都變了。"],
		["lorn", "攝政大臣？那天在慶典上，對我們點頭的那個人？"]])
	if st.story.get("mask", false):
		await st.dlg.card(["妮可把蒙面布上的扣環", "放到家徽旁邊。同樣的弦月"], G.tex("ui/cloth_big"), 2.2)
		await _say([["nicole", "……看來，買兇的人找到了。"]])
	await _say([
		["neo", "等等。如果委託人是公爵，那陷害我們的……"],
		["gray", "別亂猜。沒有證據的話說出口，會害死要塞裡所有人。"],
		["", "庭院裡，誰也沒有再開口。"]])
	st.dlg.close()
	if not st.dlg.skip:
		gray.walk_path(_line(gray.cell, Vector2i(15, 7)))
		await G.wait(0.8)
	await st.dlg.fade(1.0, 0.8)
	st.scene_end()


# ---- 戰鬥 ----
func dress() -> void:
	st.tint.color = NIGHT
	for y in st.H:
		for x in st.W:
			if st.rows[y][x] == "l":
				_light(Vector2(x * 40 + 20, y * 40 - 4), 300, Color(1.0, 0.74, 0.40), 0.62)
	_light(Vector2(19 * 40 + 40, 3 * 40 + 20), 210, Color(1.0, 0.72, 0.42), 0.45)
	_rampart()
	for c in LINE:
		st.goal_cells[c] = true


## 垛口畫在牆頂的人前面，看起來才像站在牆後
func _rampart() -> void:
	for x in st.W:
		if st.rows[9][x] != "^":
			continue
		for k in 2:
			var s: Sprite2D = st.add_prop("maps/ch4", Vector2(x * 40 + 1 + k * 20, 9 * 40 + 27), 30)
			s.region_enabled = true
			s.region_rect = Rect2(s.position, Vector2(14, 15))


func _ladder(x: int) -> void:
	var r: String = st.rows[10]
	st.rows[10] = r.substr(0, x) + "h" + r.substr(x + 1)
	st.add_prop("ui/ladder", Vector2(x * 40 + 7, 9 * 40 + 18), 30)


func restored() -> void:
	for n in LADDERS:
		if st.flags.has("t%d" % n):
			_ladder(LADDERS[n])


func setup(team := {}) -> void:
	st.load_map("ch4")
	dress()
	for a in [["lorn", 12, 8, 9], ["neo", 11, 7, 9], ["gray", 11, 9, 8], ["nicole", 9, 9, 7], ["chip", 13, 7, 7], ["serene", 12, 7, 7]]:
		if st.absent(a[0], team):
			continue
		var u = st.add_ally(a[0], Vector2i(a[1], a[2]), team, a[3])
		u.train(a[3])  # 前面出場少的人，等級至少補到這裡
		if u.items.is_empty():
			u.items = ["potion"]
	for e in [["bandit", 8, 15, 7, []], ["merc", 9, 15, 7, []], ["merc", 7, 16, 7, ["potion2"]], ["merc", 8, 17, 7, []], ["bandit", 14, 15, 7, ["potion"]],
			["archer", 6, 16, 7, []], ["archer", 13, 15, 7, ["potion"]], ["mage", 8, 18, 7, ["potion2"]], ["friar", 7, 18, 7, []], ["lucian", 10, 16, 10, ["potion2"]],
			["rabble", 10, 14, 7, []], ["rabble", 9, 16, 7, []], ["rabble", 12, 14, 7, ["potion"]]]:
		var u = st.add_unit(e[0], Vector2i(e[1], e[2]), 1)
		u.train(e[3])
		u.items = e[4]
		u.awake = true
	st.find("lucian").awake = false  # 第七回合才親自上前
	st.find("lucian").hold = true
	st.add_chest(Vector2i(18, 2), ["bow1"])
	st.add_chest(Vector2i(19, 2), ["potion2", "potion2"])


func intro() -> void:
	st.scene_begin()
	st.cam = st.center_of(Vector2i(12, 7))
	await st.dlg.card([], G.tex("ui/ch4"), 0.2)
	await st.dlg.card(["灰鷹的誓言"], G.tex("ui/ch4"), 1.6)
	if not st.dlg.skip:
		G.bgm("")
		for i in 2:
			G.sfx("bell")
			await G.wait(0.9)
	G.bgm("tense")
	await st.dlg.fade(0.0, 0.5)
	await _say([
		["nicole", "山下有火把。少說二十人，打扮像山賊。"],
		["neo", "像而已。那一身彎刀和硬弓，是軍用的貨色。"]])
	st.dlg.close()
	if not st.dlg.skip:
		await st.pan_to(Vector2i(8, 17), true)
		await G.wait(0.4)
	await _say([
		["lucian", "裝成山賊，就要像山賊的樣子。門破之後，一個活口也別留。", "黑甲男子"],
		["merc", "是，盧西安大人。"]])
	st.dlg.close()
	if not st.dlg.skip:
		await st.pan_to(Vector2i(12, 7), true)
	await _say([
		["chip", "這裡不是只有你們知道嗎？消息是怎麼走漏的？"],
		["gray", "……"],
		["", "尼奧看了父親一眼，什麼都沒說。"],
		["serene", "孩子們都躲進主屋了。地窖裡有藥，還有舊部留下的弓，用得上就拿去。"],
		["serene", "只有角落那只酒桶別碰。巴洛叔叔說過，那是留給他兒子的。等得夠久，就會有人來。"],
		["lorn", "……之後再說。天亮之前，誰也不准踏進這道門！"]])
	st.scene_end()
	st.cam = st.center_of(Vector2i(12, 8))
	st.dlg.black = 0.0
	await st.hud.goal(GOAL)


func banner(n: int) -> String:
	return "第 %d 回合　最後一回合" % n if n == LAST else "第 %d 回合　再守 %d 回合" % [n, LAST - n + 1]


func hint(u) -> String:
	if u == null:
		return "門洞只有兩格寬，兩個人就能擋住。敵人踩上紅色格子就失守" if st.turn == 1 else "留一、兩個人在門後，隨時準備補位"
	return {"serene": "瑟琳能替三格內的同伴治療，但攻擊只打得到相鄰的敵人", "nicole": "妮可站在城牆上射箭更準。上下城牆要走兩側的階梯", "gray": "葛雷最耐打，讓他堵在門洞裡",
		"neo": "尼奧能隔著一個人刺出去，站在葛雷後面也打得到", "chip": "奇普腳程快，可以先去地窖開寶箱", "lorn": "洛恩倒下就輸了。受傷時退到瑟琳旁邊"}.get(u.id, "")


func on_turn(n: int) -> void:
	if st.flags.has("t%d" % n):
		return
	st.flags["t%d" % n] = true
	await _ted(n)
	if n == 7 and st.find("lucian"):
		st.find("lucian").hold = false
		st.find("lucian").awake = true
		await _talk([["lucian", "一群廢物。……讓開，我親自來。"]])
	var w: Array = WAVES.get(n, [])
	if w.is_empty():
		return
	st.scene_begin()
	G.sfx("horn")
	if LADDERS.has(n):
		var x: int = LADDERS[n]
		await st.pan_to(Vector2i(x, 10), true)
		G.sfx("hit")
		_ladder(x)
		await G.wait(0.6)
		await _say([["merc", "雲梯架好了！上牆！"], ["neo", "他們要從%s牆翻進來！分個人過去！" % ("西" if x < 12 else "東")] if st.find("neo") else ["lorn", "他們要翻牆！分個人過去！"]] if n == 3 else [["merc", "東邊也架上去！"]])
		st.dlg.close()
	for e in w:
		if st.side(1).size() >= MAX_FOES:
			break
		var u = await _enter(e[0], e[1], Vector2i(0, 1))
		if u:
			u.train(e[2])
			u.way = e[3]
	if n == 5:
		await _say([["lucian", "交出那張羊皮紙，就饒了要塞裡的婦孺！"], ["lorn", "……他們連羊皮紙的事都知道。"]])
		if st.find("neo"):
			await _say([["neo", "……只有我們幾個人，知道這件事。"]])
		await _say([["serene", "那兩個重甲兵，刀劍很難傷到。讓我來，聖光擋不住的！"] if st.find("serene") else ["lorn", "重甲兵……別硬拚，圍上去打！"]])
	st.scene_end()


## 隱藏：洛恩在酒桶旁待滿一整回合，老德就會出現
func _ted(n: int) -> void:
	var lorn = st.find("lorn")
	if st.flags.has("ted") or int(st.flags.get("barrel", -1)) != n - 1 or lorn == null or st.dist(lorn.cell, BARREL) != 1:
		return
	st.flags["ted"] = true
	st.story["ted"] = true
	st.scene_begin()
	await st.pan_to(lorn.cell, true)
	var at := Vector2i(-1, -1)
	for c in [Vector2i(20, 3), Vector2i(20, 2), Vector2i(21, 3), Vector2i(20, 4), Vector2i(21, 4)]:
		if st.unit_at(c) == null and at.x < 0:
			at = c
	G.sfx("chest")
	var ted = st.add_unit("ted", at)
	await ted.flash(Color.WHITE, 0.5)
	await _say([
		["ted", "……等得住的人，才配拿好東西。巴洛的兒子，總算來了。", "戴羽帽的老人"],
		["lorn", "你是誰？從哪裡進來的？"],
		["ted", "流浪的老德，賣些買不到的東西。這只酒桶底下，有條你父親年輕時挖的地道。拿來偷酒的。"],
		["ted", "他當年把劍押在我這裡抵酒債。債，他早就還清了，劍卻再也沒來拿。"]])
	await st.dlg.card(["灰鷹之劍", "巴洛年輕時的佩劍"], G.tex("ui/sword_big"), 2.4)
	await _say([
		["lorn", "這是……父親的劍。多少錢？"],
		["ted", "我只賣，不送。價錢是一句話：你打算拿它做什麼？"],
		["lorn", "守住門後的人。"],
		["ted", "……跟他當年說的，一模一樣。成交。"],
		["ted", "這句話，我們這一行的祖師爺也聽過一次。是個年輕劍士，身旁跟著一位騎士，兩個人湊不出一枚銀幣。"],
		["lorn", "他買到劍了嗎？"],
		["ted", "買到了。後來的事，你往北走，自然會有人說給你聽。"]])
	st.dlg.close()
	if not G.turbo:
		await ted.flash(Color.WHITE, 0.4)
	st.units.erase(ted)
	ted.queue_free()
	lorn.equip("hawk")
	G.sfx("levelup")
	await st.hud.toast("洛恩 換上了灰鷹之劍　AP +10")
	st.scene_end()


func on_act(u) -> void:
	if u.id == "lorn" and not st.flags.has("ted") and st.dist(u.cell, BARREL) == 1 and int(st.flags.get("barrel", -1)) < 0:
		st.flags["barrel"] = st.turn
		await _talk([["lorn", "桶子底下……有風？"]])
	elif u.id == "lorn" and st.dist(u.cell, BARREL) != 1:
		st.flags.erase("barrel")


func on_engage(a, t) -> void:
	var foe = a if a.side == 1 else t
	var u = t if a.side == 1 else a
	if foe.id != "lucian":
		return
	vs = u.id
	if st.flags.has("l_" + u.id):
		return
	st.flags["l_" + u.id] = true
	await _talk({
		"lorn": [["lucian", "巴洛的兒子。你父親也喜歡擋在別人前面。"], ["lorn", "那就讓你看看，灰鷹怎麼擋！"]],
		"neo": [["neo", "這手劍法，不是山賊學得來的。貴府的家教不錯。"], ["lucian", "……話多的人，通常死得早。"]],
		"nicole": [["nicole", "穿得這麼講究來當山賊，也算難得。"], ["lucian", "眼睛太利，不是好事。"]],
		"chip": [["chip", "公爵私兵的指揮官，盧西安。這消息，我免費奉送給大家。"], ["lucian", "……你不能活著離開這裡。"]],
		"serene": [["serene", "門後都是婦人和孩子！"], ["lucian", "我接到的命令，沒有寫例外。"]],
		"gray": [["lucian", "……你站錯邊了吧，葛雷。"], ["gray", "少說話。出劍。"]]}.get(u.id, []))


func flees(u) -> bool:
	return u.id == "lucian" and vs != "gray"


func last_words(u) -> void:
	if u.id == "lucian":
		if vs == "gray":
			await _talk([["lucian", "葛雷……你……說好的……"], ["gray", "閉嘴。"], ["", "葛雷又補上一劍。盧西安再也沒有說話。"]])
		else:
			await _talk([["lucian", "……撤！羊皮紙，遲早會回到公爵大人手上。"]])
		return
	var l: Array = {"lorn": ["lorn", "門……不能讓他們……進來……"], "nicole": ["nicole", "……箭用完了。剩下的，交給你們。"], "neo": ["neo", "團長……門口，得有人補上……"],
		"gray": ["gray", "……還不到，我倒下的時候……"], "chip": ["chip", "這份人情……越欠越大了……"], "serene": ["serene", "對不起……我先到主屋裡……孩子們，我來守……"]}.get(u.id, [])
	if not l.is_empty():
		await _talk([l])


func on_down(u, _by) -> void:
	if u.id == "lorn":
		st.result = "lose"
	elif u.id == "lucian":
		st.story["lucian_dead"] = vs == "gray"
		await _win()


func breach(c: Vector2i) -> bool:
	return c in LINE


func on_breach(_u) -> void:
	await _talk([["merc", "門破了！衝進去！"], ["lorn", "……不！"]])
	st.result = "lose"


## 往大門內側攻。被我方占住的格子算比較遠，擠不進去的人會找別的路；爬雲梯的人不走大門
func foe_flow(u) -> Dictionary:
	var avoid := {}
	for o in st.side(0):
		avoid[o.cell] = 10
	if u.way == "climb":
		for c in [Vector2i(11, 10), Vector2i(12, 10)]:
			avoid[c] = 40
	return st.flow(LINE[u.cell.x % 2], u.horse, false, avoid)


func on_end(n: int) -> void:
	if n < LAST:
		return
	G.bgm("")
	if not G.turbo:
		G.sfx("bell")
		await G.wait(1.0)
	await _talk([["merc", "天要亮了！再拖下去，會被人看見！"], ["lucian", "……撤。羊皮紙，遲早會回到公爵大人手上。"]] if st.find("lucian") else [["merc", "天要亮了！撤！"]])
	await _win()


func _win() -> void:
	st.result = "win"
	G.bgm("")
	if G.turbo:
		return
	for e in st.side(1):
		if e.hp > 0:
			e.leave()
	st.create_tween().tween_property(st.tint, "color", DAWN, 1.6)
	await G.wait(1.8)


func battle_bg(c: Vector2i) -> String:
	return "fort" if c.y <= 11 else super.battle_bg(c)


func bot_flow(u) -> Dictionary:  # 測試用：葛雷和洛恩堵門，尼奧和瑟琳在後面，妮可守牆，奇普守西側階梯
	var p: Vector2i = {"gray": Vector2i(11, 10), "lorn": Vector2i(12, 10), "neo": Vector2i(11, 9), "serene": Vector2i(12, 9), "nicole": Vector2i(9, 9), "chip": Vector2i(6, 9) if st.turn < 6 else Vector2i(17, 9)}[u.id]
	if u.id == "neo" and st.find("gray") == null:  # 葛雷退下就補位
		p = Vector2i(11, 10)
	return st.flow(p, u.horse)


# ---- 戰後：天亮，城牆上 ----
func epilogue() -> void:
	await st.dlg.fade(1.0, 0.8)
	st.load_map("ch4")
	st.scene_begin()
	st.tint.color = DAWN
	_rampart()
	var u := {}
	for a in [["lorn", 6], ["neo", 7], ["nicole", 5], ["serene", 8], ["chip", 4], ["gray", 10]]:
		u[a[0]] = st.add_unit(a[0], Vector2i(a[1], 9))
	st.cam = st.center_of(Vector2i(7, 8))
	G.bgm("story")
	await st.dlg.card(["天亮了", "要塞　城牆上"], null, 1.4)
	await st.dlg.fade(0.0, 1.0)
	await _say([
		["", "敵人退了。洛恩把燒掉一半的羊皮紙，攤在大家面前。"],
		["lorn", "我決定了。我們不逃了。"],
		["nicole", "整個王國都在通緝我們，你倒說得輕巧。"],
		["lorn", "所以更要查清楚。父親十年前看到了什麼，公爵為什麼要陷害我們，還有，國王究竟死在誰的手上。"],
		["chip", "與攝政大臣為敵？真是瘋狂的買賣。……不過，我押你這一注。情報費，照舊。"],
		["serene", "我跟你們去。要塞的人，不能一輩子躲著。"],
		["nicole", "……都看著我做什麼？弓在我手上，少了我，你們誰射得準？"]])
	st.dlg.close()
	G.bgm("oath")
	if not st.dlg.skip:
		u.neo.walk_path([Vector2i(7, 9)])
		await G.wait(0.5)
	await _say([
		["", "尼奧把拳頭伸了出來。"],
		["neo", "副團長，願隨團長同行。灰鷹不棄同伴，這是巴洛叔叔留下的規矩。"],
		["lorn", "對。灰鷹，不丟下任何一個夥伴。"],
		["", "一個接一個，拳頭疊在了一起。只有葛雷站在後面，沉默地看著兒子。"]])
	st.dlg.close()
	if not st.dlg.skip:
		await G.wait(0.7)
		await u.gray.walk_path([Vector2i(9, 9)])
		await G.wait(0.5)
	await _say([
		["", "最後，他也把手放了上來。"],
		["gray", "……灰鷹的誓言，我記住了。"]])
	await st.dlg.card(["灰鷹，不丟下任何一個夥伴"], null, 2.2)
	await st.dlg.fade(1.0, 1.2)
	await _mansion()
	st.scene_end()
	st.tint.color = Color.WHITE


func _mansion() -> void:
	st.load_map("hall")
	st.tint.color = Color(0.52, 0.54, 0.82)
	_light(Vector2(9 * 40, 3 * 40), 420, Color(0.62, 0.70, 1.0), 0.55)
	st.add_unit("duke", Vector2i(9, 3))
	var m = st.add_unit("masked", Vector2i(9, 9))
	st.cam = st.center_of(Vector2i(9, 5))
	G.bgm("tense")
	await st.dlg.card(["三天後　深夜", "王都　奧德蘭公爵的城館"], null, 1.5)
	await st.dlg.fade(0.0, 0.9)
	st.dlg.close()
	if not st.dlg.skip:
		await m.walk_path(_line(Vector2i(9, 9), Vector2i(9, 5)))
	else:
		m.place_at(Vector2i(9, 5))
	await _say([
		["masked", "要塞的事，失敗了。"],
		["duke", "盧西安呢？"],
		["masked", "死了。死在一把重劍底下。" if st.story.get("lucian_dead", false) else "還活著。帶回來的人，不到一半。"],
		["duke", "……是嗎。那個人，終究還是會心軟。" if st.story.get("lucian_dead", false) else "……無妨。"],
		["duke", "讓他們去找吧。巴洛的兒子，會替我們找到巴洛藏起來的東西。"]])
	st.dlg.close()
	if not st.dlg.skip:
		m.walk_path(_line(Vector2i(9, 5), Vector2i(9, 9)))
		await G.wait(0.9)
	await _say([["", "黑衣人轉過身。斗篷的內側，繡著一輪沉到一半的落日。"]])
	await st.dlg.fade(1.0, 1.4)
