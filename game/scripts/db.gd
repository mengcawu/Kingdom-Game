class_name DB
## 角色、兵器、地形的數值與戰鬥公式。

# ap、dp 是穿上裝備後的總和；wap／adp 是其中兵器、防具給的部分（狀態畫面顯示用）
# mp=魔力（沒有這一欄的人不會法術，MP 條是空的） wid/aid=兵器、防具的道具 id
# hit=武器命中 rng=攻擊距離 grow=每級成長 [HP,AP,DP,DX]
const CHAR := {
	"lorn": {"name": "洛恩", "cls": "劍士", "wpn": "父親的長劍", "ic": "sword", "wap": 14, "arm": "皮胸甲", "adp": 6, "hp": 50, "ap": 26, "dp": 13, "dx": 8, "mv": 5, "hit": 95, "rng": [1, 1], "grow": [7, 4, 2, 1], "lv": 2, "wid": "sword0", "aid": "vest0"},
	"neo": {"name": "尼奧", "cls": "騎兵", "wpn": "騎槍", "ic": "lance", "wap": 15, "arm": "紅呢軍衣", "adp": 5, "hp": 42, "ap": 26, "dp": 10, "dx": 10, "mv": 7, "hit": 88, "rng": [1, 2], "grow": [6, 4, 2, 2], "lv": 2, "horse": true, "wid": "lance0", "aid": "coat0"},
	"gray": {"name": "葛雷", "cls": "重甲騎士", "wpn": "重劍", "ic": "greatsword", "wap": 17, "arm": "鋼板甲", "adp": 11, "hp": 62, "ap": 29, "dp": 18, "dx": 3, "mv": 4, "hit": 90, "rng": [1, 1], "grow": [8, 3, 3, 1], "lv": 5, "wid": "gsword0", "aid": "mail0"},
	"bandit": {"name": "山賊", "cls": "斧兵", "wpn": "手斧", "ic": "axe", "wap": 10, "arm": "皮背心", "adp": 3, "hp": 30, "ap": 20, "dp": 8, "dx": 4, "mv": 4, "hit": 88, "rng": [1, 1], "grow": [6, 3, 2, 1], "lv": 1},
	"archer": {"name": "山賊弓手", "cls": "弓手", "wpn": "短弓", "ic": "bow", "wap": 10, "arm": "獵裝皮衣", "adp": 2, "hp": 24, "ap": 20, "dp": 5, "dx": 6, "mv": 4, "hit": 88, "rng": [2, 3], "grow": [5, 3, 1, 1], "lv": 1},
	"brugg": {"name": "布魯格", "cls": "山賊頭目", "wpn": "開山斧", "ic": "bigaxe", "wap": 16, "arm": "獸皮鎧", "adp": 6, "hp": 76, "ap": 30, "dp": 13, "dx": 5, "mv": 4, "hit": 90, "rng": [1, 1], "grow": [10, 4, 3, 1], "lv": 4, "boss": true},
	"nicole": {"name": "妮可", "cls": "弓手", "wpn": "獵弓", "ic": "bow", "wap": 13, "arm": "皮背心", "adp": 6, "hp": 44, "ap": 28, "dp": 14, "dx": 12, "mv": 5, "hit": 92, "rng": [2, 3], "grow": [5, 4, 1, 2], "lv": 3, "wid": "bow0", "aid": "vest1"},
	"guard": {"name": "城衛兵", "cls": "長槍兵", "wpn": "長槍", "ic": "lance", "wap": 13, "arm": "鎖子甲", "adp": 7, "hp": 40, "ap": 28, "dp": 12, "dx": 6, "mv": 4, "hit": 88, "rng": [1, 1], "grow": [6, 3, 2, 1], "lv": 3},
	"bowman": {"name": "王國弓兵", "cls": "弓手", "wpn": "長弓", "ic": "bow", "wap": 13, "arm": "皮甲", "adp": 4, "hp": 30, "ap": 26, "dp": 8, "dx": 8, "mv": 4, "hit": 88, "rng": [2, 3], "grow": [5, 3, 1, 1], "lv": 3},
	"militia": {"name": "巡夜民兵", "cls": "民兵", "wpn": "竹槍", "ic": "lance", "wap": 8, "arm": "棉甲", "adp": 3, "hp": 26, "ap": 21, "dp": 8, "dx": 4, "mv": 4, "hit": 82, "rng": [1, 1], "grow": [5, 2, 2, 1], "lv": 2, "art": "guard"},
	"squire": {"name": "騎士扈從", "cls": "長槍兵", "wpn": "長槍", "ic": "lance", "wap": 11, "arm": "鎖子甲", "adp": 5, "hp": 36, "ap": 27, "dp": 12, "dx": 5, "mv": 4, "hit": 84, "rng": [1, 1], "grow": [5, 3, 2, 1], "lv": 4, "art": "guard"},
	"rabble": {"name": "募來的刀手", "cls": "刀兵", "wpn": "舊彎刀", "ic": "sword", "wap": 11, "arm": "硬皮甲", "adp": 5, "hp": 40, "ap": 31, "dp": 13, "dx": 7, "mv": 4, "hit": 84, "rng": [1, 1], "grow": [5, 3, 2, 1], "lv": 6, "art": "merc"},
	"knight": {"name": "王國騎士", "cls": "騎士", "wpn": "騎士劍", "ic": "sword", "wap": 16, "arm": "騎士板甲", "adp": 11, "hp": 60, "ap": 34, "dp": 18, "dx": 7, "mv": 5, "hit": 90, "rng": [1, 1], "grow": [8, 3, 3, 1], "lv": 5, "horse": true},
	"chip": {"name": "奇普", "cls": "盜賊", "wpn": "短刀", "ic": "dagger", "wap": 11, "arm": "綠披肩", "adp": 5, "hp": 56, "ap": 34, "dp": 19, "dx": 18, "mv": 6, "hit": 95, "rng": [1, 1], "grow": [5, 4, 1, 3], "lv": 5, "light": true, "thief": true, "wid": "dagger0", "aid": "cape0"},
	"friar": {"name": "隨軍僧侶", "cls": "僧侶", "wpn": "聖印", "ic": "magic", "wap": 12, "arm": "粗布僧袍", "adp": 3, "hp": 40, "ap": 26, "mp": 24, "dp": 10, "dx": 8, "mv": 4, "hit": 96, "rng": [1, 1], "grow": [5, 3, 1, 1], "lv": 5, "magic": true, "holy": 30},
	"vera": {"name": "薇拉", "cls": "騎士隊長", "wpn": "銀獅長劍", "ic": "sword", "wap": 19, "arm": "騎士團鎧甲", "adp": 13, "hp": 124, "ap": 45, "dp": 26, "dx": 13, "mv": 6, "hit": 92, "rng": [1, 1], "grow": [9, 4, 3, 2], "lv": 8, "horse": true, "boss": true, "flee": true},
	"serene": {"name": "瑟琳", "cls": "僧侶", "wpn": "祈禱杖", "ic": "magic", "wap": 14, "arm": "神殿白袍", "adp": 5, "hp": 56, "ap": 40, "mp": 36, "dp": 18, "dx": 11, "mv": 5, "hit": 97, "rng": [1, 1], "grow": [5, 4, 1, 2], "lv": 7, "magic": true, "holy": 42, "wid": "staff0", "aid": "robe0"},
	"merc": {"name": "私兵", "cls": "刀兵", "wpn": "彎刀", "ic": "sword", "wap": 15, "arm": "黑皮甲", "adp": 7, "hp": 50, "ap": 34, "dp": 16, "dx": 9, "mv": 5, "hit": 90, "rng": [1, 1], "grow": [6, 3, 2, 1], "lv": 6},
	"heavy": {"name": "重甲兵", "cls": "重甲兵", "wpn": "戰錘", "ic": "hammer", "wap": 20, "arm": "攻城重甲", "adp": 20, "hp": 84, "ap": 48, "dp": 40, "dx": 2, "mv": 3, "hit": 86, "rng": [1, 1], "grow": [9, 4, 3, 1], "lv": 8},
	"mage": {"name": "法師", "cls": "法師", "wpn": "魔導書", "ic": "magic", "wap": 14, "arm": "紫法袍", "adp": 3, "hp": 42, "ap": 34, "mp": 30, "dp": 10, "dx": 9, "mv": 4, "hit": 96, "rng": [1, 1], "grow": [5, 3, 1, 1], "lv": 7, "magic": true},
	"lucian": {"name": "盧西安", "cls": "私兵指揮官", "wpn": "細劍", "ic": "sword", "wap": 20, "arm": "黑鋼胸甲", "adp": 14, "hp": 150, "ap": 56, "dp": 31, "dx": 16, "mv": 5, "hit": 94, "rng": [1, 1], "grow": [9, 4, 3, 2], "lv": 10, "boss": true, "flee": true},
	# art＝借用誰的圖。菲歐與守風人都披著白斗篷，先用白袍僧侶的地圖小人物；有了自己的圖就把 art 拿掉
	"fio": {"name": "菲歐", "cls": "法師", "wpn": "守風之杖", "ic": "magic", "wap": 16, "arm": "白斗篷", "adp": 5, "hp": 66, "ap": 44, "mp": 44, "dp": 22, "dx": 13, "mv": 5, "hit": 97, "rng": [1, 1], "grow": [5, 4, 1, 2], "lv": 8, "magic": true, "art": "monk", "wid": "staff1", "aid": "robe1"},
	"warden": {"name": "守風人", "cls": "守風人", "wpn": "風鈴杖", "ic": "magic", "wap": 12, "arm": "白斗篷", "adp": 5, "hp": 66, "ap": 34, "mp": 24, "dp": 20, "dx": 9, "mv": 4, "hit": 92, "rng": [1, 1], "grow": [5, 3, 1, 1], "lv": 8, "magic": true, "holy": 36, "guest": true, "art": "monk"},
	"hunter": {"name": "私兵弓手", "cls": "弓手", "wpn": "硬弓", "ic": "bow", "wap": 16, "arm": "黑皮甲", "adp": 5, "hp": 46, "ap": 38, "dp": 13, "dx": 10, "mv": 4, "hit": 90, "rng": [2, 3], "grow": [5, 3, 1, 1], "lv": 8, "art": "archer"},
	"dusk": {"name": "黃昏會祭司", "cls": "祭司", "wpn": "落日法典", "ic": "magic", "wap": 20, "arm": "紫金法袍", "adp": 9, "hp": 170, "ap": 55, "mp": 60, "dp": 30, "dx": 14, "mv": 4, "hit": 97, "rng": [1, 1], "grow": [9, 4, 3, 2], "lv": 11, "magic": true, "boss": true, "art": "mage"},
}
## 只在劇情出現的人
const NPC := {"king": "艾德溫四世", "duke": "奧德蘭公爵", "masked": "黑衣人", "dora": "朵拉", "ted": "老德"}
## 道具：heal/mp 是藥，ap 是兵器，dp 是防具；price 是買價，賣出半價。by 是誰能裝備
const ITEM := {
	"potion": {"name": "傷藥", "ic": "potion", "heal": 30, "price": 20}, "potion2": {"name": "上等傷藥", "ic": "potion2", "heal": 60, "price": 50}, "potion3": {"name": "秘製傷藥", "ic": "potion3", "heal": 120, "price": 120},
	"ether": {"name": "清心露", "ic": "ether", "mp": 20, "price": 60},
	"sword0": {"name": "父親的長劍", "ic": "sword", "ap": 14, "by": ["lorn"], "price": 60, "keep": true}, "sword1": {"name": "鋼劍", "ic": "sword", "ap": 17, "by": ["lorn"], "price": 160}, "sword2": {"name": "騎士劍", "ic": "sword2", "ap": 21, "by": ["lorn"], "price": 320},
	"hawk": {"name": "灰鷹之劍", "ic": "sword2", "ap": 24, "by": ["lorn"], "price": 600, "keep": true}, "sword3": {"name": "白鋼劍", "ic": "sword2", "ap": 28, "by": ["lorn"], "price": 760},
	"lance0": {"name": "騎槍", "ic": "lance", "ap": 15, "by": ["neo"], "price": 60}, "lance2": {"name": "鋼槍", "ic": "lance", "ap": 18, "by": ["neo"], "price": 170}, "spear": {"name": "鐵槍", "ic": "lance", "ap": 20, "by": ["neo"], "price": 240},
	"lance3": {"name": "突擊槍", "ic": "lance2", "ap": 23, "by": ["neo"], "price": 380}, "lance1": {"name": "銀槍", "ic": "lance2", "ap": 26, "by": ["neo"], "price": 560},
	"gsword0": {"name": "重劍", "ic": "greatsword", "ap": 17, "by": ["gray"], "price": 80}, "gsword1": {"name": "鋼重劍", "ic": "greatsword", "ap": 21, "by": ["gray"], "price": 200}, "gsword2": {"name": "雙手巨劍", "ic": "greatsword2", "ap": 25, "by": ["gray"], "price": 400}, "gsword3": {"name": "破甲巨劍", "ic": "greatsword2", "ap": 30, "by": ["gray"], "price": 700},
	"bow0": {"name": "獵弓", "ic": "bow", "ap": 13, "by": ["nicole"], "price": 60}, "bow3": {"name": "複合弓", "ic": "bow", "ap": 16, "by": ["nicole"], "price": 180}, "bow1": {"name": "角弓", "ic": "bow2", "ap": 19, "by": ["nicole"], "price": 300}, "bow2": {"name": "守風長弓", "ic": "bow2", "ap": 25, "by": ["nicole"], "price": 560},
	"dagger0": {"name": "短刀", "ic": "dagger", "ap": 11, "by": ["chip"], "price": 50}, "dagger2": {"name": "鋼匕首", "ic": "dagger", "ap": 15, "by": ["chip"], "price": 200}, "dagger1": {"name": "巴洛的獵刀", "ic": "dagger2", "ap": 19, "by": ["chip"], "price": 420},
	"staff0": {"name": "祈禱杖", "ic": "magic", "ap": 14, "by": ["serene"], "price": 80}, "staff2": {"name": "銀飾祈禱杖", "ic": "magic2", "ap": 19, "by": ["serene"], "price": 340}, "staff1": {"name": "守風之杖", "ic": "magic2", "ap": 16, "by": ["fio"], "price": 200}, "staff3": {"name": "翠玉杖", "ic": "magic2", "ap": 21, "by": ["fio"], "price": 420},
	"vest0": {"name": "皮胸甲", "ic": "leather", "dp": 6, "by": ["lorn"], "price": 40}, "coat0": {"name": "紅呢軍衣", "ic": "leather", "dp": 5, "by": ["neo"], "price": 40}, "vest1": {"name": "皮背心", "ic": "leather", "dp": 6, "by": ["nicole"], "price": 40}, "cape0": {"name": "綠披肩", "ic": "leather", "dp": 5, "by": ["chip"], "price": 40},
	"mail0": {"name": "鋼板甲", "ic": "armor", "dp": 11, "by": ["gray"], "price": 120}, "robe0": {"name": "神殿白袍", "ic": "leather", "dp": 5, "by": ["serene"], "price": 60}, "robe1": {"name": "白斗篷", "ic": "leather", "dp": 5, "by": ["fio"], "price": 60},
	"chain1": {"name": "鎖子甲", "ic": "armor", "dp": 9, "by": ["lorn", "neo"], "price": 180}, "chain2": {"name": "鋼片甲", "ic": "armor2", "dp": 13, "by": ["lorn", "neo"], "price": 400}, "leather1": {"name": "硬皮甲", "ic": "leather", "dp": 8, "by": ["nicole", "chip"], "price": 160}, "leather2": {"name": "鱗皮甲", "ic": "leather", "dp": 11, "by": ["nicole", "chip"], "price": 360},
	"mail1": {"name": "厚板甲", "ic": "armor", "dp": 15, "by": ["gray"], "price": 320}, "mail2": {"name": "騎士全身甲", "ic": "armor2", "dp": 19, "by": ["gray"], "price": 640}, "robe2": {"name": "織銀法袍", "ic": "leather", "dp": 9, "by": ["serene", "fio"], "price": 300}}

## 防具名稱對應的圖示；敵人的防具不在清單裡，看字面分皮甲、布衣與鐵甲
static func arm_ic(s: String) -> String:
	for k in ITEM:
		if ITEM[k].name == s:
			return ITEM[k].ic
	for w in ["皮", "布", "袍", "棉", "斗篷"]:
		if w in s:
			return "leather"
	return "armor"


## 每一站商店的貨：[武器店, 道具店]。key 是接下來要打的章節
const SHOP := {
	"ch2": [["sword1", "lance2", "gsword1", "chain1"], ["potion", "potion2"]],
	"ch3": [["sword1", "lance2", "gsword1", "bow3", "chain1", "leather1"], ["potion", "potion2"]],
	"ch4": [["sword2", "spear", "gsword1", "bow3", "dagger2", "chain1", "leather1", "mail1"], ["potion", "potion2", "ether"]],
	"ch5": [["sword2", "lance3", "gsword2", "bow1", "dagger2", "staff2", "chain2", "leather1", "mail1", "robe2"], ["potion", "potion2", "potion3", "ether"]],
	"ch6": [["sword3", "lance1", "gsword3", "bow2", "dagger1", "staff2", "staff3", "chain2", "leather2", "mail2", "robe2"], ["potion2", "potion3", "ether"]]}

const PROMO_LV := 10  # 幾級可以在教堂轉職
## 轉職：[新職業, 體力, 魔力, 攻擊, 防禦, 速度, 移動]
const PROMO := {
	"lorn": ["灰鷹劍士", 14, 0, 5, 4, 3, 0], "neo": ["疾風槍騎", 12, 0, 5, 3, 4, 1], "gray": ["鐵壁騎士", 20, 0, 4, 6, 1, 0], "nicole": ["神射手", 10, 0, 6, 2, 4, 0],
	"chip": ["夜行者", 10, 0, 5, 2, 5, 1], "serene": ["神官", 10, 24, 5, 3, 2, 0], "fio": ["風語者", 10, 28, 6, 2, 3, 0]}

const HEAL_MP := 4  # 治療術耗的魔力
const HEAL_RNG := 3  # 治療術的施法距離；一般攻擊一律照兵器，法師和僧侶只打相鄰一格

# 名稱、移動耗費（-1 不能走）、攻擊修正、防禦修正、閃避加成
const TERRAIN := {
	"grass": ["草地", 1, 0.05, 0.0, 0], "road": ["山道", 1, 0.05, 0.0, 0], "street": ["街道", 1, 0.05, 0.0, 0], "gate": ["城門", 1, 0.0, 0.05, 0], "forest": ["樹林", 2, -0.05, 0.10, 12], "top": ["城牆上", 1, 0.05, 0.15, 10], "stair": ["階梯", 1, 0.0, 0.0, 0], "ladder": ["雲梯", 2, 0.0, 0.0, 0],
	"cliff": ["懸崖", -1, 0.0, 0.0, 0], "wall": ["無法通行", -1, 0.0, 0.0, 0], "water": ["水面", -1, 0.0, 0.0, 0]}
const TCHAR := {"^": "top", "t": "stair", "h": "ladder", ".": "grass", "=": "road", ",": "street", "G": "gate", "d": "road", "c": "road", "~": "water", "r": "cliff", "R": "cliff",
	"P": "forest", "u": "forest", "Q": "forest", "f": "forest", "p": "forest", "o": "forest"}


static func terrain(c: String) -> Array:
	return TERRAIN[TCHAR.get(c, "wall")]


## 走進這格要花的移動力；-1 不能走。飛行部隊越過懸崖、水面、樹林都只花 1，建築和城牆一樣擋住
static func cost(c: String, horse: bool, fly := false, light := false) -> int:
	var v: int = terrain(c)[1]
	if fly:
		return 1 if v >= 0 or TCHAR.get(c, "wall") in ["cliff", "water"] else -1
	if light:  # 盜賊在樹林裡不受影響
		return mini(v, 1)
	return 3 if horse and v == 2 else v


## 相鄰兩格能不能直接走過去：城牆頂和地面有高低差，只能走階梯或雲梯（飛行部隊不受限）
static func step(a: String, b: String, fly := false) -> bool:
	return fly or (a == "^") == (b == "^") or a in "th" or b in "th"


## 傷害範圍 [最小, 最大]
static func damage(a, t, ta: Array, tt: Array) -> Array:
	var v: float = a.ap * a.boost * (1.0 + ta[2]) - t.dp * (0.5 if CHAR[a.id].has("magic") else 1.0) * (1.0 + tt[3])  # 法術穿過一半防禦
	return [maxi(1, roundi(v * 0.9)), maxi(1, roundi(v))]


static func hit_rate(a, t, tt: Array, ta: Array = []) -> int:  # 弓手站在城牆上，居高臨下更準
	return clampi(a.hit + a.dx - t.dx - tt[4] + (10 if not ta.is_empty() and ta[0] == "城牆上" and a.rng[0] > 1 else 0), 5, 100)


static func in_range(a, d: int) -> bool:
	return d >= a.rng[0] and d <= a.rng[1]


## 偷竊成功率
static func steal_rate(a, t) -> int:
	return clampi(55 + (a.dx - t.dx) * 4, 20, 95)


## 道具清單右側的數值：藥是 HP／MP、兵器是 AP、防具是 DP
static func effect(it: Dictionary) -> Array:
	for k in [["ap", "AP"], ["dp", "DP"], ["heal", "HP"], ["mp", "MP"]]:
		if it.has(k[0]):
			return [k[1], it[k[0]]]
	return ["", 0]


## 治療法術補回的體力
static func heal_amt(u) -> int:
	return CHAR[u.id].holy + 4 * maxi(0, u.lv - CHAR[u.id].lv)


static func exp_gain(a, t, dmg: int, killed: bool) -> int:
	var v: float = (225.0 if t.boss else 90.0) * t.lv / a.lv * minf(1.0, (t.lv + 1.0) / a.lv)  # 等級領先兩級以上再打折，免得一個人越滾越強
	return maxi(1, int(v)) if killed else maxi(1, int(v * 0.5 * dmg / t.hp_max))


## 打倒一個敵人拿到的錢
static func gold(t) -> int:
	return t.lv * (40 if t.boss else 8)


## 復活要花的錢
static func revive_cost(u) -> int:
	return u.lv * 15
