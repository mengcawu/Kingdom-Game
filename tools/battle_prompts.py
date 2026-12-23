"""產生第 1～4 章全角色的戰鬥站姿／攻擊影片提示詞、雜兵參考圖與複製用網頁。用法：python3 tools/battle_prompts.py"""
import base64, html, io, os
from PIL import Image
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
O = os.path.join(R, "docs/handoff/battle_art/")
U = os.path.join(R, "game/assets/units/")

# id, 名稱, 章, 視角, 背景, 參考圖種類, 代名詞, 身分, 外型, 站姿, 動作類型, 動作（四段）, 規則
C = [
("lorn","洛恩",1,"back","green","sheet","he","the young swordsman hero",
 "short messy chestnut-brown hair, a dark navy sleeveless high-collar fitted vest, a brown leather strap crossing the back, one round steel shoulder plate on his RIGHT shoulder with a short royal-blue cape hanging from it, brown leather bracers, two brown belts, a brown scabbard, dark navy trousers, brown knee boots with folded cuffs.",
 "Wide low stance, knees bent. A long straight steel sword held in both hands in front of him, the blade pointing diagonally up to the upper-left.",
 ("raises the sword with both hands up and back over his RIGHT shoulder, torso twisting","cuts FAST in one big diagonal toward the lower-left","holds the end pose with the blade low, cape flaring","brings the sword back to the ready stance"),
 "Exactly one sword, always the same length, both hands always on it."),
("neo","尼奧",1,"back","green","sheet","he","the young lancer",
 "short wine-red Caesar haircut, a small silver earring on his left ear, a long deep-maroon coat worn open with a very tall stand-up collar and thin silver trim, a slim brown belt, white trousers, dark-brown boots. From behind, the maroon coat covers his back. He is on foot: no horse.",
 "Feet apart, knees slightly bent. A long lance with a plain steel tip is held in both hands across his body at waist height, the tip pointing toward the upper-left, the butt behind him toward the lower-right.",
 ("pulls the lance straight back with both hands, torso twisting, elbows back, the tip still aimed at the upper-left","thrusts the lance FAST in one straight line toward the upper-left, both arms fully extended","holds the full extension, coat tails swinging forward","draws the lance back to the ready position"),
 "Exactly one lance, always one rigid straight shaft, both hands always on it. It is a thrust, not a swing."),
("gray","葛雷",1,"back","green","sheet","he","the veteran heavy knight",
 "short messy wine-red hair with grey at the temples, a short full wine-red beard (only its edge may show), heavy dark-steel plate armour with big round shoulder plates, a short dark wine-red tabard at the waist, steel boots. No cape, no helmet.",
 "Feet wide, very solid. A dark-steel kite shield with a wine-red border on his LEFT arm (LEFT side of the image), raised in front of him. A broadsword in his RIGHT hand (RIGHT side of the image), blade upright beside his shoulder.",
 ("lifts the broadsword slowly high above his right shoulder, the shield staying in front, his weight sinking","chops the sword down hard and FAST toward the lower-left","stays low with the blade down, heavy and still","raises the sword back to the ready position"),
 "Exactly one sword and one shield; the shield never leaves his left arm. Heavy armour, slow wind-up, hard hit."),
("bandit","山賊",1,"front","green","sprite","he","the mountain bandit",
 "messy black-brown hair, a dark blood-red headband, a dark slate-grey cloth mask over nose and mouth, a ragged sleeveless chestnut-brown leather jerkin, a wide black belt with an iron buckle, one round blue-grey steel plate on his LEFT shoulder (RIGHT side of the image) with a brown strap, dark leather bracers, baggy dark-olive trousers, dull-beige shin wraps, heavy brown boots.",
 "Feet apart, crouching a little like a brawler. A small one-handed axe in his RIGHT hand (LEFT side of the image), raised beside his head. His left hand is open in front of him.",
 ("pulls the axe up and back behind his head","chops the axe down FAST toward the lower-right","holds the bent-over end pose","straightens up and returns to the ready stance"),
 "Exactly one small axe, always in his right hand."),
("archer","山賊弓手",1,"front","magenta","sprite","he","the bandit archer",
 "a dark-green hood and short scarf over messy brown hair, face visible, a worn brown leather vest, bare forearms, tan trousers, brown boots, a brown quiver on his back with a few arrows.",
 "Feet apart, body turned a little sideways. A wooden bow in his LEFT hand (RIGHT side of the image), held upright and pointing toward the lower-right. His right hand holds one arrow on the string, not drawn yet.",
 ("raises the bow and draws the string back slowly to his cheek, aiming toward the lower-right","releases: the string snaps forward and the arrow leaves instantly; from this moment there is NO arrow in the picture","holds the release pose, right hand open beside his cheek","lowers the bow and puts a new arrow on the string, back to the ready stance"),
 "Exactly one bow, never bending the wrong way. Only one thin bowstring."),
("brugg","布魯格",1,"front","green","sheet","he","the bandit chief",
 "a completely bald head, heavy black eyebrows, a short thick black beard, a scar across his LEFT eyebrow, an orange-red bandana tied around his neck, a thick brown fur mantle over both shoulders, a sleeveless dark-brown studded leather vest, huge bare muscular arms, a wide black belt, baggy dark-grey trousers, brown boots.",
 "Feet wide, a huge heavy man. One big battle axe held in both hands diagonally in front of his chest, the axe head at the upper-left of the image. An arrogant grin.",
 ("lifts the big axe above his head and swings it once in a slow, heavy circle overhead","smashes the axe down FAST toward the lower-right with his whole body","stays bent forward with the axe head low, a heavy pause","pulls the axe back up to the ready position"),
 "Exactly one axe with ONE axe head, both hands always on the shaft. He feels heavy: long wind-up, sudden hit."),
("nicole","妮可",2,"back","magenta","sheet","she","the young archer girl",
 "honey-blonde hair in a HIGH PONYTAIL tied with a mustard-yellow ribbon, a cream-white shirt with rolled sleeves, a mustard-yellow scarf, a brown leather vest, a brown belt, dark-olive shorts, brown boots, a brown quiver crossing her back diagonally with arrow tips behind her RIGHT shoulder.",
 "Feet apart, light on her feet. A small wooden short bow in her LEFT hand (LEFT side of the image), held upright and pointing toward the upper-left. Her right hand holds one arrow on the string, not drawn yet.",
 ("raises the bow and draws the string back to her cheek, aiming toward the upper-left","releases: the string snaps forward and the arrow leaves instantly; from this moment there is NO arrow in the picture","holds the release pose, right hand open, ponytail swinging","lowers the bow and puts a new arrow on the string, back to the ready stance"),
 "Exactly one bow, never bending the wrong way. Only one thin bowstring."),
("guard","城衛兵（長槍兵）",2,"front","green","sprite","he","the city guard spearman",
 "a round open-faced grey steel helmet covering the ears, a young clean-shaven face, a completely plain royal-blue tabard with no emblem and no pattern over grey chain-mail sleeves, a dark belt with a light-grey highlight, a short white cloth below the belt, dark-brown boots.",
 "Feet apart in a disciplined military stance. A long spear in his RIGHT hand (LEFT side of the image), the tip pointing toward the lower-right at chest height. A small round grey steel shield on his LEFT arm (RIGHT side of the image) in front of his body.",
 ("pulls the spear straight back beside his hip, shield up","thrusts the spear FAST in one straight line toward the lower-right","holds the extended thrust","pulls the spear back to the ready position"),
 "Exactly one spear, always one rigid straight shaft, and one round shield. It is a thrust, not a swing."),
("knight","王國騎士",2,"front","green","sprite","he","the kingdom knight",
 "a closed polished-steel great helm with one narrow dark eye slit and breathing holes, a blue feather plume on top, silver plate armour, a royal-blue tabard with a thin gold edge and no emblem, steel boots. The face is never visible.",
 "Feet apart, upright and disciplined. A straight steel longsword in his RIGHT hand (LEFT side of the image), blade upright. A royal-blue heater shield with a gold border and no emblem on his LEFT arm (RIGHT side of the image) in front of his body.",
 ("raises the sword above his right shoulder, the shield staying in front","cuts FAST diagonally down toward the lower-right","holds the end pose with the blade low","raises the sword back to the ready position"),
 "Exactly one sword and one shield; the shield never leaves his left arm. The visor never opens."),
("chip","奇普",3,"back","magenta","sheet","he","the young thief",
 "an olive-green hood that is always UP with a thin brass trim line, a short olive hooded cloak to the waist, a dark-charcoal jacket, a brown belt with small pouches and an empty dagger sheath across the back of the belt, dark-brown trousers, dark-brown boots. Slim and short.",
 "Low crouch, heels light, ready to spring. One short dagger in his RIGHT hand (RIGHT side of the image), held in a reverse grip near his hip. His left hand is forward for balance.",
 ("crouches lower and coils, pulling the dagger back behind his right hip","slashes FAST across from right to upper-left in one short, sharp arc","holds the end pose, cloak flaring","slips back into the low ready crouch"),
 "Exactly one short dagger. Quick and light: short wind-up."),
("friar","僧侶（大地色）",3,"front","green","sprite","he","the hooded friar",
 "a flat wide-brimmed brown cap with ONE round yellow gem in the centre of the band, worn over a brown cloth hood that covers only the head and the tops of the shoulders; the face is completely black shadow with only two small warm glowing eyes; a plain light-tan monk's robe with wide sleeves and a brown rope belt with a hanging end; dark-brown shoes. Earth tones only. No beard, no visible skin on the face, no weapon.",
 "Standing upright and still, both hands hidden together inside the wide sleeves in front of the belly, head slightly lowered.",
 ("slowly draws both hands out of the sleeves and raises them in front of his chest, palms facing each other","spreads both arms forward toward the lower-right with open palms in one sudden gesture","holds the gesture, sleeves hanging","lowers his arms and folds his hands back into the sleeves"),
 "No weapon, no staff. The face stays black with two eyes at all times. Do NOT draw any magic light: the game adds it later."),
("vera","薇拉（敵方・正面）",3,"front","magenta","sheet","she","the kingdom knight captain",
 "long dark-brown wavy hair, side-parted and falling over her LEFT shoulder, dark-brown eyes, polished silver plate armour with round shoulder plates and thin gold edging, an emerald-green tabard over the chest with a tiny gold lion, a short emerald-green cape, silver boots, an empty dark-green scabbard at her LEFT hip. On foot: no horse, no helmet.",
 "Feet apart, elegant fencing stance, chin up, determined eyes. A straight steel longsword in her RIGHT hand (LEFT side of the image), the blade pointing up and toward the lower-right enemy. Her left hand is held back for balance.",
 ("draws the sword back beside her right shoulder, torso twisting","cuts FAST in one clean diagonal toward the lower-right","holds the elegant end pose, cape and hair flaring","brings the sword back to the ready stance"),
 "Exactly one sword. Precise and graceful, never wild."),
("vera_back","薇拉（加入後・背面）",3,"back","magenta","sheet","she","the kingdom knight captain",
 "long dark-brown wavy hair falling over her LEFT shoulder, polished silver plate armour with round shoulder plates and thin gold edging, a short emerald-green cape covering her upper back, silver boots, an empty dark-green scabbard at her LEFT hip (LEFT side of the image). On foot: no horse, no helmet.",
 "Feet apart, elegant fencing stance. A straight steel longsword in her RIGHT hand (RIGHT side of the image), the blade pointing up and toward the upper-left. Her left hand is held back for balance.",
 ("draws the sword back beside her right shoulder, torso twisting","cuts FAST in one clean diagonal toward the lower-left","holds the elegant end pose, cape and hair flaring","brings the sword back to the ready stance"),
 "Exactly one sword. Precise and graceful, never wild."),
("serene","瑟琳",4,"back","green","sheet","she","the young cleric",
 "very long straight silver-lavender hair covering most of her back, a thin braid on her LEFT side with a tiny white ribbon, a long white cleric's robe with a lavender sash and thin gold trim, a short white capelet, white boots.",
 "Standing upright, calm, feet close together. A slim white staff topped with a small pale-violet crystal in her RIGHT hand (RIGHT side of the image), held upright. Her left hand rests on her chest.",
 ("takes the staff in both hands and lifts it slowly above her head","points the staff forward toward the upper-left in one clear gesture","holds the gesture, hair and robe drifting","lowers the staff back to the ready stance"),
 "Exactly one staff with ONE crystal. Do NOT draw any magic light, glow or particles: the game adds them later."),
("merc","私兵（彎刀傭兵）",4,"front","green","sprite","he","the hired swordsman",
 "short spiky jet-black hair, sharp dark eyes, a small scar on one cheek, a dark-purple scarf and a short dark-purple cape, small grey steel shoulder plates, fitted black leather armour, a brown belt pouch, black trousers and boots.",
 "Feet apart, loose and dangerous. One curved sabre in his RIGHT hand (LEFT side of the image), blade up beside his shoulder. His left hand is low and open.",
 ("draws the sabre back across his right shoulder","slashes FAST diagonally down toward the lower-right","holds the end pose, cape flaring","swings the sabre back to the ready position"),
 "Exactly one curved sabre, always the same length."),
("heavy","重甲兵",4,"front","green","sprite","he","the heavy armoured soldier",
 "a closed black iron helmet with two short curved horns and a thin glowing-red eye slit, thick matt-black plate armour, a short dark-red cloth at the waist, black iron boots. The face is never visible. Very broad and heavy.",
 "Feet wide, like a wall. A large square-headed iron war hammer in his RIGHT hand (LEFT side of the image), raised beside his head. A tall black shield with a red border on his LEFT arm (RIGHT side of the image) covering half his body.",
 ("lifts the hammer slowly high above his head, leaning back, the shield staying in front","smashes the hammer down FAST toward the lower-right","stays bent with the hammer head low, a heavy pause","drags the hammer back up to the ready position"),
 "Exactly one hammer with ONE head and one shield. He feels extremely heavy: long wind-up, sudden hit."),
("mage","法師",4,"front","green","sprite","he","the hooded mage",
 "a big dark-violet pointed hood; the face is completely black shadow with only two small glowing pale-yellow eyes; a long dark-violet robe with gold trim on the edges and cuffs, a short burgundy collar piece over the shoulders with a gold lower edge, a crimson inner robe visible at the open front, a small gold clasp at the neck, black gloves. Simple large shapes. No weapon, no staff.",
 "Standing upright, slightly hunched, both arms low and a little away from the body, black-gloved hands open.",
 ("raises both hands slowly to chest height, fingers curling as if holding an invisible ball","throws both open palms forward toward the lower-right in one sudden gesture","holds the gesture, robe and sleeves billowing","lowers his arms back to the ready stance"),
 "No weapon, no staff. The face stays black with two eyes at all times. Do NOT draw any magic light, fire or ball: the game adds it later."),
("lucian","盧西安",4,"front","green","sheet","he","the enemy commander",
 "dark-brown hair slicked back with one loose strand over the forehead, cold grey eyes, a small dark goatee, glossy black armour with angular shoulder plates and dark-purple trim, a tiny silver crescent emblem on the chest, a long black cape with purple lining, black boots, an empty scabbard at his LEFT hip.",
 "Upright and arrogant, feet slightly apart. A slim sabre in his RIGHT hand (LEFT side of the image), the point low toward the lower-right. His left hand rests behind his back.",
 ("raises the sabre slowly to a salute in front of his face, then draws it back","cuts FAST in one wide clean stroke toward the lower-right, his left hand still behind his back","holds the end pose, cape flaring, cold expression","lowers the sabre back to the ready stance"),
 "Exactly one slim sabre. Cold and controlled, only one arm attacks."),
]
BG = {"green": ("pure green", "#00FF00"), "magenta": ("pure magenta", "#FF00FF")}
PR = {"he": ("he","his","him","He","His"), "she": ("she","her","her","She","Her")}
BIG = {"neo","guard","brugg","heavy"}  # 長兵器／大動作：人物縮小

# 全角色共用，一個字都不要改；規則來源 docs/handoff/BATTLE_ART_RULES.md
STYLE = """STYLE, hand-inked comic figure for an early-1990s medieval fantasy strategy game. Not a painting, not 3D, not pixel art, not modern anime:
- LINES: solid pure black ink, uniform bold line around the figure and around EVERY separate part and armour piece. Muscles and cloth folds are only a few short tapered black strokes.
- COLOUR: one single deep, dark, saturated colour per part. Neighbouring parts have clearly different colours. Black or very dark clothing is painted dark blue-grey or dark purple-grey, so it stays clearly lighter than the black lines.
- SHADING: each part is rounded like a tube by a smooth airbrushed fade to a much darker tone of the same colour along its edges; the middle stays flat.
- FORBIDDEN: texture, brush strokes, hatching, dirt, scratches, fabric or leather grain, noise, rim light, glow, white highlights.
- BODY: heroic adult, small head (1/7 of the height), broad shoulders, long strong legs. Narrow eyes. Never chibi."""

def still(c):
    i,n,ch,v,bg,ref,p,who,look,pose,act,rule = c
    he,his,him,He,His = PR[p]; bn,hx = BG[bg]; h = 45 if i in BIG else 52; top = 42 if i in BIG else 35
    if v == "back":
        view = f"""VIEWPOINT: seen from BEHIND, a back three-quarter view from slightly above, exactly like the FIRST image. {He} faces AWAY from the viewer, toward the UPPER-LEFT, where an unseen enemy stands. We see the back of {his} head, {his} back and the backs of {his} legs. {His} face is NOT visible.
LEFT / RIGHT: because we see {him} from behind, {his} LEFT hand is on the LEFT side of the image and {his} RIGHT hand is on the RIGHT side of the image."""
        comp = f"slightly RIGHT of center: body centered at about 60% of the image width. At least 25% of the width to the RIGHT and 35% to the LEFT is empty."
    else:
        view = f"""VIEWPOINT: seen from the FRONT, a front three-quarter view from slightly above. {He} is an ENEMY standing on the left side of a battle scene: {his} chest and face are turned toward the viewer and slightly toward the LOWER-RIGHT, where an unseen opponent stands. {His} front is clearly visible. NOT a side profile, NOT seen from behind.
LEFT / RIGHT: because we see {him} from the front, {his} RIGHT hand is on the LEFT side of the image and {his} LEFT hand is on the RIGHT side of the image."""
        comp = f"slightly LEFT of center: body centered at about 40% of the image width. At least 25% of the width to the LEFT and 35% to the RIGHT is empty."
    design = "from the SECOND image (character design sheet): copy face, hair and outfit from it, but NOT its drawing style" if ref == "sheet" else "(described in words)"
    return f"""Use the FIRST image ONLY for drawing style: same bold black ink lines, same flat dark colours with airbrushed dark edges, same small-head heroic proportions, same camera angle, same figure size in the frame. Draw a DIFFERENT character: {who}. Do NOT copy the first image's face, hair, clothes or weapon. One single character, full body.

DESIGN {design}:
{look}

{view}

POSE: {pose}

{STYLE}

FRAME, 16:9: {his} full height is about {h}% of the image height, the top of {his} head is no higher than {top}% down from the top edge. {He} stands {comp} The whole weapon, hair and cloth stay far away from every image edge. Both feet fully visible near the bottom.

BACKGROUND: one completely flat {bn} {hx} edge to edge. No {bg} light on the character. No ground, no shadow, no gradient, no effects, no text.
"""

T = {"heavy": ((0.4,1.7,2.0,2.6,3.4)), "bow": ((0.4,1.6,1.8,2.4,3.4)), "cast": ((0.4,1.5,1.8,2.7,3.4)), "norm": ((0.4,1.1,1.4,2.0,3.2))}
KIND = {"gray":"heavy","brugg":"heavy","heavy":"heavy","archer":"bow","nicole":"bow","friar":"cast","serene":"cast","mage":"cast"}
def video(c):
    i,n,ch,v,bg,ref,p,who,look,pose,act,rule = c
    he,his,him,He,His = PR[p]; bn,hx = BG[bg]; t = T[KIND.get(i,"norm")]
    keep = (f"{He} keeps {his} BACK to the camera the entire time; {his} face is never shown." if v=="back" else
            f"{He} keeps facing the viewer and slightly toward the LOWER-RIGHT the entire time; {he} never turns {his} back.")
    return f"""4-second battle attack animation, ONE continuous shot, camera completely fixed: no zoom, no pan, no cuts. Start exactly from the first frame. {keep}

Exact timing:
0.0-{t[0]}s HOLD: exactly the stance of the first frame, still.
{t[0]}-{t[1]}s WIND-UP: {he} {act[0]}.
{t[1]}-{t[2]}s HIT: {he} {act[1]}.
{t[2]}-{t[3]}s FREEZE: {he} {act[2]}.
{t[3]}-{t[4]}s RECOVER: {he} {act[3]}.
{t[4]}-4.0s HOLD: exactly the same stance and position as the first frame.

IMPORTANT: {he} attacks ON THE SPOT. No running, no dashing, no stepping, no jumping. The feet stay planted in the same place; only the knees, hips, torso and arms move. Clear, snappy key poses like a 1990s game sprite: hold each pose, move fast between poses.

Rules: {rule} Everything stays inside the frame. Same character, face, outfit, colours, proportions as the first frame. Every frame looks like a separate hand-inked drawing: the same solid black ink lines around every part, the same flat colours, always sharp and in focus. Never turn into a painting, 3D or realistic video. No texture appears.
Background stays flat solid {bn} {hx} for the whole clip. No slash trail, no motion blur, no smear, no ghosting, no sparks, no light effects, no shadow, no ground, no text, no sound.
"""

def thumb(i, v):
    i = i.replace("_back",""); s = Image.open(f"{U}{i}/{i}_walk_{v}_1.png").convert("RGBA").resize((80,80),0)
    b = io.BytesIO(); s.save(b,"PNG"); return base64.b64encode(b.getvalue()).decode()

def main():
    os.makedirs(O+"ref", exist_ok=True)
    md = ["# 第 1～4 章戰鬥圖提示詞（由 tools/battle_prompts.py 產生，請改腳本不要改這份）\n"]; cards = []
    for ch in (1,2,3,4):
        cards.append(f"<h2>第 {ch} 章</h2>")
        for c in [c for c in C if c[2]==ch]:
            r1 = "lorn_still.png" if c[3]=="back" else "bandit_still.png"; r2t = f"　② {c[1].split('（')[0]}的一般比例三視圖（你雲端那張）" if c[5]=="sheet" else "（只放這一張）"
            done = os.path.exists(f"{O}still/{c[0]}_still.png")
            face = "背面・朝左上" if c[3]=="back" else "正面・朝右下"
            s,v = still(c), video(c)
            md += [f"\n## 第 {ch} 章｜{c[1]}｜{face}\n", f"參考圖：① {r1}{r2t}\n", "### 1. 站姿（16:9）\n```\n"+s+"```\n", "### 2. 攻擊影片（第一格放站姿圖）\n```\n"+v+"```\n"]
            def box(t, txt): return f"<div class=p><div class=h><b>{t}</b><button>複製</button></div><textarea readonly rows=7>{html.escape(txt)}</textarea></div>"
            cards.append(f"<section><header><img alt='' src='data:image/png;base64,{thumb(c[0],c[3])}'><div><h3>{c[1]}</h3><p>{face}　背景{'綠' if c[4]=='green' else '洋紅'}</p>{"" if done else f"<p>參考圖：① {r1}{r2t}</p>"}<p>存檔名：{c[0]}_still.png、{c[0]}_atk.mp4</p></div></header>{"<p>站姿已有標準圖："+c[0]+"_still.png，直接做影片。</p>" if done else box('1. 站姿（FLOW，16:9）',s)}{box('2. 攻擊影片（MUSE，第一格放站姿圖）',v)}</section>")
    open(O+"PROMPTS.md","w").write("\n".join(md))
    page = """<!DOCTYPE html><html lang="zh-Hant"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>戰鬥圖提示詞 第1-4章</title><style>
:root{color-scheme:light dark}body{font:16px/1.6 system-ui,"Noto Sans TC",sans-serif;max-width:860px;margin:auto;padding:16px;background:light-dark(#f6f3ec,#1b1917);color:light-dark(#26211b,#ece6da)}
h1{font-size:24px}h2{margin:36px 0 8px;font-size:20px}h3{margin:0;font-size:18px}section{background:light-dark(#fff,#26231f);border:1px solid light-dark(#d9d2c3,#403a32);border-radius:8px;padding:14px;margin:14px 0}
header{display:flex;gap:14px;align-items:center}header p{margin:0;font-size:14px;overflow-wrap:anywhere}img{image-rendering:pixelated;width:80px;height:80px;background:#64822a;border-radius:6px;flex:none}
.p{margin-top:12px}.h{display:flex;justify-content:space-between;align-items:center;margin-bottom:6px}button{font:inherit;padding:8px 18px;min-height:44px;border:0;border-radius:6px;background:#8a4b1f;color:#fff;cursor:pointer}
textarea{width:100%;box-sizing:border-box;font:13px/1.5 ui-monospace,monospace;border:1px solid light-dark(#d9d2c3,#403a32);border-radius:6px;padding:8px;background:light-dark(#fbf9f4,#1f1c19);color:inherit}</style>
<h1>戰鬥圖提示詞：第 1～4 章</h1><p>每個角色兩步：先用 FLOW 出站姿，再把站姿當第一格放進 MUSE。參考圖順序不能對調。畫風段落全角色相同，不要改字。背面角色一律參考 lorn_still.png，正面角色一律參考 bandit_still.png，不要拿其他成品當畫風參考。</p>"""+"".join(cards)+"""
<script>document.querySelectorAll('button').forEach(b=>b.onclick=async()=>{const t=b.closest('.p').querySelector('textarea');t.focus();t.select();t.setSelectionRange(0,t.value.length);let ok=false;try{ok=document.execCommand('copy')}catch(e){}if(!ok){try{await navigator.clipboard.writeText(t.value);ok=true}catch(e){}}b.textContent=ok?'已複製':'已選取，請手動複製';setTimeout(()=>b.textContent='複製',1800)})</script></html>"""
    open(O+"prompts.html","w").write(page)
    print(len(C),"組；最長站姿",max(len(still(c)) for c in C),"字元；最長影片",max(len(video(c)) for c in C))
main()
