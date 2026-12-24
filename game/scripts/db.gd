class_name DB
## 角色、兵器、地形的數值與戰鬥公式。

# ap、dp 是穿上裝備後的總和；wap／adp 是其中兵器、防具給的部分（狀態畫面顯示用）
# hit=武器命中 rng=攻擊距離 grow=每級成長 [HP,AP,DP,DX]
const CHAR := {
	"lorn": {"name": "洛恩", "cls": "劍士", "wpn": "父親的長劍", "ic": "sword", "wap": 14, "arm": "皮胸甲", "adp": 6, "hp": 50, "ap": 26, "dp": 13, "dx": 8, "mv": 5, "hit": 95, "rng": [1, 1], "grow": [7, 4, 2, 1], "lv": 2},
	"neo": {"name": "尼奧", "cls": "騎兵", "wpn": "騎槍", "ic": "lance", "wap": 15, "arm": "紅呢軍衣", "adp": 5, "hp": 42, "ap": 26, "dp": 10, "dx": 10, "mv": 7, "hit": 88, "rng": [1, 2], "grow": [6, 4, 2, 2], "lv": 2, "horse": true, "wid": "lance0"},
	"gray": {"name": "葛雷", "cls": "重甲騎士", "wpn": "重劍", "ic": "greatsword", "wap": 17, "arm": "鋼板甲", "adp": 11, "hp": 62, "ap": 29, "dp": 18, "dx": 3, "mv": 4, "hit": 90, "rng": [1, 1], "grow": [8, 3, 3, 1], "lv": 5},
	"bandit": {"name": "山賊", "cls": "斧兵", "wpn": "手斧", "ic": "axe", "wap": 10, "arm": "皮背心", "adp": 3, "hp": 30, "ap": 20, "dp": 8, "dx": 4, "mv": 4, "hit": 88, "rng": [1, 1], "grow": [6, 3, 2, 1], "lv": 1},
	"archer": {"name": "山賊弓手", "cls": "弓手", "wpn": "短弓", "ic": "bow", "wap": 10, "arm": "獵裝皮衣", "adp": 2, "hp": 24, "ap": 20, "dp": 5, "dx": 6, "mv": 4, "hit": 88, "rng": [2, 3], "grow": [5, 3, 1, 1], "lv": 1},
	"brugg": {"name": "布魯格", "cls": "山賊頭目", "wpn": "開山斧", "ic": "bigaxe", "wap": 16, "arm": "獸皮鎧", "adp": 6, "hp": 76, "ap": 30, "dp": 13, "dx": 5, "mv": 4, "hit": 90, "rng": [1, 1], "grow": [10, 4, 3, 1], "lv": 4, "boss": true},
	"nicole": {"name": "妮可", "cls": "弓手", "wpn": "獵弓", "ic": "bow", "wap": 13, "arm": "皮背心", "adp": 6, "hp": 44, "ap": 28, "dp": 14, "dx": 12, "mv": 5, "hit": 92, "rng": [2, 3], "grow": [5, 4, 1, 2], "lv": 3},
	"guard": {"name": "城衛兵", "cls": "長槍兵", "wpn": "長槍", "ic": "lance", "wap": 13, "arm": "鎖子甲", "adp": 7, "hp": 40, "ap": 28, "dp": 12, "dx": 6, "mv": 4, "hit": 88, "rng": [1, 1], "grow": [6, 3, 2, 1], "lv": 3},
	"bowman": {"name": "王國弓兵", "cls": "弓手", "wpn": "長弓", "ic": "bow", "wap": 13, "arm": "皮甲", "adp": 4, "hp": 30, "ap": 26, "dp": 8, "dx": 8, "mv": 4, "hit": 88, "rng": [2, 3], "grow": [5, 3, 1, 1], "lv": 3},
	"knight": {"name": "王國騎士", "cls": "騎士", "wpn": "騎士劍", "ic": "sword", "wap": 16, "arm": "騎士板甲", "adp": 11, "hp": 60, "ap": 34, "dp": 18, "dx": 7, "mv": 5, "hit": 90, "rng": [1, 1], "grow": [8, 3, 3, 1], "lv": 5, "horse": true},
	"chip": {"name": "奇普", "cls": "盜賊", "wpn": "短刀", "ic": "dagger", "wap": 11, "arm": "綠披肩", "adp": 5, "hp": 56, "ap": 34, "dp": 19, "dx": 18, "mv": 6, "hit": 95, "rng": [1, 1], "grow": [5, 4, 1, 3], "lv": 5, "light": true, "thief": true},
	"friar": {"name": "隨軍僧侶", "cls": "僧侶", "wpn": "聖印", "ic": "magic", "wap": 12, "arm": "粗布僧袍", "adp": 3, "hp": 40, "ap": 26, "dp": 10, "dx": 8, "mv": 4, "hit": 96, "rng": [1, 2], "grow": [5, 3, 1, 1], "lv": 5, "magic": true, "holy": 30},
	"vera": {"name": "薇拉", "cls": "騎士隊長", "wpn": "銀獅長劍", "ic": "sword", "wap": 19, "arm": "騎士團鎧甲", "adp": 13, "hp": 124, "ap": 45, "dp": 26, "dx": 13, "mv": 6, "hit": 92, "rng": [1, 1], "grow": [9, 4, 3, 2], "lv": 8, "horse": true, "boss": true, "flee": true},
}
## 只在劇情出現的人
const NPC := {"king": "艾德溫四世", "duke": "奧德蘭公爵", "masked": "黑衣人", "dora": "朵拉", "ted": "老德"}
const ITEM := {"potion": {"name": "傷藥", "ic": "potion", "heal": 30}, "potion2": {"name": "上等傷藥", "ic": "potion", "heal": 60},
	"lance0": {"name": "騎槍", "ic": "lance", "ap": 15, "by": ["neo"]}, "spear": {"name": "鐵槍", "ic": "lance", "ap": 20, "by": ["neo"]}}

# 名稱、移動耗費（-1 不能走）、攻擊修正、防禦修正、閃避加成
const TERRAIN := {
	"grass": ["草地", 1, 0.05, 0.0, 0], "road": ["山道", 1, 0.05, 0.0, 0], "street": ["街道", 1, 0.05, 0.0, 0], "gate": ["城門", 1, 0.0, 0.05, 0], "forest": ["樹林", 2, -0.05, 0.10, 12],
	"cliff": ["懸崖", -1, 0.0, 0.0, 0], "wall": ["無法通行", -1, 0.0, 0.0, 0], "water": ["水面", -1, 0.0, 0.0, 0]}
const TCHAR := {".": "grass", "=": "road", ",": "street", "G": "gate", "d": "road", "c": "road", "~": "water", "r": "cliff", "R": "cliff",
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


## 傷害範圍 [最小, 最大]
static func damage(a, t, ta: Array, tt: Array) -> Array:
	var v: float = a.ap * (1.0 + ta[2]) - t.dp * (0.5 if CHAR[a.id].has("magic") else 1.0) * (1.0 + tt[3])  # 法術穿過一半防禦
	return [maxi(1, roundi(v * 0.9)), maxi(1, roundi(v))]


static func hit_rate(a, t, tt: Array) -> int:
	return clampi(a.hit + a.dx - t.dx - tt[4], 5, 100)


static func in_range(a, d: int) -> bool:
	return d >= a.rng[0] and d <= a.rng[1]


## 偷竊成功率
static func steal_rate(a, t) -> int:
	return clampi(55 + (a.dx - t.dx) * 4, 20, 95)


## 道具清單右側的數值：藥是 HP、兵器是 AP
static func effect(it: Dictionary) -> Array:
	return ["AP", it.ap] if it.has("ap") else ["HP", it.heal]


static func exp_gain(a, t, dmg: int, killed: bool) -> int:
	var v: float = (225.0 if t.boss else 90.0) * t.lv / a.lv * minf(1.0, (t.lv + 1.0) / a.lv)  # 等級領先兩級以上再打折，免得一個人越滾越強
	return maxi(1, int(v)) if killed else maxi(1, int(v * 0.5 * dmg / t.hp_max))
