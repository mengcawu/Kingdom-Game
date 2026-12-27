extends Node2D
## 章節之間的商圈：洛恩在街上走，左右選店、確定進去。
## 旅店（狀態、記錄、讀取）、武器店（買、賣、裝備）、道具店（買、賣、交付）、教堂（復活、轉職），最右邊出鎮。
## run() 回傳下一段要玩的存檔；店務的計算都在下半部，測試用的 auto() 也用同一套。

const Stage := preload("res://scripts/stage.gd")
const Unit := preload("res://scripts/unit.gd")
const DB := preload("res://scripts/db.gd")
const NAMES := {"ch2": "邊境小鎮", "ch3": "西郊驛站", "ch4": "林外的小村", "ch5": "高原腳下的村鎮", "ch6": "守風人的市集"}
const TINT := {"ch2": Color(1, 1, 1), "ch3": Color(0.66, 0.70, 0.98), "ch4": Color(1.0, 0.86, 0.74), "ch5": Color(0.92, 0.95, 1.0), "ch6": Color(0.97, 0.98, 1.0)}
const STOPS := [[4, "旅店", "inn"], [10, "武器店", "weapon"], [16, "道具店", "item"], [23, "教堂", "church"], [28, "離開城鎮", "out"]]
const ROAD := 5  # 街道是第幾列
const STAND := [Vector2i(7, 6), Vector2i(13, 6), Vector2i(20, 4), Vector2i(21, 7), Vector2i(26, 6), Vector2i(1, 6)]  # 同伴站的地方
const MENU := {
	"inn": [["skill", "狀態"], ["save", "記錄"], ["load", "讀取"], ["leave", "離開"]],
	"weapon": [["buy", "購買"], ["sell", "賣出"], ["equip", "裝備"], ["leave", "離開"]],
	"item": [["buy", "購買"], ["sell", "賣出"], ["give", "交付"], ["leave", "離開"]],
	"church": [["revive", "復活"], ["promo", "轉職"], ["leave", "離開"]]}
const HELLO := {"inn": "歡迎。要歇一晚，還是把這一路記下來？", "weapon": "刀劍、鎧甲都在牆上，看中哪件儘管說。", "item": "傷藥剛熬好，出門在外，多帶幾瓶總是安心。", "church": "願光照著你們的路。有誰需要幫助嗎？"}
const KEEPER := {"inn": "dora", "weapon": "shop_weapon", "item": "shop_item", "church": "shop_church"}  # 店主立繪
const LIGHT := {"inn": [[89, 137, 0.20, 46]], "weapon": [[431, 108, 0.22, 60]], "item": [[346, 50, 0.14, 40]], "church": [[89, 143, 0.12, 30]]}  # 火光：x、y、強度、半徑
const BAG := 8

var save := {}
var gold := 0
var mem: Array = []  # 隊伍的 Unit，不放進場景樹，只拿來算數值
var down := {}
var st
var ui := CanvasLayer.new()
var _hd: Node2D
var _glow := _make_glow()
var _t := 0.0
var shop := ""
var words := ""
var words_t := 0.0
var bar := {"i": 0, "on": false}
var left := {}  # 左邊清單：rows、i、top
var right := {}  # 右邊隊員：units、note、i、pick
var fx := {}  # 轉職與復活的演出
var here := 0  # 站在哪一家門口
var busy := true


# ---- 街上 ----
func open(d: Dictionary) -> void:
	save = d
	gold = int(d.get("gold", 300))
	for id in d.get("party", {}):
		var u := Unit.new()
		u.setup(id, Vector2i.ZERO, 0)
		var p: Dictionary = d.party[id]
		if p.is_empty():
			u.free()
			continue
		u.from_dict(p)
		if p.get("down", false):
			down[id] = true
		else:
			u.hp = u.hp_max
			u.mp = u.mp_max
		mem.append(u)


func close() -> void:
	for u in mem:
		u.free()
	mem.clear()


## 存成下一章的開頭；town＝還在鎮上
func pack(town: bool) -> Dictionary:
	var p := {}
	for u in mem:
		p[u.id] = u.to_dict()
		if down.has(u.id):
			p[u.id]["down"] = true
	return {"chapter": save.chapter, "start": true, "town": town, "party": p, "story": save.get("story", {}), "gold": gold}


func run(d: Dictionary) -> Dictionary:
	open(d)
	if G.turbo or G.bot:
		auto()
		var q := pack(false)
		close()
		return q
	st = Stage.new()
	add_child(st)
	st.load_map("town")
	st.tint.color = TINT.get(d.chapter, Color.WHITE)
	st.show_cursor = false
	ui.layer = 9
	add_child(ui)
	var c := Node2D.new()
	c.draw.connect(_paint.bind(c))
	ui.add_child(c)
	_hd = G.hd_layer(ui, _paint_hd)
	_hd.show_behind_parent = true
	ui.move_child(_hd, 0)
	var bg := Node2D.new()
	bg.draw.connect(_paint_bg.bind(bg))
	ui.add_child(bg)
	ui.move_child(bg, 0)
	set_process(true)
	var hero = st.add_unit("lorn", Vector2i(0, ROAD))
	var k := 0
	for u in mem:
		if u.id != "lorn" and not down.has(u.id):
			st.add_unit(u.id, STAND[k % STAND.size()])
			k += 1
	st.follow = hero
	st.dlg.black = 1.0
	G.bgm("festival" if d.chapter in ["ch2", "ch6"] else "story")
	st.dlg.fade(0.0, 0.5)
	await _go(hero, 0)
	busy = false
	var out := {}
	while out.is_empty():
		var e: Dictionary = await G.inp
		var want := -1
		if e.k == "dir" and e.dir.x != 0 and here + e.dir.x in range(STOPS.size()):
			want = here + e.dir.x
		elif e.k == "ok" and e.mouse:  # 點房子：走過去，已經站在門口就進去
			var x: float = (e.pos.x + st.cam.x) / 40.0
			for i in STOPS.size():
				if absf(x - STOPS[i][0] - 0.5) < 2.6 and (want < 0 or absf(x - STOPS[i][0]) < absf(x - STOPS[want][0])):
					want = i
			if want == here:
				out = await _enter(hero)
				continue
		elif e.k == "ok":
			out = await _enter(hero)
			continue
		if want >= 0 and want != here:
			await _go(hero, want)
	close()
	st.queue_free()
	return out


func _go(hero, i: int) -> void:
	busy = true
	G.sfx("cursor")
	here = i
	await _walk(hero, Vector2i(STOPS[i][0], ROAD), 0.11)
	busy = false


func _walk(hero, to: Vector2i, step: float) -> void:
	var path: Array = []
	var c: Vector2i = hero.cell
	while c != to:
		c += Vector2i(signi(to.x - c.x), 0) if c.x != to.x else Vector2i(0, signi(to.y - c.y))
		path.append(c)
	await hero.walk_path(path, step)


func _enter(hero) -> Dictionary:
	busy = true
	G.sfx("ok")
	var k: String = STOPS[here][2]
	var out := {}
	if k == "out":
		out = await _leave()
		if not out.is_empty():
			await _walk(hero, Vector2i(29, ROAD), 0.14)
			await st.dlg.fade(1.0, 0.5)
	else:
		await _walk(hero, Vector2i(STOPS[here][0], ROAD - 1), 0.16)
		hero.face("up")
		await st.dlg.fade(1.0, 0.25)
		out = await _shop(k)
		hero.face("down")
		if out.is_empty():
			await st.dlg.fade(0.0, 0.25)
			await _walk(hero, Vector2i(STOPS[here][0], ROAD), 0.16)
	busy = false
	return out


func _leave() -> Dictionary:
	var s := "行李都收拾好了。要出發嗎？"
	if not down.is_empty():
		s = "%s還躺在教堂裡。就這樣出發嗎？" % "、".join(mem.filter(func(u): return down.has(u.id)).map(func(u): return u.uname))
	if not await st.hud.ask("lorn", s):
		return {}
	return pack(false)


# ---- 店裡 ----
func _shop(k: String) -> Dictionary:
	shop = k
	_say(HELLO[k])
	bar = {"i": 0, "on": true}
	await st.dlg.fade(0.0, 0.25)
	var out := {}
	while out.is_empty():
		bar.on = true
		var i: int = await _sel(MENU[k].size(), _icon, MENU[k].size(), bar)
		if i < 0:
			i = MENU[k].size() - 1
		bar.i = i
		bar.on = false
		match MENU[k][i][0]:
			"leave":
				break
			"skill":
				await st.hud.status(mem[0], mem)
			"save":
				await _save()
			"load":
				out = await _load()
			"buy":
				await _buy(0 if k == "weapon" else 1)
			"sell":
				await _sell()
			"equip":
				await _equip()
			"give":
				await _give()
			"revive":
				await _revive()
			"promo":
				await _promo()
		left = {}
		right = {}
	await st.dlg.fade(1.0, 0.25)
	shop = ""
	return out


func _say(s: String) -> void:
	words = s
	words_t = 0.0


## 共用的選擇：rect(i) 是第 i 格的位置，d.i 記住選到哪；回傳 -1＝取消。vis＞0 時清單會捲動
func _sel(n: int, rect: Callable, cols: int, d: Dictionary, vis := 0) -> int:
	if n == 0:
		return -1
	d.i = clampi(d.get("i", 0), 0, n - 1)
	while true:
		if vis > 0:
			d.top = clampi(d.get("top", 0), maxi(0, d.i - vis + 1), d.i)
		var e: Dictionary = await G.inp
		var hov := -1
		if e.has("pos"):
			for i in range(d.get("top", 0), n if vis == 0 else mini(n, d.get("top", 0) + vis)):
				if rect.call(i).has_point(e.pos):
					hov = i
		if e.k == "hover" and hov >= 0 and hov != d.i:
			d.i = hov
			G.sfx("cursor")
		elif e.k == "dir":
			var j: int = d.i + e.dir.x * (1 if cols > 1 else 0) + e.dir.y * (cols if cols < n else 0)
			if j in range(n):
				d.i = j
				G.sfx("cursor")
		elif e.k == "back" or e.k == "ok" and e.mouse and hov < 0:
			G.sfx("cancel")
			return -1
		elif e.k == "ok":
			if e.mouse:
				d.i = hov
			return d.i
	return -1


func _icon(i: int) -> Rect2:
	var n: int = MENU[shop].size()
	return Rect2(496 - n * 54 + i * 54, 230, 46, 46)


const ROWS := 6


func _row(i: int) -> Rect2:
	return Rect2(16, 14 + (i - left.get("top", 0)) * 26, 252, 25)


func _cell(i: int) -> Rect2:
	return Rect2(292 + i % 2 * 104, 14 + i / 2 * 39, 102, 38)


func _pick_row() -> int:
	return await _sel(left.rows.size(), _row, 1, left, ROWS)


func _pick_mem(units: Array, note: Callable) -> Unit:
	right = {"units": units, "note": note, "i": 0, "pick": true}
	var i: int = await _sel(units.size(), _cell, 2, right)
	right.pick = false
	return units[i] if i >= 0 else null


func _ware(it: String, price: int) -> Dictionary:
	var d: Dictionary = DB.ITEM[it]
	return {"ic": d.ic, "s": d.name, "e": DB.effect(d), "r": str(price) if price >= 0 else "", "on": true, "it": it}


func _buy(kind: int) -> void:
	var goods: Array = DB.SHOP[save.chapter][kind]
	_say("想買什麼？")
	var i0 := 0
	while true:
		left = {"rows": goods.map(func(g):
			var w := _ware(g, DB.ITEM[g].price)
			w.on = DB.ITEM[g].price <= gold
			return w), "i": i0}
		right = {"live": true}  # 右邊跟著游標顯示誰能用、換上差多少
		var i := await _pick_row()
		if i < 0:
			break
		i0 = i
		var g: String = goods[i]
		if DB.ITEM[g].price > gold:
			G.sfx("cancel")
			_say("錢不夠。")
			continue
		G.sfx("ok")
		_say("%s，要給誰？" % DB.ITEM[g].name)
		var who := await _pick_mem(users(g), note_of.bind(g))
		if who == null:
			_say("想買什麼？")
			continue
		if not buy(who, g, false):
			G.sfx("cancel")
			_say("%s的背包裝不下了。" % who.uname)
			continue
		G.sfx("chest")
		if DB.ITEM[g].has("by"):
			if await st.hud.ask(who.id, "現在就換上%s嗎？" % DB.ITEM[g].name):
				wear(who, who.items.size() - 1)
				_say("%s換上了%s。" % [who.uname, DB.ITEM[g].name])
			else:
				_say("收進背包了。")
		else:
			_say("多謝惠顧。還要別的嗎？")
	_say(HELLO[shop])


func _sell() -> void:
	_say("要賣誰的東西？")
	while true:
		left = {}
		var who := await _pick_mem(mem, func(u): return "%d 件" % u.items.size())
		if who == null:
			break
		var i0 := 0
		while not who.items.is_empty():
			left = {"rows": who.items.map(func(g): return _ware(g, DB.ITEM[g].price / 2)), "i": i0}
			_say("%s的背包。賣價是買價的一半。" % who.uname)
			var i := await _pick_row()
			if i < 0:
				break
			i0 = i
			var nm: String = DB.ITEM[who.items[i]].name
			if DB.ITEM[who.items[i]].get("keep", false):
				G.sfx("cancel")
				_say("這件東西，不能賣。")
				await G.wait(0.8)
			elif await st.hud.ask("", "%s 賣 %d，好嗎？" % [nm, DB.ITEM[who.items[i]].price / 2]):
				sell(who, i)
				G.sfx("chest")
		if who.items.is_empty():
			_say("背包是空的。要賣誰的東西？")
		else:
			_say("要賣誰的東西？")
	_say(HELLO[shop])


func _equip() -> void:
	_say("誰要換裝？")
	while true:
		left = {}
		var who := await _pick_mem(mem, func(u): return "%d 件可換" % wearable(u).size())
		if who == null:
			break
		while true:
			var w := wearable(who)
			left = {"rows": w.map(func(k):
				var r := _ware(who.items[k], -1)
				r.r = "%+d" % who.gear_diff(who.items[k])
				return r), "i": 0}
			_say("%s：%s AP %d、%s DP %d" % [who.uname, who.wpn, who.wap, who.arm, who.adp] if not w.is_empty() else "%s沒有可以替換的裝備。" % who.uname)
			var i := await _pick_row()
			if i < 0:
				break
			wear(who, w[i])
			G.sfx("chest")
	_say(HELLO[shop])


func _give() -> void:
	_say("要拿誰的東西？")
	while true:
		left = {}
		var who := await _pick_mem(mem, func(u): return "%d 件" % u.items.size())
		if who == null:
			break
		if who.items.is_empty():
			G.sfx("cancel")
			_say("%s的背包是空的。" % who.uname)
			continue
		left = {"rows": who.items.map(func(g): return _ware(g, -1)), "i": 0}
		_say("要交出哪一件？")
		var i := await _pick_row()
		if i < 0:
			_say("要拿誰的東西？")
			continue
		G.sfx("ok")
		var it: String = who.items[i]
		_say("把%s交給誰？" % DB.ITEM[it].name)
		var to := await _pick_mem(mem.filter(func(u): return u != who), note_of.bind(it))
		if to and to.items.size() >= BAG:
			_say("%s的背包裝不下了。" % to.uname)
		elif to:
			who.items.remove_at(i)
			to.items.append(it)
			G.sfx("chest")
			_say("%s收下了%s。還有嗎？" % [to.uname, DB.ITEM[it].name])
		else:
			_say("要拿誰的東西？")
	_say(HELLO[shop])


func _revive() -> void:
	while true:
		var a := mem.filter(func(u): return down.has(u.id))
		if a.is_empty():
			_say("大家都平安。願你們一直如此。")
			return
		_say("要喚回誰？")
		var who := await _pick_mem(a, func(u): return "%d 金幣" % DB.revive_cost(u))
		if who == null:
			break
		if DB.revive_cost(who) > gold:
			G.sfx("cancel")
			_say("奉獻還不夠。")
			await G.wait(0.9)
			continue
		if not await st.hud.ask("", "奉獻 %d 金幣，喚回%s嗎？" % [DB.revive_cost(who), who.uname]):
			continue
		revive(who)
		right = {}
		_say("光啊，請把%s還給我們。" % who.uname)
		await _show(who, "revive", 2.4)
		_say("%s醒過來了！" % who.uname)
		await _any()
		fx = {}
	_say(HELLO[shop])


func _promo() -> void:
	_say("等級到 %d，就能走上新的路。" % DB.PROMO_LV)
	while true:
		var who := await _pick_mem(mem, func(u): return "已轉職" if u.promoted else "可以轉職" if can_promo(u) else "LV %d" % u.lv)
		if who == null:
			break
		if not can_promo(who):
			G.sfx("cancel")
			_say("%s已經走在新的路上了。" % who.uname if who.promoted else "%s還需要多磨練。等級到 %d 再來吧。" % [who.uname, DB.PROMO_LV])
			continue
		if not await st.hud.ask(who.id, "轉職成為「%s」嗎？" % DB.PROMO[who.id][0]):
			continue
		right = {}
		_say("%s，抬起頭來。" % who.uname)
		await _show(who, "promo", 2.6)
		var r: Dictionary = who.promote()
		G.sfx("levelup")
		fx["r"] = r
		_say("%s成為了%s！" % [who.uname, who.cls])
		await G.wait(0.5)
		await _any()
		fx = {}
	_say(HELLO[shop])


func _any() -> void:
	while true:
		var e: Dictionary = await G.inp
		if e.k in ["ok", "back"]:
			return


func _show(u, kind: String, sec: float) -> void:
	fx = {"u": u, "k": kind, "t": 0.0, "sec": sec}
	G.sfx("holy" if kind == "revive" else "charge")
	await G.wait(sec)


## 記錄的四個位置：內容一行寫完
static func slot_rows(auto_too := false) -> Array:
	var a := []
	for n in range(0 if auto_too else 1, G.SLOTS + 1):
		var d: Dictionary = G.load_save(n)
		var s := "自動" if n == 0 else "記錄 %d" % n
		if d.is_empty():
			a.append({"s": s, "x": "——", "on": false, "n": n})
			continue
		var c: String = d.get("chapter", "")
		var place: String = NAMES.get(c, "") if d.get("town", false) else "第%s章" % "零一二三四五六七八九"[int(c.substr(2))] + ("" if d.get("start", false) else "　第 %d 回合" % int(d.get("turn", 1)))
		var lv := 0
		if d.get("party", {}).has("lorn"):
			lv = int(d.party.lorn.lv)
		for u in d.get("units", []):
			if u.id == "lorn":
				lv = int(u.lv)
		a.append({"s": s, "x": place, "r": "LV %d" % lv if lv > 0 else "", "on": true, "n": n})
	return a


func _save() -> void:
	_say("要記在哪一頁？")
	left = {"rows": slot_rows(), "i": 0}
	var i := await _pick_row()
	if i >= 0 and (not left.rows[i].on or await st.hud.ask("dora", "這一頁已經寫過了，要蓋掉嗎？")):
		G.save(pack(true), i + 1)
		left.rows = slot_rows()
		G.sfx("chest")
		_say("都記下來了。")
		await G.wait(0.9)
	_say(HELLO[shop])


func _load() -> Dictionary:
	_say("要翻回哪一頁？")
	left = {"rows": slot_rows(), "i": 0}
	while true:
		var i := await _pick_row()
		if i < 0:
			break
		if not left.rows[i].on:
			G.sfx("cancel")
		elif await st.hud.ask("dora", "現在的進度沒有記錄的話，會不見。確定嗎？"):
			return G.load_save(i + 1)
	_say(HELLO[shop])
	return {}


# ---- 店務（畫面與測試共用） ----
func users(it: String) -> Array:
	return mem.filter(func(u): return u.can_wear(it)) if DB.ITEM[it].has("by") else mem


## 隊員格子裡的小字：兵器防具寫差多少，藥寫帶了幾瓶
func note_of(u, it: String) -> String:
	if DB.ITEM[it].has("by"):
		return "%s %+d" % [DB.effect(DB.ITEM[it])[0], u.gear_diff(it)] if u.can_wear(it) else "不能用"
	return "帶了 %d" % u.items.count(it)


func wearable(u) -> Array:
	return range(u.items.size()).filter(func(k): return u.can_wear(u.items[k]))


func buy(u, it: String, put_on: bool) -> bool:
	if DB.ITEM[it].price > gold or u.items.size() >= BAG:
		return false
	gold -= DB.ITEM[it].price
	u.items.append(it)
	if put_on:
		wear(u, u.items.size() - 1)
	return true


func wear(u, k: int) -> void:
	var it: String = u.items[k]
	u.items.remove_at(k)
	u.equip(it)


func sell(u, k: int) -> void:
	gold += DB.ITEM[u.items[k]].price / 2
	u.items.remove_at(k)


func revive(u) -> void:
	gold -= DB.revive_cost(u)
	down.erase(u.id)
	u.hp = u.hp_max
	u.mp = u.mp_max


func can_promo(u) -> bool:
	return u.lv >= DB.PROMO_LV and not u.promoted and DB.PROMO.has(u.id) and not down.has(u.id)


## 電腦代打：先復活，再轉職，補藥，剩下的錢從最划算的裝備買起
func auto() -> void:
	for u in mem:
		if down.has(u.id) and DB.revive_cost(u) <= gold:
			revive(u)
	for u in mem:
		if can_promo(u):
			u.promote()
	var goods: Array = DB.SHOP.get(save.chapter, [[], []])
	for u in mem:
		while u.items.filter(func(i): return DB.ITEM[i].has("heal")).size() < 2 and u.items.size() < BAG and gold >= 20 and not goods[1].is_empty():
			buy(u, "potion2" if gold > 400 else "potion", false)
	while true:
		var best := []
		for g in goods[0]:
			for u in users(g):
				var d: int = u.gear_diff(g)
				var v: float = float(d) / DB.ITEM[g].price
				if d > 0 and DB.ITEM[g].price <= gold and u.items.size() < BAG and (best.is_empty() or v > best[0]):
					best = [v, u, g]
		if best.is_empty():
			break
		buy(best[1], best[2], true)
		var old: int = best[1].items.size() - 1
		if not DB.ITEM[best[1].items[old]].get("keep", false):
			sell(best[1], old)


# ---- 繪製 ----
func _process(delta: float) -> void:
	_t += delta
	words_t += delta
	if not fx.is_empty():
		fx.t += delta
	if ui.is_inside_tree():
		for c in ui.get_children():
			c.queue_redraw()


func _make_glow() -> GradientTexture2D:
	var g := Gradient.new()
	g.set_color(0, Color.WHITE)
	g.set_color(1, Color(1, 1, 1, 0))
	g.add_point(0.45, Color(1, 1, 1, 0.32))
	var t := GradientTexture2D.new()
	t.gradient = g
	t.fill = GradientTexture2D.FILL_RADIAL
	t.fill_from = Vector2(0.5, 0.5)
	t.fill_to = Vector2(1.0, 0.5)
	t.width = 128
	t.height = 128
	return t


func _paint_bg(c: Node2D) -> void:
	if shop == "":
		return
	c.draw_rect(Rect2(0, 0, 512, 288), Color8(10, 9, 14))


## 櫃檯後面的人、轉職與復活的立繪（高清）
func _paint_hd(c: Node2D) -> void:
	if shop == "":
		return
	c.draw_texture_rect(G.tex("shops/" + shop), Rect2(0, 0, 512, 176), false)
	for l in LIGHT[shop]:  # 爐火、燭光一明一暗
		var a: float = l[2] * (1.0 + 0.30 * sin(_t * 7.0 + l[0]) + 0.18 * sin(_t * 17.0 + l[1]))
		c.draw_texture_rect(_glow, Rect2(l[0] - l[3], l[1] - l[3], l[3] * 2, l[3] * 2), false, Color(1.0, 0.62, 0.26, a))
	if KEEPER.has(shop) and left.is_empty() and right.is_empty() and fx.is_empty():
		var b := G.tex("busts/" + KEEPER[shop])
		var z := b.get_size() / 4.2
		c.draw_texture_rect_region(b, Rect2(256 - z.x / 2, 176 - z.y, z.x, z.y), Rect2(Vector2.ZERO, b.get_size()))
	if not fx.is_empty():
		_paint_fx(c)


func _paint_fx(c: Node2D) -> void:
	var k: float = clampf(fx.t / fx.sec, 0, 1)
	var u = fx.u
	c.draw_rect(Rect2(0, 0, 512, 176), Color(0.02, 0.02, 0.06, 0.78 * minf(1, fx.t * 3)))
	var x := 256 if not fx.has("r") else 150
	if fx.k == "promo":  # 一道道橫光往上流，越來越密
		for i in 26:
			var y := fposmod(i * 37.0 - fx.t * (60 + i % 5 * 34), 176.0)
			var h := 2.0 + i % 4 * 2
			c.draw_rect(Rect2(0, roundf(y), 512, h), Color(0.42, 0.66, 1.0, (0.10 + 0.22 * k) * (1.0 if not fx.has("r") else 0.35)))
	else:
		for q in [[40.0, 0.10], [28.0, 0.16], [15.0, 0.26]]:
			c.draw_rect(Rect2(256 - q[0] * minf(1, fx.t * 3), 0, q[0] * 2 * minf(1, fx.t * 3), 170), Color(1.0, 0.96, 0.80, q[1]))
	var a := clampf(fx.t * 1.6 - 0.4, 0, 1) if fx.k == "revive" else 1.0
	var f := "battle/%s/0" % u.art
	if ResourceLoader.exists("res://assets/battle/%s/0.webp" % u.art):
		var tex := G.tex(f)
		var z := tex.get_size() * minf(0.26, 160.0 / tex.get_height())
		c.draw_texture_rect(tex, Rect2(x - z.x / 2, 172 - z.y, z.x, z.y), false, Color(1, 1, 1, a))
	else:
		var tex: Texture2D = Unit._frames(u.art).get_frame_texture("down", 0)
		c.draw_texture_rect(tex, Rect2(x - 70, 32, 140, 140), false, Color(1, 1, 1, a))
	if fx.k == "promo" and not fx.has("r"):
		c.draw_rect(Rect2(0, 0, 512, 176), Color(0.86, 0.94, 1.0, maxf(0, k - 0.78) / 0.22))
	elif fx.has("r"):
		c.draw_rect(Rect2(0, 0, 512, 176), Color(0.86, 0.94, 1.0, maxf(0, 1 - (fx.t - fx.sec) * 2.5)))


func _paint(c: Node2D) -> void:
	if shop == "":
		_paint_street(c)
		return
	G.panel(c, Rect2(0, 176, 512, 112))
	G.text(c, Vector2(18, 192), words.left(int(words_t * 34)), 16)
	_money(c, Vector2(16, 246))
	for i in MENU[shop].size():
		var r := _icon(i)
		var on: bool = i == bar.i
		var z := 1.0 + 0.06 * sin(_t * 5.0) if on and bar.on else 1.0
		if on and bar.on:
			G.box(c, "k_glow", r.grow(9), Vector2(30, 30))
		var q := r.size * z
		c.draw_texture_rect(G.tex("ui/m_" + MENU[shop][i][0]), Rect2(r.get_center() - q / 2, q), false, Color.WHITE if bar.on or on else Color(0.5, 0.5, 0.56))
	var s: String = MENU[shop][bar.i][1]
	G.text(c, Vector2(_icon(0).position.x - 60, 246), s, 16, G.GOLD)
	if not left.is_empty():
		_paint_left(c)
	if right.has("units"):
		_paint_mem(c, right.units, right.note, right.i if right.pick else -1)
	elif right.get("live", false):
		var it: String = left.rows[left.i].it
		_paint_mem(c, users(it), note_of.bind(it), -1)
	if fx.has("r"):
		var y := 18
		G.panel(c, Rect2(286, 8, 210, 160))
		G.text(c, Vector2(300, y), fx.u.cls, 16, G.GOLD)
		for q in [["HP", "hp"], ["MP", "mp"], ["AP", "ap"], ["DP", "dp"], ["DX", "dx"], ["MV", "mv"]]:
			if fx.r[q[1]] > 0:
				y += 21
				G.bold(c, Vector2(306, y), q[0])
				G.text(c, Vector2(400, y), "+%d" % fx.r[q[1]], 16, G.NUM)


func _money(c: Node2D, p: Vector2) -> void:
	G.panel(c, Rect2(p, Vector2(112, 26)))
	G.text(c, p + Vector2(10, 5), "金幣", 16, G.GOLD)
	G.text(c, p + Vector2(0, 5), str(gold), 16, G.PAPER, HORIZONTAL_ALIGNMENT_RIGHT, 102)


func _paint_street(c: Node2D) -> void:
	G.panel(c, Rect2(6, 6, G.width(NAMES.get(save.chapter, ""), 16) + 24, 28))
	G.text(c, Vector2(18, 12), NAMES.get(save.chapter, ""), 16, G.GOLD)
	_money(c, Vector2(6, 256))
	if busy:
		return
	var s: String = STOPS[here][1]
	var r := Rect2(506 - 120, 254, 120, 28)
	G.panel(c, r)
	G.text(c, r.position + Vector2(0, 6), s, 16, G.PAPER, HORIZONTAL_ALIGNMENT_CENTER, 120)
	var o := roundf(sin(_t * 5.0) * 1.5)
	for q in [[here > 0, -1], [here < STOPS.size() - 1, 1]]:
		if q[0]:
			var p := Vector2(r.get_center().x + q[1] * (50 + o), r.get_center().y)
			c.draw_colored_polygon(PackedVector2Array([p + Vector2(q[1] * 5, 0), p + Vector2(-q[1] * 3, -5), p + Vector2(-q[1] * 3, 5)]), G.GOLD)


func _paint_left(c: Node2D) -> void:
	G.panel(c, Rect2(8, 6, 268, 166))
	var n: int = left.rows.size()
	var top: int = left.get("top", 0)
	for i in range(top, mini(n, top + ROWS)):
		var d: Dictionary = left.rows[i]
		var r := _row(i)
		if i == left.i and not right.get("pick", false):
			G.glow_row(c, r)
		var col: Color = G.PAPER if d.on else Color8(128, 120, 116)
		if d.has("x"):  # 記錄
			G.text(c, r.position + Vector2(8, 5), d.s, 16, G.GOLD if d.on else col)
			G.text(c, r.position + Vector2(74, 5), d.x, 16, col)
			G.text(c, r.position + Vector2(0, 9), d.get("r", ""), 11, G.LAB, HORIZONTAL_ALIGNMENT_RIGHT, r.size.x - 6)
			continue
		c.draw_texture(G.tex("ui/ic_" + d.ic), r.position + Vector2(2, 0))
		G.text(c, r.position + Vector2(36, 5), d.s, 16, col)
		G.effect(c, r.position + Vector2(140, 5), d.e[0], d.e[1])
		G.text(c, r.position + Vector2(0, 5), d.r, 16, G.GOLD if d.on else Color8(200, 90, 74), HORIZONTAL_ALIGNMENT_RIGHT, r.size.x - 6)
	for q in [[top > 0, 9.0, -1], [top + ROWS < n, 169.0, 1]]:
		if q[0]:
			var p := Vector2(142, q[1])
			c.draw_colored_polygon(PackedVector2Array([p + Vector2(0, 4 * q[2]), p + Vector2(-6, -3 * q[2]), p + Vector2(6, -3 * q[2])]), G.GOLD)


func _paint_mem(c: Node2D, units: Array, note: Callable, sel: int) -> void:
	G.panel(c, Rect2(284, 6, 220, 166))
	for i in units.size():
		var u = units[i]
		var r := _cell(i)
		if i == sel:
			G.glow_row(c, r)
		var gone: bool = down.has(u.id)
		c.draw_texture(Unit._frames(u.art).get_frame_texture("down", int(_t * 3.4) % 4 if i == sel else 0), r.position + Vector2(-1, -1), Color(0.55, 0.6, 0.75, 0.75) if gone else Color.WHITE)
		G.text(c, r.position + Vector2(40, 3), u.uname, 16, Color8(160, 200, 240) if not gone else Color8(150, 150, 160))
		var s: String = note.call(u)
		G.text(c, r.position + Vector2(40, 22), s, 11, G.GREEN if "+" in s and not "+0" in s or "可" in s else G.RED if " -" in s or "不能" in s else G.DIM)
