extends "res://scripts/chapter.gd"
## 第二章：王都，慶典之夜。白天的慶典 → 深夜被栽贓 → 夜間巷戰逃出西城門

const GATE := [Vector2i(0, 10), Vector2i(0, 11), Vector2i(1, 10), Vector2i(1, 11)]
const NIGHT := Color(0.56, 0.60, 0.86)
const FOUNTAIN := [Vector2i(14, 8), Vector2i(15, 8), Vector2i(14, 9), Vector2i(15, 9)]
## 援兵：回合 → [兵種, 進場的格子, 從哪個方向走進來]；都從地圖邊緣的街口進來
const WAVES := {
	2: [["guard", Vector2i(29, 10), Vector2i(1, 0)]],
	4: [["guard", Vector2i(14, 0), Vector2i(0, -1)], ["bowman", Vector2i(15, 0), Vector2i(0, -1)]],
	6: [["guard", Vector2i(14, 19), Vector2i(0, 1)], ["bowman", Vector2i(15, 19), Vector2i(0, 1)]],
	9: [["knight", Vector2i(29, 10), Vector2i(1, 0)], ["knight", Vector2i(29, 11), Vector2i(1, 0)]],
}
const MAX_FOES := 10


func _init() -> void:
	ID = "ch2"
	NEXT = "ch3"
	GOAL = ["勝利：洛恩抵達西城門（金色格子）", "失敗：洛恩或妮可倒下", "援兵會從街口不斷出現，別停下來纏鬥", "民宅之間的窄巷裡有一只寶箱"]
	TITLE = "第二章　王都，慶典之夜"
	LOST = "灰鷹的名字，成了刺客的名字……"
	NEXT_TITLE = "第三章"
	MUSIC = ["escape", "escape"]


# ---- 白天：慶典 ----
func prologue() -> void:
	st.load_map("ch2")
	st.dlg.black = 1.0
	st.scene_begin()
	G.bgm("festival")
	st.add_unit("lorn", Vector2i(16, 10))
	var neo = st.add_unit("neo", Vector2i(17, 10))
	st.add_unit("gray", Vector2i(15, 10))
	for g in [["king", 22, 4], ["duke", 23, 4], ["knight", 20, 4], ["knight", 25, 4], ["guard", 18, 4], ["guard", 27, 4], ["guard", 14, 2], ["guard", 7, 10], ["bowman", 11, 10]]:
		st.add_unit(g[0], Vector2i(g[1], g[2]))
	st.cam = st.center_of(Vector2i(16, 9))
	await st.dlg.card(["月底", "維爾登王國　王都"])
	await st.dlg.fade(0.0, 0.6)
	await _say([
		["", "公會轉來一份高額委託：慶典期間，擔任王都西區的巡邏警衛。報酬，是平常的三倍。"],
		["lorn", "三倍酬金……這樣月底前，就能先還上一半。"],
		["gray", "……太好賺的工作，要多留個心眼。"],
		["neo", "父親難得說這麼多話。看來是真的要小心了。"]])
	st.dlg.close()
	if not st.dlg.skip:
		G.sfx("horn")
		await st.pan_to(Vector2i(22, 5), true)
		await G.wait(0.8)
	await _say([
		["king", "維爾登的子民。百年前的今日，魔神的戰火止息，五位英雄用性命換來了這片土地的太平。"],
		["king", "朕老了，看不到下一個百年。但只要諸位還記得這一天，王國就不會倒下。"],
		["duke", "陛下，風大了。接下來交給臣下就好。"]])
	await _say([["duke", "……那幾位，便是公會派來的傭兵吧。西區的夜路，就勞煩各位了。"]])
	st.dlg.close()
	if not st.dlg.skip:
		await st.pan_to(Vector2i(16, 9), true)
	await _say([
		["", "公爵朝三人微微頷首，舉止無可挑剔。"],
		["lorn", "堂堂攝政大臣，居然向傭兵點頭致意。"],
		["neo", "沒擺架子，倒是難得。……父親？您在看什麼？"],
		["gray", "……沒什麼。"]])
	# 市場：錢袋
	var nicole = st.add_unit("nicole", Vector2i(13, 11))
	st.dlg.close()
	if not st.dlg.skip:
		await nicole.walk_path(_line(Vector2i(13, 11), Vector2i(17, 11)))
		G.sfx("cursor")
		await G.wait(0.15)
		nicole.walk_path([Vector2i(17, 12), Vector2i(18, 12), Vector2i(19, 12)])
		await G.wait(0.3)
		await neo.walk_path([Vector2i(18, 10), Vector2i(19, 10), Vector2i(19, 11)])
	else:
		nicole.place_at(Vector2i(19, 12))
		neo.place_at(Vector2i(19, 11))
	await _say([
		["neo", "這位小姐，妳手上的錢袋，好像是我們團長的。"],
		["nicole", "放開我。瞧你們這身行頭，錢袋裡也不會有幾枚銅幣。", "棕衣少女"],
		["lorn", "……這是我們全團的伙食費。"],
		["", "少女打開錢袋，往裡頭看了一眼。"],
		["nicole", "……還真是寒酸。還給你，這點錢我拿了都過意不去。", "棕衣少女"]])
	st.dlg.close()
	if not st.dlg.skip:
		nicole.walk_path(_line(Vector2i(19, 12), Vector2i(17, 12)) + _line(Vector2i(17, 12), Vector2i(14, 12)) + _line(Vector2i(14, 12), Vector2i(14, 17)))
		await G.wait(1.0)
	await _say([
		["neo", "被偷的人是你，怎麼反倒像是我們欠了她一筆？"],
		["lorn", "……下次放在內袋裡。"]])
	await st.dlg.fade(1.0, 0.7)
	await _night()
	st.scene_end()


# ---- 深夜：鐘聲 ----
func _night() -> void:
	st.load_map("ch2")
	dress()
	st.goal_cells.clear()
	G.bgm("tense")
	st.add_unit("lorn", Vector2i(22, 10))
	st.add_unit("neo", Vector2i(23, 10))
	var gray = st.add_unit("gray", Vector2i(21, 10))
	st.cam = st.center_of(Vector2i(22, 10))
	await st.dlg.card(["當晚　王都西區"], null, 1.3)
	await st.dlg.fade(0.0, 0.8)
	await _say([
		["neo", "人都散了。三倍的酬金，就只是在空街上走一整夜？"],
		["gray", "……你們先走。我去買酒。"],
		["neo", "父親？值勤的時候，您從來不喝酒的。"],
		["gray", "天冷了。"]])
	st.dlg.close()
	if not st.dlg.skip:
		await gray.walk_path([Vector2i(20, 10), Vector2i(19, 10), Vector2i(18, 10), Vector2i(17, 10), Vector2i(16, 10), Vector2i(16, 9), Vector2i(16, 8)])
		await G.wait(0.4)
	gray.place_at(Vector2i(0, 0))
	gray.visible = false
	await _say([["neo", "……他往廣場去了。賣酒的鋪子，明明在另一頭。"]])
	st.dlg.close()
	if not st.dlg.skip:
		G.bgm("")
		for i in 3:
			G.sfx("bell")
			await G.wait(1.1)
	await _say([["lorn", "鐘聲……是王宮的方向！"]])
	await st.dlg.fade(1.0, 0.4)
	await st.dlg.card(["國王在寢宮遇刺", "現場留下一把匕首，柄上刻著灰鷹的紋章"], G.tex("ui/dagger_big"), 3.0)


# ---- 戰鬥 ----
func dress() -> void:
	st.tint.color = NIGHT
	for y in st.H:
		for x in st.W:
			if st.rows[y][x] == "l":
				_light(Vector2(x * 40 + 20, y * 40 - 4), 270, Color(1.0, 0.74, 0.40), 0.62)
	for c in GATE:
		st.goal_cells[c] = true


func setup(team := {}) -> void:
	st.load_map("ch2")
	dress()
	st.add_ally("lorn", Vector2i(24, 10), team, 4)
	st.add_ally("neo", Vector2i(23, 10), team, 4)
	var n = st.add_ally("nicole", Vector2i(24, 9), team, 3)
	n.items = ["potion", "potion"]
	st.reserve["gray"] = team.get("gray", {})
	for e in [["guard", 17, 10, []], ["guard", 18, 12, ["potion"]], ["bowman", 14, 10, []], ["guard", 14, 4, []], ["guard", 14, 16, ["potion"]], ["bowman", 9, 9, []], ["guard", 9, 11, []]]:
		var u = st.add_unit(e[0], Vector2i(e[1], e[2]), 1)
		u.items = e[3]
	for y in [10, 11]:  # 城門守衛：站在門口，有人進入攻擊範圍才動
		st.add_unit("guard", Vector2i(2, y), 1).hold = true
	st.add_chest(Vector2i(7, 7), ["potion2"])


func intro() -> void:
	st.scene_begin()
	var nicole = st.find("nicole")
	nicole.place_at(Vector2i(19, 7))
	nicole.visible = false
	st.cam = st.center_of(Vector2i(21, 10))
	await st.dlg.card([], G.tex("ui/ch2"), 0.2)
	await st.dlg.card(["王都，慶典之夜"], G.tex("ui/ch2"), 1.6)
	G.bgm("escape")
	await st.dlg.fade(0.0, 0.5)
	await _say([
		["guard", "西區巡邏的傭兵團！刺客就是灰鷹的人！抓住他們！"],
		["lorn", "那把匕首……明明收在我們的行囊裡！"],
		["neo", "現在不是追究的時候，先離開這裡！"]])
	st.dlg.close()
	nicole.visible = true
	if not st.dlg.skip:
		await nicole.walk_path([Vector2i(19, 8), Vector2i(19, 9), Vector2i(20, 9), Vector2i(21, 9), Vector2i(22, 9), Vector2i(23, 9), Vector2i(24, 9)])
	nicole.place_at(Vector2i(24, 9))
	await _say([
		["nicole", "等等！我看見真正的兇手了，不是你們。"],
		["neo", "是白天那位……"],
		["nicole", "一個黑衣人，從王宮的方向翻牆過來，故意把那把匕首丟在路上。他往噴水池那頭跑了，臉上好像還掉了什麼。"],
		["lorn", "那就跟我們走。留在這裡，妳也活不過今夜。"],
		["nicole", "……今天真不該出門的。"]])
	st.dlg.close()
	if not st.dlg.skip:
		await st.pan_to(Vector2i(2, 10), true)
		await G.wait(0.5)
	await _say([["neo", "西城門還開著。團長，只要你能衝到門口，我們就跟得上。"]])
	st.dlg.close()
	if not st.dlg.skip:
		await st.pan_to(Vector2i(22, 10), true)
	await _say([
		["nicole", "弓我會用，不過先說好：敵人貼到我面前，我就射不了了。"],
		["neo", "巷子窄，他們人再多，一次也只能上來一個。別停下來，往西走！"]])
	st.scene_end()
	st.cam = st.center_of(Vector2i(22, 10))
	st.dlg.black = 0.0
	await st.hud.goal(GOAL)


func hint(u) -> String:
	if u == null:
		return "洛恩走到西城門的金色格子就過關，不必打倒所有敵人" if st.turn == 1 else "援兵會一直來。擋路的打，不擋路的甩開"
	return {"lorn": "洛恩是唯一要抵達城門的人，也最不能倒下", "neo": "尼奧跑得快，可以隔一格刺擊，先替大家開路",
		"nicole": "妮可能打兩、三格外的敵人，但打不到相鄰的，要站在同伴後面"}.get(u.id, "")


func _enter(id: String, c: Vector2i, from: Vector2i, s := 1):
	for k in [c, c + Vector2i(from.y, from.x), c - Vector2i(from.y, from.x), c + Vector2i(from.y, from.x) * 2]:
		if st.inside(k) and st.unit_at(k) == null and st.terrain(k)[1] > 0:
			var u = st.add_ally(id, k, st.reserve if s == 0 and not st.reserve.get(id, {}).is_empty() else {}, 4) if s == 0 else st.add_unit(id, k, 1)
			u.place_at(k + from)
			u.awake = true
			await st.pan_to(k)
			await u.walk_path([k])
			u.place_at(k)
			return u
	return null


func on_turn(n: int) -> void:
	if st.flags.has("t%d" % n):
		return
	st.flags["t%d" % n] = true
	if n == 3:
		await _gray_joins()
	var w: Array = WAVES.get(n, WAVES[6] if n in [12, 15] else [])
	if w.is_empty() or st.side(1).size() >= MAX_FOES:
		return
	st.scene_begin()
	G.sfx("horn")
	for e in w:
		if st.side(1).size() < MAX_FOES:
			await _enter(e[0], e[1], e[2])
	if n == 2:
		await _say([["guard", "東街已經封鎖！把他們往城門趕！"]])
	elif n == 9:
		await _say([["knight", "騎士團在此！弒君的逆賊，一個也別想走出王都！"], ["neo", "連騎士團都來了……團長，沒有時間了！"]])
	st.scene_end()


## 第三回合：葛雷從南街趕來
func _gray_joins() -> void:
	st.scene_begin()
	var g = await _enter("gray", Vector2i(16, 18), Vector2i(0, 1), 0)
	st.reserve.erase("gray")
	var neo = st.find("neo")
	if g and neo:
		await _say([["neo", "父親！您去了哪裡？"], ["gray", "……別多問，往城門去。"]])
	elif g:
		await _say([["gray", "……往城門去。別停下來。"]])
	st.scene_end()


func on_act(u) -> void:
	if u.id == "lorn" and st.goal_cells.has(u.cell):
		st.result = "win"
		return
	if u.id == "nicole" and not st.flags.has("mask") and FOUNTAIN.any(func(c): return st.dist(c, u.cell) == 1):
		st.flags["mask"] = true
		st.story["mask"] = true
		G.sfx("chest")
		if not G.turbo:
			await st.dlg.card(["妮可撿到了黑色的蒙面布", "邊上別著一枚銀色的弦月扣環"], G.tex("ui/cloth_big"), 2.4)
		await _talk([["nicole", "就是這個。那個黑衣人臉上的東西。"], ["nicole", "……銀製的扣環。買兇的人，出手倒是大方。"]])
	var neo = st.find("neo")
	var gray = st.find("gray")
	if neo and gray and u in [neo, gray] and not st.flags.has("wine") and st.dist(neo.cell, gray.cell) == 1:
		st.flags["wine"] = true
		await _talk([["neo", "父親，您身上沒有酒味。"], ["", "葛雷沒有回答，只是把盾舉得更高了一些。"]])


func last_words(u) -> void:
	var l: Array = {"lorn": ["lorn", "父親……灰鷹……不是刺客……"], "nicole": ["nicole", "……看吧，就說今天……不該出門……"],
		"neo": ["neo", "團長，別回頭……我會跟上的……"], "gray": ["gray", "……走。我來斷後。"]}.get(u.id, [])
	if not l.is_empty():
		await _talk([l])


func on_down(u, _by) -> void:
	if u.id in ["lorn", "nicole"]:
		st.result = "lose"


func battle_bg(_c: Vector2i) -> String:
	return "city"


func bot_flow(u) -> Dictionary:  # 尼奧和葛雷開路，洛恩跟上，妮可躲在洛恩後面
	var lorn = st.find("lorn")
	if u.id == "nicole" and lorn and lorn.cell.x > 4:
		return st.flow(lorn.cell + Vector2i(1, 0) if st.terrain(lorn.cell + Vector2i(1, 0))[1] > 0 else lorn.cell, false)
	return st.flow(Vector2i(1, 10) if u.id == "lorn" else Vector2i(5, 10), false)


# ---- 戰後：城外 ----
func epilogue() -> void:
	await st.dlg.fade(1.0, 0.6)
	st.load_map("ch3")
	st.scene_begin()
	st.tint.color = NIGHT
	st.add_unit("lorn", Vector2i(20, 10))
	st.add_unit("neo", Vector2i(21, 11))
	st.add_unit("nicole", Vector2i(21, 10))
	var gray = st.add_unit("gray", Vector2i(19, 10))
	st.cam = st.center_of(Vector2i(20, 10))
	_light(Vector2(20 * 40 + 20, 10 * 40 + 10), 420, Color(0.62, 0.72, 1.0), 0.45)
	G.bgm("tense")
	await st.dlg.card(["王都西郊　森林邊緣"], null, 1.3)
	await st.dlg.fade(0.0, 0.8)
	st.dlg.close()
	if not st.dlg.skip:
		G.sfx("horn")
		await G.wait(1.4)
	await _say([
		["neo", "是騎士團的號角。他們追出城了。"],
		["nicole", "（喘氣）你們究竟得罪了什麼人？"],
		["lorn", "我也想知道。"],
		["nicole", "……算了，我也回不去了。看過兇手的人，大概活不了多久。"]])
	if st.story.get("mask", false):
		await _say([
			["nicole", "這塊蒙面布，是那個黑衣人掉的。你們認得這枚扣環嗎？"],
			["lorn", "弦月……沒見過。"],
			["", "葛雷看了那枚扣環一眼，很快移開了視線。"]])
	await _say([
		["lorn", "匕首是父親的遺物，一直收在行囊的最底層。知道它放在哪裡的，只有我們三個人。"],
		["neo", "……你想說什麼？"],
		["lorn", "什麼也不想說。先活過今晚。"]])
	st.dlg.close()
	if not st.dlg.skip:
		await G.wait(0.4)
		gray.walk_path(_line(gray.cell, Vector2i(17, 10)))
		await G.wait(1.0)
	await _say([["gray", "……往森林走。天亮以前，不要生火。"]])
	await st.dlg.fade(1.0, 1.2)
	st.scene_end()
	st.tint.color = Color.WHITE
