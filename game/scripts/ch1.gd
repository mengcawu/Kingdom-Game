extends RefCounted
## 第一章：山道

const ID := "ch1"
const GOAL := ["勝利：擊敗頭目布魯格", "失敗：洛恩倒下", "山道旁有一只寶箱"]
var st


func _say(a: Array) -> void:
	for l in a:
		await st.say(l[0], l[1], l[2] if l.size() > 2 else "")


# ---- 開場：公會門前 ----
func prologue() -> void:
	st.load_map("village")
	st.dlg.black = 1.0
	st.scene_begin()
	G.bgm("story")
	var lorn = st.add_unit("lorn", Vector2i(7, 4))
	var neo = st.add_unit("neo", Vector2i(8, 5))
	var gray = st.add_unit("gray", Vector2i(6, 5))
	await st.dlg.card(["巴洛・灰鷹下葬後一個月", "邊境小鎮　傭兵公會"])
	await st.dlg.fade(0.0, 0.6)
	var m := ["guild", "", "公會掌櫃"]
	await _say([
		[m[0], "巴洛欠公會的錢，月底前先還一半。還不出來，「灰鷹」這塊招牌就歸公會。", m[2]],
		["lorn", "知道了。有什麼委託，全都給我們。"],
		["neo", "團長，「來者不拒」這種話，說出口就收不回了。"],
		["lorn", "灰鷹若連這點氣魄都沒有，招牌早該摘了。"],
		["gray", "氣魄留著，先把命帶回來。"],
		[m[0], "北邊山道有一窩山賊，上個月搶了三支商隊。頭目叫布魯格，使一把開山斧。辦成了，賞金三百。", m[2]],
		["lorn", "接了。"],
		["neo", "……三個人，去端一窩山賊。父親，您不勸勸他？"],
		["gray", "勸得住，就不是巴洛的兒子了。"]])
	st.dlg.close()
	if not st.dlg.skip:
		neo.walk_path(_line(neo.cell, Vector2i(16, 5)))
		lorn.walk_path([Vector2i(7, 5)] + _line(Vector2i(7, 5), Vector2i(15, 5)))
		await G.wait(0.32)  # 等洛恩走下來離開那一格，葛雷再跟上，免得疊在一起
		gray.walk_path(_line(gray.cell, Vector2i(13, 5)))
		await G.wait(1.4)
	await st.dlg.fade(1.0, 0.5)
	st.scene_end()


func _line(a: Vector2i, b: Vector2i) -> Array:
	var out: Array = []
	while a != b:
		a += Vector2i(signi(b.x - a.x), 0) if a.x != b.x else Vector2i(0, signi(b.y - a.y))
		out.append(a)
	return out


# ---- 戰鬥 ----
func setup() -> void:
	st.load_map("ch1")
	for a in [["lorn", 3, 12], ["neo", 2, 13], ["gray", 4, 13]]:
		st.add_unit(a[0], Vector2i(a[1], a[2])).items = ["potion"]
	for e in [["bandit", 11, 9, []], ["bandit", 13, 8, []], ["archer", 14, 10, []], ["bandit", 17, 7, ["potion"]], ["archer", 20, 7, []], ["bandit", 20, 5, []]]:
		st.add_unit(e[0], Vector2i(e[1], e[2]), 1).items = e[3]
	var b = st.add_unit("brugg", Vector2i(18, 5), 1)
	b.hold = true
	st.add_chest(Vector2i(8, 5), ["potion", "potion"])


func intro() -> void:
	st.scene_begin()
	st.cam = st.center_of(Vector2i(18, 5))
	await st.dlg.card([], G.tex("ui/ch1"), 0.2)
	await st.dlg.card(["山道"], G.tex("ui/ch1"), 1.6)
	G.bgm("tense")
	await st.dlg.fade(0.0, 0.5)
	await _say([
		["bandit", "頭目，有人上山。才三個，扛的旗上畫著一隻灰鷹。"],
		["brugg", "灰鷹？那塊招牌，不是跟著巴洛一起埋了嗎。"],
		["brugg", "放他們上來。弓手守在後頭，別讓人輕易靠近。"]])
	st.dlg.close()
	if not st.dlg.skip:
		await G.wait(0.2)
		await st.pan_to(Vector2i(3, 12), true)
	await _say([
		["gray", "坡上有弓手。他射得到你的時候，你還砍不到他。"],
		["neo", "那就貼上去。弓拉得再滿，人到了眼前也放不出來。"],
		["lorn", "目標只有頭目一個。走！"]])
	st.scene_end()
	st.cam = st.center_of(Vector2i(3, 12))
	st.dlg.black = 0.0
	await st.hud.goal(GOAL)


func hint(u) -> String:
	if u == null:
		return "點選要行動的同伴，再點地圖空處可以開系統選單" if st.turn == 1 else "點敵人可以看他的移動與攻擊範圍，再點一次看他的狀態"
	return {"lorn": "淡色是能走到的地方，點一格移動過去；紅色是打得到的敵人", "neo": "尼奧的騎槍可以隔一格攻擊，拿短兵器的敵人就無法反擊",
		"gray": "葛雷防禦最高，讓他站在前面，替大家擋下攻擊"}.get(u.id, "")


func on_turn(n: int) -> void:
	if n != 2 or st.flags.has("t2"):
		return
	st.flags["t2"] = true
	var neo = st.find("neo")
	var gray = st.find("gray")
	if neo == null or gray == null:
		return
	st.scene_begin()
	if neo.cell.x - gray.cell.x >= 4:
		await _say([["gray", "回來！騎兵不是拿來送死的！"], ["neo", "（苦笑）知道了，父親。……團長，正面交給你們，我從側面繞過去。"]])
	else:
		await _say([["neo", "團長，我的腳程快。正面交給父親，我從側面繞過去。"], ["gray", "別衝得太前面。騎兵不是拿來送死的。"]])
	st.scene_end()


func on_engage(a, t) -> void:
	var foe = a if a.side == 1 else t
	var u = t if a.side == 1 else a
	if foe.id != "brugg" or st.flags.has("boss"):
		return
	st.flags["boss"] = true
	st.scene_begin()
	match u.id:
		"lorn":
			await _say([["brugg", "巴洛的小鬼？你父親見了我，也得先掂掂斤兩。"], ["lorn", "他若還在，你連這條山道都不敢站上來。"]])
		"neo":
			await _say([["brugg", "毛頭小子，也敢一個人衝上來？"], ["neo", "三支商隊的帳，總得有人先來收。"]])
		"gray":
			await _say([["brugg", "……葛雷？你這把老骨頭，還在替灰鷹賣命？"], ["gray", "話多的人，死得早。"]])
	st.scene_end()


func last_words(u) -> void:
	st.scene_begin()
	match u.id:
		"brugg":
			await _say([["brugg", "怎麼會……信上明明說，只要撐到月底……"]])
		"lorn":
			await _say([["lorn", "父親……招牌……還是沒能守住……"]])
		"neo":
			await _say([["neo", "抱歉，團長……我先退到後頭……"]])
		"gray":
			await _say([["gray", "……老了。你們先走，我隨後到。"]])
	st.scene_end()


func on_down(u, by) -> void:
	if u.id == "brugg":
		st.result = "win"
		G.bgm("")
		for e in st.side(1):
			e.awake = false
		if not G.turbo:
			await G.wait(0.4)
			for e in st.side(1):
				e.vanish()
			await G.wait(1.0)
	elif u.id == "lorn":
		st.result = "lose"
	elif by and by.id == "lorn" and u.side == 1 and not st.flags.has("first"):
		st.flags["first"] = true
		st.scene_begin()
		var a := [["lorn", "灰鷹的旗，還沒倒！"]]
		if st.find("neo"):
			a.append(["neo", "是沒倒。只是方才那一斧，離你的肩頭不到半寸。" if u.id == "bandit" else "是沒倒。只是方才那一箭，離你的耳邊不到半寸。"])
		await _say(a)
		st.scene_end()


# ---- 戰後：夜裡的營火 ----
func epilogue() -> void:
	await st.dlg.fade(1.0, 0.6)
	st.load_map("camp")
	st.scene_begin()
	st.tint.color = Color(0.36, 0.42, 0.66)
	st.cam = st.center_of(Vector2i(8, 5))
	st.add_unit("lorn", Vector2i(8, 5))
	st.add_unit("neo", Vector2i(10, 5))
	var gray = st.add_unit("gray", Vector2i(6, 5))
	_campfire(Vector2i(8, 4))
	G.bgm("story")
	await st.dlg.card(["當晚，山腳下的營地"], null, 1.3)
	await st.dlg.fade(0.0, 0.8)
	await _say([
		["neo", "布魯格身上只搜出這個。一封信，封蠟上蓋著王國的紋章。"],
		["lorn", "王國的紋章？山賊身上，怎麼會有這種東西。"],
		["neo", "「月底慶典，王都人手需求。」……只有這一句，沒有署名。"],
		["", "葛雷接過信，看了很久，然後默默收進懷裡。"],
		["neo", "父親，那封信有什麼不對嗎？"],
		["gray", "與你無關。"],
		["neo", "……我也十九歲了。"]])
	st.dlg.close()
	if not st.dlg.skip:
		await G.wait(0.5)
		gray.walk_path(_line(gray.cell, Vector2i(3, 5)))
		await G.wait(1.4)
	await _say([
		["", "葛雷沒有回答，起身離開了營火。"],
		["lorn", "賞金三百，一人一百。"],
		["", "洛恩把自己的那一份，全倒進了還債的錢袋。"],
		["neo", "又是這樣。至少留一點，換把新的劍吧。"],
		["lorn", "父親留下的這把，還能用。"],
		["neo", "……團長，你不用一個人扛的。"],
		["lorn", "……早點睡。天一亮，就回公會交差。"]])
	st.dlg.close()
	if not st.dlg.skip:  # 無言的一幕：葛雷獨自站在火光之外
		await G.wait(0.6)
		await st.pan_to(Vector2i(3, 5), true)
		await G.wait(1.8)
	await st.dlg.fade(1.0, 1.2)
	st.scene_end()
	st.tint.color = Color.WHITE


func _campfire(c: Vector2i) -> void:
	var f := AnimatedSprite2D.new()
	f.sprite_frames = SpriteFrames.new()
	f.sprite_frames.set_animation_speed("default", 7)
	for i in 4:
		f.sprite_frames.add_frame("default", G.tex("ui/fire_%d" % i))
	f.centered = false
	f.position = Vector2(c * 40) + Vector2(8, -6)
	f.z_index = 11 + c.y * 2
	f.light_mask = 0
	f.material = CanvasItemMaterial.new()
	f.material.light_mode = CanvasItemMaterial.LIGHT_MODE_UNSHADED
	st.world.add_child(f)
	f.play()
	var g := GradientTexture2D.new()
	g.fill = GradientTexture2D.FILL_RADIAL
	g.fill_from = Vector2(0.5, 0.5)
	g.fill_to = Vector2(0.5, 0.0)
	g.width = 420
	g.height = 420
	var gr := Gradient.new()
	gr.interpolation_mode = Gradient.GRADIENT_INTERPOLATE_CONSTANT  # 分階光圈，和像素畫風一致
	gr.offsets = PackedFloat32Array([0.0, 0.22, 0.4, 0.58, 0.76, 0.98])
	gr.colors = PackedColorArray([Color(1, 1, 1), Color(0.8, 0.8, 0.8), Color(0.58, 0.58, 0.58), Color(0.36, 0.36, 0.36), Color(0.16, 0.16, 0.16), Color(0, 0, 0)])
	g.gradient = gr
	var l := PointLight2D.new()
	l.texture = g
	l.color = Color(1.0, 0.62, 0.30)
	l.energy = 1.0
	l.position = Vector2(c * 40) + Vector2(20, 22)
	l.range_z_max = 200
	st.world.add_child(l)
	var tw := l.create_tween().set_loops()
	for e in [0.92, 1.04, 0.96, 1.08]:
		tw.tween_property(l, "energy", e, 0.16)
