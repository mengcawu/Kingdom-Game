"""產生開場動畫（20 秒、6 鏡）與開頭選單畫面的提示詞、參考圖、複製用網頁。用法：python3 tools/intro_prompts.py"""
import base64, html, io, os
from PIL import Image
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
O = os.path.join(R, "docs/handoff/intro/")
A = os.path.join(R, "game/assets/")
os.makedirs(O, exist_ok=True)

STYLE = """STYLE: hand-painted 1990s Japanese fantasy anime key art, like the opening of a classic strategy RPG: confident dark ink outlines, cel shading with painterly light, rich deep colours, dramatic rim light, detailed background. ONE consistent style: exactly the drawing style, face style and adult proportions of the reference image. NOT photorealistic, NOT 3D, NOT chibi, NOT pixel art, NOT modern glossy mobile-game art.
FRAME: 16:9 widescreen, one single full-bleed picture. No panels, no split screen, no border, no text, no letters, no logo, no watermark, no user interface."""
STYLE0 = STYLE.replace(" ONE consistent style: exactly the drawing style, face style and adult proportions of the reference image.", " Match the ink lines, colours and shading of the reference image (use it for the drawing style ONLY; do not draw its people).")
REF = "REFERENCE: the attached image is a character sheet on a grey background. Copy each person's face, hair, clothes and colours from it exactly. Do not copy its layout, its grey background or its poses. Draw each person only once, no extra main characters."
VID = "Same drawing style, same faces, same clothes and same colours as the first frame for the whole clip: hand-drawn 1990s anime, clean ink lines, always sharp. Never turn into 3D, realistic video or a blurry painting. No new people appear, nobody changes clothes, no weapon changes shape. No cuts, no text, no subtitles, no logo, no dialogue, no singing."

S = [
("1", "五行魔神", "0–4 秒", "ref_style.png",
f"""Opening shot of a fantasy epic: the age of the five elemental demon gods, a thousand years ago.

SCENE: a burning night battlefield under a torn, swirling storm sky. Five COLOSSAL demon gods, each as tall as a mountain, stand side by side in a wide half circle, seen from far below at ground level. Only their upper bodies rise out of smoke and clouds; they are mostly dark silhouettes with glowing eyes and glowing cracks. In the foreground, very small, the black silhouettes of ancient soldiers with spears and broken banners, to show the enormous scale.

THE FIVE, from left to right, each clearly different in shape and colour of light:
1. WOOD: a giant of twisted ancient trees and thorny vines, antler-like branches, green glow.
2. FIRE: a giant of black volcanic rock with a crown of flames, molten orange cracks.
3. METAL (in the centre, the tallest): a giant of cast steel and dark gold plates, a faceless helmet with one horizontal slit of golden light, like an enormous living suit of armour.
4. EARTH: a broad, heavy giant of cliffs and boulders, a mountain ridge on its shoulders, amber glow.
5. WATER: a giant of dark deep-sea water, long flowing fins and tentacle-like currents, cold blue glow.

These are ORIGINAL designs: do not resemble any existing game, film or anime monster.
LIGHT: each demon god lights the clouds around it in its own colour; the ground stays almost black.""",
"""4-second shot. The camera moves very slowly upward and slightly forward, one smooth move.
0.0-0.8s: almost dark, smoke drifts, small fires flicker, the banners of the tiny soldiers flutter.
0.8-3.0s: the eyes and cracks of the five giants light up ONE AFTER ANOTHER from left to right: green, orange, gold, amber, blue. Each time, the clouds around that giant glow in its colour.
3.0-4.0s: the steel giant in the centre slowly raises its head and its golden slit flares very bright.
The giants move extremely slowly and heavily, like mountains. They do not walk and do not attack.
Sound: deep rumble, wind, distant thunder."""),
("2", "四國旗幟", "4–7 秒", "ref_style.png",
f"""Four nations raise their banners, one hundred years after the war.

SCENE: the top of a high windy fortress wall at bright morning, white clouds racing across a blue sky. FOUR tall war banners on wooden poles stand in one diagonal row, from very large in the left foreground to smaller toward the right background, all streaming in the same wind toward the right. Behind them, far below, wide plains with marching columns of soldiers as tiny dots, a river and a walled capital city with towers.

THE FOUR BANNERS, front to back, each ONE plain cloth colour with ONE simple bold emblem, no letters:
1. KINGDOM (front, largest): royal blue cloth, gold border, a gold diamond in the centre.
2. SEA FEDERATION: teal cloth, silver border, three silver waves.
3. FIRE COUNTRY: crimson cloth, black border, a black mountain with a gold flame on top.
4. EMPIRE: ochre-yellow cloth, dark-brown border, a dark-brown square tower.

Heavy real cloth with stitched edges and slightly worn, frayed ends. No people in the foreground.
The emblems are ORIGINAL: no real country's flag, no real coat of arms, no eagle, no cross, no star.""",
"""4-second shot. The camera glides slowly along the row of banners from left to right, one smooth move.
The four heavy banners snap and ripple strongly in the wind, each one a little later than the one before it. Their emblems stay exactly the same shape and stay readable. Clouds race across the sky, cloud shadows run over the plains, the tiny marching columns creep forward.
At 3.0s a dark cloud shadow sweeps over the whole wall from the right and the light turns cold.
Sound: strong wind, flapping cloth, a distant war horn."""),
("3", "惡勢力", "7–10 秒", "ref_villains.png",
f"""The villains. {REF}

SCENE: a dark throne hall at night, tall narrow windows behind them, lightning outside, long black-and-purple curtains. Low camera angle, looking up at them, they fill the frame from the knees up.

PEOPLE:
- CENTRE, nearest and largest: THE DUKE, a cold, dignified nobleman in his fifties: silver-grey hair slicked back into a low ponytail, clean-shaven lean face, amber eyes, long deep-purple coat with silver embroidery, big black fur collar, silver crescent clasp at the throat, black gloves. His right hand is raised beside his face, palm up, fingers slightly bent, and violet lightning crackles in the palm and lights his face from below. A very slight, cold smile.
- LEFT, one step behind him: THE COMMANDER: dark-brown slicked-back hair, thin moustache and small pointed goatee, glossy black plate armour with thin dark-purple edges, long black cape, his hand on the hilt of a slim sword.
- RIGHT, two steps behind, half in shadow: THE MASKED MAN: black hood, black cloth mask over nose and mouth with a small silver crescent, only his pale cold eyes visible, black leather coat.
- Far in the background, only as faint dark shapes with a tiny silver glint: five or six more hooded figures.

LIGHT: violet light from the duke's hand, cold blue lightning from the windows, deep black shadows.""",
"""4-second shot. The camera pushes in very slowly toward the duke's face, one smooth move.
0.0-1.0s: nearly dark, only outlines; lightning flashes once outside and shows all of them.
1.0-3.0s: violet lightning grows in the duke's raised palm, small arcs run around his fingers and light his face from below. He closes the fingers slowly. The commander's thumb pushes his sword a finger's width out of its scabbard. The masked man does not move, only his eyes turn toward the camera.
3.0-4.0s: the duke closes his fist, the light goes out, the picture falls almost to black.
Mouths stay closed.
Sound: thunder, electric crackle, silence at the end."""),
("4", "主角群（上）洛恩・尼奧・葛雷", "10–13 秒", "ref_heroes_a.png",
f"""The heroes, first group. {REF}

SCENE: a mountain fortress wall at sunset, burning golden-orange sky, sparks and dust in the air, broken palisades and smoke behind them. Dynamic low camera angle. Three men seen from the thighs up, facing the camera, side by side but at different depths, ready for battle. Determined, heroic, hot-blooded.

PEOPLE:
- CENTRE, nearest: LORN, the young hero: messy short dark-brown hair, brown eyes, sleeveless dark-navy vest open at the collar, bare muscular arms, one steel shoulder plate on his LEFT shoulder with a bright-blue half cape and a small golden bird clasp, brown leather straps and bracers. He holds a long straight steel sword with both hands, blade pointing diagonally up, a line of sunset light running along the blade.
- LEFT, one step behind: NEO, the young lancer: very short wine-red Caesar haircut, small silver earring, long deep-maroon coat with a very tall stand-up collar worn open over a light steel breastplate, white trousers. A long lance with a plain steel tip rests on his shoulder. A confident half smile.
- RIGHT, one step behind: GRAY, the veteran heavy knight: short wine-red hair with grey temples, full short beard, weathered grey steel plate armour with scratches, brown padded collar. A tall grey steel kite shield on one arm, a broadsword in the other hand. Stern face.

Each person has exactly two arms and one weapon. No helmets.""",
"""4-second shot. The camera makes one slow move from low left to centre while pushing in a little.
0.0-1.2s: wind blows from the left: hair, the blue half cape and the maroon coat stream to the right, sparks fly past.
1.2-2.2s: Neo swings the lance down from his shoulder into both hands; Gray plants his shield in front of him with a heavy thud.
2.2-3.2s: Lorn raises his eyes to the camera and lifts his sword in front of his face; bright sunset light flashes along the blade from the guard to the tip.
3.2-4.0s: all three hold their pose, only cloth and hair move.
Mouths stay closed. Every hand keeps the same weapon.
Sound: wind, steel, a rising drum."""),
("5", "主角群（下）妮可・奇普・瑟琳", "13–16 秒", "ref_heroes_b.png",
f"""The heroes, second group. {REF}

SCENE: the same mountain fortress wall at sunset, golden-orange sky, sparks in the air. Dynamic slightly low camera angle. Three young adults seen from the thighs up, facing the camera, at different depths.

PEOPLE:
- LEFT, nearest: NICOLE, the archer: honey-blonde high ponytail with a mustard-yellow ribbon, mustard neck scarf, cream shirt with rolled-up sleeves, brown leather vest, long leather guard on her left forearm, a quiver behind her shoulder. She draws a wooden recurve bow to her cheek, one arrow, aiming past the camera, sharp eyes.
- RIGHT, a little lower, crouching on the edge of the wall: CHIP, the thief: olive-green hood UP over messy black hair, green eyes, cheeky grin, short olive shoulder cape, dark vest over a cream shirt with pushed-up sleeves. One dagger held in a REVERSE GRIP (the blade points down from the bottom of his fist).
- CENTRE, one step behind, standing tall and calm: SERENE, the cleric: very long straight silver-lavender hair with a thin braid and a white ribbon, violet eyes, white shoulder capelet and long white robe with gold hems and a lavender sash, fully covered and modest. She holds a tall silver staff with a gold ring at the top; soft lavender-white light glows inside the ring and around her.

Each person has exactly two arms and one weapon.""",
"""4-second shot. The camera makes one slow move from low right to centre while pushing in a little.
0.0-1.2s: wind blows from the left: the blonde ponytail, the yellow ribbon and the long silver hair stream to the right, sparks fly past.
1.2-2.2s: Chip spins his dagger ONCE around his finger and catches it again in the same reverse grip, still grinning.
2.2-3.0s: the light in the ring of Serene's staff grows bright and soft light rises around all three.
3.0-3.4s: Nicole releases the arrow; it flies past the camera, out of the frame on the left.
3.4-4.0s: all three hold their pose, only cloth and hair move.
Mouths stay closed.
Sound: wind, bowstring, a soft bell, drums rising."""),
("6", "灰鷹旗・全員背影（同時是選單畫面）", "16–20 秒", "ref_backs.png",
f"""The title picture of the game: the mercenary band looks toward the capital at dawn. {REF} The sheet shows them from behind: use exactly these clothes from behind.

COMPOSITION (very important): the picture is the background of a title menu.
- The LEFT 45% of the picture stays CALM and rather dark, with no people and no bright details: only a dark valley in morning mist, soft clouds and distant blue mountains. The game title and the menu will be placed there later.
- All people stand in the RIGHT half, on a rocky cliff edge that rises from the bottom right corner.
- Keep the lowest 8% of the picture plain dark rock and grass.

PEOPLE: six people seen FROM BEHIND, full body, standing in a loose group on the cliff and looking toward the horizon on the left. From left to right:
1. CHIP, crouching at the very edge: olive-green hood and short cape.
2. LORN, standing in front on the highest rock, the main figure: messy dark-brown hair, dark-navy vest, bright-blue half cape blowing in the wind, his long sword pointing down in his right hand.
3. SERENE: very long silver-lavender hair, white robe, silver staff with a gold ring.
4. GRAY, broad and heavy: grey steel armour, kite shield.
5. NEO: short wine-red hair, long deep-maroon coat, the long lance upright beside him.
6. NICOLE: high honey-blonde ponytail with a yellow ribbon, brown vest, quiver, bow in her hand.
All faces are turned away; at most a thin edge of a cheek is visible.

THE BANNER: behind them on the right a tall pole with one big worn banner streaming to the left above their heads: dark slate-grey cloth with ONE simple silver-white emblem, a hawk with spread wings seen from the front. Original emblem, no letters.

HORIZON: far away in the centre a walled capital city with towers in golden morning mist. In the huge clouds above it, very faint, only as a shadow, the shoulders and faceless helmet of a gigantic steel demon god with one thin slit of golden light.

LIGHT: sunrise from the centre horizon, gold and rose sky at the right, cold blue shadow at the left, warm rim light on everyone.""",
"""4-second shot. The camera pushes in slowly and smoothly toward the hero with the blue half cape, one single move, ending on his back with the hawk banner above him.
Wind blows from the right to the left: the hawk banner, the blue half cape, the maroon coat, the long silver hair and the blonde ponytail stream to the left. The hawk emblem keeps exactly the same shape. Morning mist drifts through the valley, clouds move slowly.
All six people stand still with their backs to the camera; nobody turns around, nobody walks, no face is shown.
Sound: wind, flapping banner."""),
]
LOOP = f"""8-second seamless loop for a game title menu. The camera is COMPLETELY FIXED: no zoom, no pan, no shake, no cuts. The last frame is identical to the first frame.
Only these things move, gently and evenly: the hawk banner, the blue half cape, the maroon coat, the long silver hair and the blonde ponytail wave in a soft wind toward the left; morning mist drifts slowly through the valley; a few small light motes float in the air; the thin golden slit in the clouds glows a little brighter and fades again once.
All six people stand still with their backs to the camera; nobody turns around, no face is shown. The left 45% of the picture stays calm and dark. The hawk emblem keeps exactly the same shape.
{VID}
Sound: none."""

def fit(p, w, h):
    im = Image.open(A + p).convert("RGBA"); im = im.crop(im.getbbox()); k = min(w / im.width, h / im.height)
    return im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
def sheet(name, cols):
    W = 1920 // len(cols); o = Image.new("RGB", (1920, 1080), (128, 128, 128))
    for i, c in enumerate(cols):
        n = len(c); H = [1040] if n == 1 else [430, 590]; y = 20
        for q, h in zip(c, H):
            im = fit(q, W - 30, h); o.paste(im, (i * W + (W - im.width) // 2, y + h - im.height), im); y += h + 20
    o.save(O + name, optimize=True)
B, F = "busts/%s.webp", "battle/%s/0.webp"
two = lambda *n: [[B % x, F % x] for x in n]
sheet("ref_heroes_a.png", two("neo", "lorn", "gray")); sheet("ref_heroes_b.png", two("nicole", "serene", "chip"))
sheet("ref_villains.png", [[B % "lucian", F % "lucian"], [B % "duke", F % "duke"], [B % "masked"]])
bk = [Image.open(A + F % x).convert("RGBA") for x in ("chip", "lorn", "serene", "gray", "neo", "nicole")]  # 六個人用同一個比例，才看得出高矮
bk = [im.crop(im.getbbox()) for im in bk]; k = min(1880 / sum(im.width + 20 for im in bk), 1000 / max(im.height for im in bk))
o = Image.new("RGB", (1920, 1080), (128, 128, 128)); x = 20
for im in bk:
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS); o.paste(im, (x, 860 - im.height), im); x += im.width + round(20 * k)
o.save(O + "ref_backs.png", optimize=True)
sheet("ref_style.png", [[B % "lorn"], [B % "duke"], [B % "gray"]])

md = ["# 開場動畫（20 秒、6 鏡）與選單畫面提示詞（由 tools/intro_prompts.py 產生，請改腳本不要改這份）\n"]
cards = []
def box(t, x): return f"<div class=p><div class=h><b>{t}</b><button>複製</button></div><textarea readonly rows=6>{html.escape(x)}</textarea></div>"
def b64(n):
    im = Image.open(O + n); im.thumbnail((1280, 720)); b = io.BytesIO(); im.save(b, "JPEG", quality=88); return base64.b64encode(b.getvalue()).decode()
for n, t, sec, ref, st, vd in S:
    st += "\n\n" + (STYLE0 if ref == "ref_style.png" else STYLE); vd += "\n" + VID
    use = {"ref_style.png": "只當畫風參考"}.get(ref, "角色長相與服裝參考")
    save = f"存檔名：intro_{n}.png、intro_{n}.mp4" + ("、menu_loop.mp4" if n == "6" else "")
    md += [f"\n## 第 {n} 鏡｜{t}｜{sec}\n", f"參考圖：`{ref}`（{use}）　{save}\n", "### 圖片（16:9）\n```\n" + st + "\n```\n", "### 影片（4 秒，第一格放上面那張圖）\n```\n" + vd + "\n```\n"]
    extra = ""
    if n == "6":
        md += ["### 選單循環影片（8 秒，第一格和最後一格都放同一張圖）\n```\n" + LOOP + "\n```\n"]
        extra = box("選單循環影片（8 秒，首格與尾格都放這張圖）", LOOP)
    cards.append(f"<section><h2>第 {n} 鏡　{t}</h2><p class=s>{sec}　{save}</p><figure><img alt='第 {n} 鏡參考圖' src='data:image/jpeg;base64,{b64(ref)}'><figcaption>{ref}，{use}。長按或按右鍵存圖。</figcaption></figure>{box('圖片（16:9，附上參考圖）', st)}{box('影片（4 秒，第一格放剛做好的圖）', vd)}{extra}</section>")
open(O + "PROMPTS.md", "w").write("\n".join(md))
open(O + "prompts.html", "w").write("""<!doctype html><html lang=zh-Hant><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>灰鷹傭兵團 開場動畫提示詞</title><meta name="claude:search" content="Copy-ready image and video prompts for a 20-second game opening animation in six shots plus a title menu picture. Each shot has a reference picture and copy buttons. Written in Chinese with English prompts.">
<style>:root{--bg:#f4f1ea;--fg:#26221c;--mut:#6d6456;--card:#fffdf8;--line:#d9d0bf;--ac:#7a4a1c;color-scheme:light}@media(prefers-color-scheme:dark){:root{--bg:#17151a;--fg:#ece6d8;--mut:#a79e8c;--card:#211e25;--line:#3a3540;--ac:#e0a857;color-scheme:dark}}:root[data-theme=light]{--bg:#f4f1ea;--fg:#26221c;--mut:#6d6456;--card:#fffdf8;--line:#d9d0bf;--ac:#7a4a1c;color-scheme:light}:root[data-theme=dark]{--bg:#17151a;--fg:#ece6d8;--mut:#a79e8c;--card:#211e25;--line:#3a3540;--ac:#e0a857;color-scheme:dark}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.65 system-ui,"Noto Sans TC","PingFang TC",sans-serif}main{max-width:860px;margin:auto;padding:28px 16px 60px}h1{font-size:1.6rem;margin:0 0 8px;text-wrap:balance}h2{font-size:1.2rem;margin:0}ol{padding-left:1.3em}.s,figcaption{color:var(--mut);font-size:.88rem;margin:4px 0 12px}section{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:18px;margin:20px 0}figure{margin:0}img{width:100%;display:block;border-radius:4px}.p{margin-top:14px}.h{display:flex;justify-content:space-between;align-items:center;gap:12px;margin-bottom:6px}button{font:inherit;font-size:.9rem;min-height:40px;padding:4px 16px;border-radius:6px;border:1px solid var(--ac);background:transparent;color:var(--ac);cursor:pointer;flex:none}button:focus-visible{outline:3px solid var(--ac);outline-offset:2px}textarea{width:100%;font:13px/1.5 ui-monospace,Menlo,monospace;background:var(--bg);color:var(--fg);border:1px solid var(--line);border-radius:6px;padding:10px;resize:vertical}</style>
<main><h1>開場動畫 20 秒，共 6 鏡</h1><ol><li>先做 6 張圖：每張附上該鏡的參考圖，比例 16:9。</li><li>圖滿意後再做影片：把圖放在第一格，長度選 4 秒。</li><li>第 6 鏡的圖同時是選單畫面，左邊要留空放標題和按鈕。</li></ol>""" + "".join(cards) + """</main>
<script>document.querySelectorAll('button').forEach(b=>b.onclick=async()=>{const t=b.closest('.p').querySelector('textarea');t.focus();t.select();t.setSelectionRange(0,t.value.length);let ok=false;try{ok=document.execCommand('copy')}catch(e){}if(!ok){try{await navigator.clipboard.writeText(t.value);ok=true}catch(e){}}b.textContent=ok?'已複製':'已選取，請手動複製';setTimeout(()=>b.textContent='複製',1800)})</script></html>""")
