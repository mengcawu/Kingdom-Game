"""產生開場動畫（21 秒、11 鏡，編號跳過 08，賽璐璐動畫片頭）與選單畫面的提示詞、參考圖、複製用網頁。用法：python3 tools/intro_prompts.py"""
import base64, html, io, os
from PIL import Image
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
O = os.path.join(R, "docs/handoff/intro/")
A = os.path.join(R, "game/assets/")
os.makedirs(O, exist_ok=True)

STYLE = """DRAWING STYLE: one still FRAME from the opening of an early-2000s Japanese TV fantasy anime, digital cel animation.
- Thin, clean, even dark-brown outlines.
- FLAT colours in only TWO tones: one base colour and one hard-edged shadow shape. One small hard highlight in the hair and in the eyes.
- Smooth, simple skin and cloth. No texture, no brush strokes, no grain, no hatching, no scratches.
- Slim, natural adult anime proportions and elegant faces.
- Behind the character a soft, simple, painted anime background, a little out of focus.
- One strong light source with a soft glow that bleeds over the edges. Clear, fresh colours.
It must look like a paused TV anime, NOT like an illustration: not a poster, not key art, not a trading card, not a western comic, no thick black inking, no painterly rendering, no 3D, no photo, no chibi, no pixel art.
FRAME: 16:9, one full-bleed film frame with the subject cropped close, like a camera shot. No panels, no border, no black bars, no text, no letters, no logo, no watermark."""
ORD = ["FIRST", "SECOND", "THIRD"]
WHO = {"lorn": ("洛恩", "LORN"), "neo": ("尼奧", "NEO"), "nicole": ("妮可", "NICOLE"), "chip": ("奇普", "CHIP"), "serene": ("瑟琳", "SERENE"), "gray": ("葛雷", "GRAY"), "duke": ("公爵", "THE DUKE"), "masked": ("黑衣人", "THE MASKED MAN"), "lucian": ("盧西安", "LUCIAN")}
RULE = "Take ONLY the face, hair, clothes, weapon and colours from the design sheet and copy them exactly. Draw the person ONCE, in the pose and camera angle of the SHOT below. Do not copy the sheet's layout, its straight standing pose, its plain background or its drawing style: redraw in the flat cel style described below, with simpler shading and fewer lines."
MATCH = "{n} IMAGE = a finished frame of this same anime. Match its lines, its flat two-tone shading and its colours exactly. Do not copy its person, pose or place."
DISC = """4-second shot. The camera is COMPLETELY FIXED: no zoom, no pan, no shake. The first frame is the given picture.
ONLY FIRE AND LIGHT MOVE:
0-1s: the torch flame in the lower right flickers and leans a little to the left; a few small sparks rise from it.
1-3s: the warm torch light on the stone gently grows brighter and darker with the flame; the shadows inside the carved grooves shift very slightly; thin dust drifts through the light.
3-4s: the flame calms down and burns steadily.
The hand holds the torch still; only a tiny natural movement of the wrist.
The stone disc and all five carved signs are SOLID STONE and stay exactly as in the first frame: same shapes, same lines, same places. The signs do NOT glow, do NOT light up, do NOT get any colour, do NOT move, do NOT turn or change into other signs. The disc does not turn, does not open, does not break; no new cracks.
Sound: soft crackling of the torch, a deep quiet cave echo.
Hand-drawn 2D cel anime, limited animation: crisp drawings, flat colours, exactly the same lines and colours as the first frame. No people, no creatures, no cuts, no text, no 3D look, no realistic video, no morphing, no music."""
MUS_STYLE = "Instrumental, no vocals, early-2000s Japanese fantasy RPG anime opening theme, heroic and adventurous, bright and hopeful with a touch of sadness, 160 BPM, steady tempo, 4/4, D minor rising to D major, lead violin and French horn carry one short memorable melody, driving live drums, melodic electric bass, clean electric rhythm guitar, sweeping string section, bold brass hits, piano arpeggios, tubular bells, clear hard section changes on the bar line, tight arrangement, live orchestra with rock band, warm polished studio mix"
MUS_EX = "vocals, choir, singing, rap, spoken word, EDM, dubstep, trap, synthwave, chiptune, lo-fi, ambient, long intro, fade out, tempo change"
MUS_LY = """[Instrumental]

[Intro: 4 bars, very quiet, dark low string drone, five slow single tubular bell notes, then a rising cymbal swell]

[Theme A: 8 bars, sudden open sky, solo violin plays the main melody, soft piano arpeggios, light strings, drums build in the last 2 bars]

[Main Theme: 16 bars, full band and orchestra, driving drums, French horns and violin play the main melody together, energetic, one strong accent on the first beat of every bar]

[Dark Break: 8 bars, drums stop, menacing low brass and low strings, ticking pizzicato, one deep drum hit every bar]

[Clash: 4 bars, everything explodes back, fast snare, staccato strings, brass hits]

[Finale: 8 bars, main melody in D major, grand and hopeful, full orchestra]

[Ending: one big final chord, long natural ring, solo French horn echoes the melody once]

[End]"""
MUS_STYLE_B = "Instrumental, no vocals, epic symphonic overture for a classic 1990s fantasy strategy RPG, noble knightly march, 160 BPM, steady tempo, 4/4, D minor ending in D major, solo trumpet and French horns carry one proud memorable melody, galloping string ostinato, marching snare drum, big timpani and taiko, wooden flute and harp in the quiet parts, crash cymbals on section changes, full live orchestra only, dramatic contrast between quiet and loud, wide concert hall sound"
MUS_EX_B = "vocals, choir, singing, spoken word, electric guitar, drum kit, synth, EDM, trap, chiptune, lo-fi, ambient, long intro, fade out, tempo change"
MUS_LY_B = """[Instrumental]

[Intro: 4 bars, near silence, low cello drone, five slow deep bell strokes, timpani roll growing at the end]

[Theme A: 4 bars, solo wooden flute plays the main melody over harp, calm wind-swept morning]

[March: 12 bars, full orchestra enters at once, solo trumpet and French horns play the main melody, galloping strings, marching snare, one crash cymbal at the start of every 4 bars]

[Dark Break: 4 bars, march stops, low trombones and tuba, trembling strings, one heavy taiko hit every bar]

[Battle: 4 bars, very fast strings, sharp brass stabs, rolling timpani]

[Triumph: 8 bars, main melody in D major, all brass, soaring strings, noble and hopeful]

[Ending: one huge final chord, long ring in the hall, solo flute repeats the first notes of the melody]

[End]"""
LOGO = """Create ONE finished, WIDE HORIZONTAL GAME TITLE LOGO, letters and emblem together in one picture.

FIRST IMAGE = the layout sketch of this logo. Keep its composition, the size and place of every part and, above all, the exact shape of the Chinese letters. Redraw everything in finished, professional quality; the sketch itself is only rough.
SECOND IMAGE = LORN, the hero of the game. Copy from it only the look of his sword (round steel pommel, brown leather grip, steel blade) and the spread-wing hawk emblem on his shoulder plate.

THE TITLE: five Chinese characters in ONE single horizontal line, from left to right, all the same height: 灰 鷹 騎 士 團
Never break the title into two lines. Every character must be correct and easy to read, with exactly the strokes of the first image: no missing, extra, joined or invented strokes. No other text anywhere.

THE LETTERS: thick, heavy, carved-looking letters in warm ivory white, flat colour with a very light worn stone texture. The outer edges have small chips and sharp sword cuts, some stroke ends are cut to a point like a blade. One thin dark outline and a narrow dark shadow behind the letters, so they stand out from the emblem.

THE SWORD: one long straight sword lies perfectly HORIZONTAL below the line of letters, like an underline for the whole title: pommel and grip at the left end, the point at the right end. There is a clear empty gap between the sword and the letters. The sword does not touch, cross, cover or pierce any letter, and no letter is made out of a sword. It passes in front of the lower point of the shield.

THE EMBLEM BEHIND THE LETTERS, darker and simpler than the letters, painted in clean anime cel style with smooth colours, no hatching, no engraving lines, no grain:
- a proud ash-grey HAWK, seen from the front, its head and breast above the middle of the title, turned to the left, sharp hooked beak, one amber eye, both wings stretched far out to the left and right above the letters, as wide as the whole title; long blade-like feathers few, large and clearly separated
- behind it one midnight-blue KITE SHIELD with a worn dark-iron rim, centred behind the third character, only its pointed bottom showing below the letters
- small touches of old gold on the beak, the rim and a few feather edges

STYLE: high-end logo of a big fantasy adventure game: bold, clean shapes, strong silhouette, strong contrast between ivory letters and dark emblem, readable even when small. Painted like a Japanese fantasy anime film from the early 2000s, not a print, not a 3D render, not a photo, not a cartoon mascot, no plastic shine, no glow, no lens flare.
ORIGINAL design: no ring or circle around the title, no dragon, no triangles, no winged sword hilt, no copy of any existing game logo, no trademark sign, no English letters.
BACKGROUND: one completely flat, even, pure green colour (#00FF00) everywhere around the logo and in the gaps between the feathers. No gradient, no shadow, no scenery, no green on the logo itself.
FRAME: 16:9, the whole logo visible, nothing cut off, a little free space on all sides."""
LOGO_FIX = """FIRST IMAGE = the finished game logo. Its design is approved: keep the composition, the five Chinese characters 灰鷹騎士團 with every stroke, the hawk, the shield, the horizontal sword, and the size and position of every part exactly as they are.
SECOND IMAGE = the title screen of the game, a frame from its anime opening. The logo will be placed in the sky at the upper left of this picture.
THIRD IMAGE = LORN, the hero, from the same anime opening.

TASK: REPAINT the logo from the first image so that it looks as if the SAME ARTIST who painted the second and third image had painted it, with the same lines, the same way of shading and the same light. Change only the drawing style, never the design.

REMOVE from the first image:
- all hatching, engraving lines and scratch lines on the feathers, the shield and the sword
- all grain, speckles, grit and rough print texture
- the thick black double outline around the letters and the emblem
- the many tiny details in the feathers

PAINT IT LIKE THE SECOND AND THIRD IMAGE:
- LINES: thin, clean, smooth, dark blue-brown ink lines, the same thickness as the lines on Lorn's armour. Not pure black.
- HAWK: painted like an animal in an anime film: large, simple, clearly separated feathers, each with one flat base colour, one soft-edged shadow colour and here and there one light edge. Ash grey with a little blue.
- METAL: the shield and the sword are painted like Lorn's shoulder plate and sword in the third image: smooth steel, soft gradients, a few clear highlights. The shield has the deep blue of Lorn's cape.
- LETTERS: smooth ivory, a clean narrow bevel, one light side and one soft shadow side, only a few small chips. Only one thin dark blue-brown line around them.
- LIGHT: the sunrise of the second image. Warm peach-gold light comes from BELOW RIGHT and touches the lower edges of the wings, the sword and the letters. The shadow sides are cool blue-violet, like the sky and the mountains in the second image. No neutral grey, no black areas.
- CONTRAST: a little softer than now, the same contrast as the figures in the second image. The letters stay the brightest and clearest part.

Do not paint the landscape, the sky or the people of the second image. No new objects, no other text.
BACKGROUND: one completely flat, even, pure green colour (#00FF00) around the logo and in all gaps. No glow, no shadow on it, no green on the logo.
FRAME: 16:9, the same layout as the first image."""
VID = "Hand-drawn 2D cel anime, limited animation: the pose is held, only the named parts move, crisp drawings, flat colours. Exactly the same face, clothes, colours and lines as the first frame. No new people, no cuts, no text, no 3D look, no realistic video, no morphing. Mouth stays closed. No dialogue, no singing."

# 編號, 標題, 秒數, 附哪些人的三視圖, 畫面, 影片（沒有就由我在遊戲裡用運鏡和光影做動）, 給使用者看的說明
S = [
("01", "五符紋石盤", "0–3", None,
"""（已完成，不用再產圖。成品 art/intro_01.webp：使用者的 FLOW 石盤圖，五個圓盤由 tools/intro_runes.py 改成無填色的古老刻紋，順時針為空、火、水、地、風。）""", None, "已完成"),
("02", "洛恩", "3–6", ["lorn"],
"""SHOT: early morning on the roof edge of an old stone watchtower. LORN sits on the edge, seen from the side and slightly from below, cropped from the waist up, placed in the RIGHT half of the frame. One knee is pulled up, his arm rests on it; his father's long steel sword in its brown scabbard leans against his shoulder. His head is lifted, he looks up into the sky toward the LEFT, calm and thoughtful, lips closed. Wind blows his short messy dark-brown hair and his bright-blue half cape toward the right.
The LEFT half of the frame is open sky: pale gold near the horizon, light blue above, a few long clouds, one small hawk gliding far away.
LIGHT: low morning sun from the left; a bright edge of light on his nose, cheek, hair and arm, the rest in soft cool shadow.""",
"""4-second shot. The camera drifts very slowly to the left toward the sky.
0-2s: his hair and the blue half cape flutter in the wind to the right; the clouds glide slowly; the hawk glides from the left toward him.
2-3s: the soft shadow of the hawk passes once over his face; he blinks once.
3-4s: his eyes follow the bird; a very small smile.
Sound: wind, one distant hawk cry.""", "已通過（2026-12-24），原圖在 art/intro_02.webp，後面每一張都附上它當畫風標準"),
("03", "尼奧", "6–7.5", ["neo"],
"""SHOT: inside a small wooden inn in the late afternoon. NEO sits sideways on a wooden bench beside a window, cropped from the chest up, large in the LEFT half of the frame, the camera slightly tilted. He holds the steel tip of his lance up close to his face and checks its edge with one eye half closed, with a confident half smile. His very short wine-red hair, the small silver earring, the tall stand-up collar of the deep-maroon coat.
The bright steel tip in the foreground reflects the window light. Behind him, out of focus: wooden beams, a table with two cups.
LIGHT: strong orange light from the window on the right, dust shining in the beam, deep brown shadow behind him.""",
"""4-second shot. The camera is almost still, only a very slow drift closer to his face.
0-1s: he holds the steel lance tip still in front of his face, one eye half closed; dust drifts through the orange window light.
1-2s: his wrist turns the lance only a few degrees; ONE bright glint of light runs once along the edge of the steel tip, from the bottom to the point, and shines for a moment on his cheek.
2-3s: the half-closed eye opens; he looks past the steel tip straight at the camera, one eyebrow goes up a little.
3-4s: his half smile grows slightly wider, lips closed; he holds the pose.
The lance stays in the same hand, keeps the same shape and length and does not touch his face. He stays seated; no standing up, no swinging, no thrust.
Sound: a quiet wooden inn, one soft ring of steel.""", ""),
("04", "妮可", "7.5–9", ["nicole"],
"""SHOT: a sunny flat roof above a medieval town. NICOLE ties up her hair, seen from the front and slightly from the side, cropped from the waist up, in the RIGHT half of the frame. Both arms are raised behind her head, gathering her honey-blonde hair into a high ponytail; she holds the end of the mustard-yellow ribbon lightly between her lips. Her bright eyes look past the camera to the left. Cream shirt with rolled-up sleeves, brown leather vest, mustard neck scarf, long leather guard on her left forearm. Her bow leans on the wall beside her.
LEFT half, out of focus: red tiled roofs, white laundry on a line, a very bright blue summer sky with one big white cloud.
LIGHT: strong noon sun from above left, a bright edge on her hair, soft blue shadow on her face.""",
"""4-second shot. Fixed camera.
0-2s: loose strands of blonde hair, the ribbon and the laundry behind her move in the wind.
2-3s: she pulls the ribbon tight with one quick movement, the ponytail springs up once.
3-4s: she lowers her arms a little and looks straight at the camera with a bright, confident look.
Sound: wind, distant town bells.""", ""),
("05", "奇普", "9–10.5", ["chip"],
"""SHOT: festival night in the capital. CHIP crouches on a roof ridge, seen from below at a tilted angle, cropped from the knees up, in the LEFT half of the frame. His olive-green hood is UP, messy black hair falls over his forehead, green eyes sparkle, a cheeky grin with closed teeth. He has just flicked a gold coin into the air with his thumb: the coin spins in front of his face, large and shining.
RIGHT half, below him and out of focus: rows of warm orange paper lanterns over a crowded street, far away the dark castle towers, a deep-blue night sky.
LIGHT: warm orange light from the lanterns below, cool blue moonlight on the edge of his hood.""",
"""4-second shot. Fixed camera.
0-2s: the gold coin spins in the air in front of his face, rises a little, stops at the top and falls; its light flashes over his cheek; his green eyes follow it.
2-2.5s: he snatches the coin out of the air with one quick movement of the SAME hand and closes his fist.
2.5-4s: he looks at the camera over his fist and winks once with his cheeky closed-teeth grin.
Behind him the lanterns sway gently, the crowd is only a soft moving blur. He stays crouched; the hood stays up. One coin only.
Sound: distant festival drums and voices, one ring of the coin.""", ""),
("06", "瑟琳", "10.5–12", ["serene"],
"""SHOT: inside a quiet white stone chapel. SERENE prays, seen in profile facing LEFT, cropped from the chest up, in the RIGHT half of the frame. Her head is slightly bowed, her eyes are closed, her hands are folded around her tall silver staff with a gold ring at the top. Very long straight silver-lavender hair falls over her white capelet, a thin braid with a small white ribbon.
LEFT half, out of focus: a tall window of pale blue and violet stained glass; its coloured light falls through the air in clear diagonal beams. Two or three white petals float in the light.
LIGHT: soft white-violet light from the window on the left, a glowing edge along her face and hair, pale lavender shadows.""",
"""4-second shot. The camera drifts very slowly closer to her face.
0-2s: she prays without moving, eyes closed; the coloured light beams shimmer softly; two or three white petals float down; a few strands of her long hair move in a light draft.
2-3s: the light on her face grows a little brighter; the gold ring of her staff catches one soft gleam.
3-4s: she slowly opens her eyes and lifts her head a little toward the light on the left.
Her hands stay folded around the staff; the staff does not move. No magic effects.
Sound: quiet chapel, one distant bell.""", ""),
("07", "葛雷", "12–13.5", ["gray"],
"""SHOT: heavy rain at dusk in an old hillside graveyard. GRAY kneels on one knee in front of a simple stone with an old sword stuck in the ground beside it, seen from the front and slightly from above, cropped from the waist up, in the CENTRE-LEFT of the frame. His head is bowed; the upper half of his face is hidden in shadow, only the mouth and the short wine-red beard are clear. Grey plate armour, brown padded collar. One steel gauntlet rests on the pommel of the old sword in the right foreground, large and out of focus.
Rain falls in thin straight white lines, drops splash on his shoulder plates.
LIGHT: weak grey-blue light from behind, almost no colour except the dark red of his beard.""",
"""4-second shot. Fixed camera.
0-2s: rain falls in thin straight lines, drops splash on his armour, water runs down the old sword; he kneels without moving, his shoulders rise and sink with one heavy breath.
2-3s: the steel gauntlet on the sword pommel slowly tightens.
3-4s: his head sinks a little lower; the shadow still hides his eyes.
His eyes are never shown. He does not stand up, does not pull out the sword. No lightning.
Sound: heavy rain, one creak of steel.""", "臉藏一半，替後面的劇情埋伏筆"),
("09", "公爵與黑衣人", "13.5–15", ["duke", "masked"],
"""SHOT: a dark study at night. THE DUKE sits in a high-backed black chair beside a small chess table, seen from the front and slightly from below, cropped from the waist up, in the RIGHT half of the frame. Silver-grey hair slicked back into a low ponytail, lean clean-shaven face, cold amber eyes, deep-purple coat with silver embroidery, big black fur collar, silver crescent clasp. His chin rests on one black-gloved hand; with one finger of the other hand he tips over the WHITE KING on the chess board in the left foreground, which is large and just starting to fall. He does not look at the piece, he looks straight at the camera without a smile.
LEFT behind the chair, almost swallowed by the dark: a man in a black hood and black mask; only his pale eyes and a small silver crescent on the mask can be seen.
LIGHT: one flash of cold violet lightning from a window on the left cuts hard across the duke's face, everything else is blue-black.""",
"""4-second shot. The camera moves in very slowly toward the duke's eyes.
0-1s: dark, only outlines; then one flash of violet lightning lights the room hard and fades.
1-2.5s: his finger pushes; the white king falls slowly, hits the board and rolls once.
2.5-4s: a second flash; the masked man behind the chair is gone. The duke only narrows his eyes a little.
Sound: rain, one chess piece on wood, distant thunder.""", ""),
("10", "地底的封印之門", "15–16.5", None,
"""SHOT: deep underground, almost total darkness. A COLOSSAL round stone seal door in a rock wall, so huge that only its middle part fits into the frame. One single ancient SIGN is carved into its centre as a plain groove: exactly the sign at the TOP of the stone disc in the SECOND IMAGE (one small ring between two open arcs, one short line above and one below). A thin crack runs through the middle of the door, and cold white light leaks out of the crack and out of the carved groove, as if something behind it has just woken up. Broken thick chains hang down on both sides.
At the bottom edge, tiny like an ant, stands the black silhouette of ONE man in a long coat, holding up a small lantern; this shows the enormous size.
Very simple shapes, large quiet black areas. No creature, no giant, no face, no eye, no other symbols, no coloured symbols.
LIGHT: only the cold white light from the crack and the groove; dust floats in it.""",
"""4-second shot. The camera drifts back very slowly, so the door looks even bigger.
0-1.5s: almost dark; the thin crack in the door glows weakly; dust floats in the light.
1.5-3s: the cold white light in the crack and in the carved groove grows brighter in one slow pulse, like one breath; small stones and dust fall from the top; the broken chains tremble.
3-4s: the light fades a little; the tiny man lowers his lantern and does not step back.
The door stays CLOSED. The carved sign keeps exactly the same shape and does not turn. Nothing comes out: no creature, no hand, no eye, no face.
Sound: one very deep rumble, falling pebbles.""", "改成封印之門，不出現魔神形象，和第 01 鏡的「空」符紋呼應"),
("11", "洛恩與盧西安交鋒", "16.5–18", ["lorn", "lucian"],
"""SHOT: the instant two swords clash. Extreme close-up in profile, dutch angle, both faces cropped by the frame edges. LEFT: LORN facing right, messy dark-brown hair flying back, teeth clenched, burning determined eyes, blue half cape whipping behind him. RIGHT: LUCIAN facing left, dark-brown slicked-back hair, thin moustache and pointed goatee, high black steel collar with a dark-purple edge, cold narrow eyes. Between them, in the exact centre, their two straight steel blades cross in an X, and a white four-pointed burst of light shines at the crossing point.
BACKGROUND: no scenery, only diagonal anime speed lines, warm orange behind Lorn on the left, dark violet behind Lucian on the right.
LIGHT: the white flash in the centre lights both faces hard from the front.""",
"""4-second shot.
0-0.4s: only speed lines rush past.
0.4-0.6s: both blades slam together in the centre, a white flash fills the frame for a moment.
0.6-3s: the blades press against each other and tremble slightly; hair and cape whip backwards; the speed lines keep rushing; the camera shakes a little and moves in slowly.
3-4s: Lorn pushes forward a hand's width; the flash grows until the frame is almost white.
No blood. Both swords stay straight and whole.
Sound: one hard steel clash, then a metallic ring.""", ""),
("12", "全員背影（同時是選單畫面）", "18–21", "backs",
"""SHOT: the last frame of the opening and the background of the title menu. A wide, quiet shot at sunrise.
- The LEFT half of the frame stays calm and simple: soft morning mist over a dark-blue valley and plain sky. No people and no bright details there, because the title and the menu will be placed on it later.
- In the RIGHT half, on a grassy cliff edge, SIX people stand in a loose, relaxed group, all seen FROM BEHIND, looking at the far horizon. They are not large: their height is about half of the frame. Do not line them up; let them overlap and stand at different heights.
THE SIX: LORN in front on the highest stone, blue half cape blowing, his sword on his shoulder; CHIP crouching at the edge in his olive hood; SERENE with very long silver-lavender hair, white robe and silver staff; GRAY, broad, grey armour, shield on his back; NEO in the long deep-maroon coat with his lance upright; NICOLE with the high blonde ponytail and yellow ribbon, bow in her hand. No face is visible.
- Next to them one leaning wooden pole with a worn slate-grey banner streaming to the left, ONE simple silver-white emblem: exactly the hawk shape from the shoulder plate in the SECOND IMAGE.
- Far away in the centre a small walled city with towers in golden mist.
LIGHT: the rising sun in the centre of the horizon, gold and pink sky fading into cool blue on the left, a bright edge of light around all six people.""",
"""4-second shot. The camera moves in slowly and evenly toward the hero with the blue half cape, one single move.
Wind blows from the right to the left: the banner, the blue half cape, the maroon coat, the long silver hair and the blonde ponytail stream to the left. The mist drifts, the clouds glide.
All six people stand still with their backs to the camera; nobody turns around, nobody walks. The hawk emblem keeps the same shape.
Sound: wind, flapping cloth.""", "影片往前推，我在遊戲裡倒著播，結尾剛好停在選單畫面"),
]
LOOP = """8-second seamless loop for a title menu. The camera is COMPLETELY FIXED. The last frame is identical to the first frame.
Only these parts move, gently: the banner, the blue half cape, the maroon coat, the long silver hair and the blonde ponytail wave in a soft wind to the left; the mist drifts slowly; a few small light motes float up.
All six people stand still with their backs to the camera. The left half of the picture stays calm. The hawk emblem keeps the same shape.
""" + VID + "\nSound: none."

def cut(p):
    im = Image.open(A + p).convert("RGBA"); return im.crop(im.getbbox())
def fit(im, w, h):
    k = min(w / im.width, h / im.height); return im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
body = lambda n: cut(f"battle/{n}/0.webp")
for f in os.listdir(O):
    if f.startswith("ref_"): os.remove(O + f)
bk = [body(x) for x in ("chip", "lorn", "serene", "gray", "neo", "nicole")]  # 六個人用同一個比例，才看得出高矮
k = min(1880 / sum(im.width + 20 for im in bk), 1000 / max(im.height for im in bk))
o = Image.new("RGB", (1920, 1080), (128, 128, 128)); x = 20
for im in bk:
    im = fit(im, im.width * k, im.height * k); o.paste(im, (x, 860 - im.height), im); x += im.width + round(20 * k)
o.save(O + "ref_backs.png", optimize=True)

md = ["# 開場動畫（21 秒、11 鏡，編號跳過 08，賽璐璐動畫片頭）與選單畫面提示詞（由 tools/intro_prompts.py 產生，請改腳本不要改這份）\n"]
cards = []
def box(t, x): return f"<div class=p><div class=h><b>{t}</b><button>複製</button></div><textarea readonly rows=6>{html.escape(x)}</textarea></div>"
def b64(n):
    im = Image.open(O + n); im.thumbnail((960, 540)); b = io.BytesIO(); im.save(b, "JPEG", quality=86); return base64.b64encode(b.getvalue()).decode()
for n, t, sec, ref, st, vd, note in S:
    if ref == "backs":  # 六個人：六張三視圖太多，容易混在一起，用一張背影合圖
        k = 1; head = ["FIRST IMAGE = the six people seen from behind, in the right sizes. Copy their hair, clothes, weapons and colours exactly. Do not copy its layout, its fighting poses, its grey background or its drawing style: redraw in the flat cel style described below."]; att = ["ref_backs.png（六人背影合圖）"]
    else:
        k = len(ref or []); head = [f"{ORD[i]} IMAGE = three-view design sheet (front, side, back) of {WHO[x][1]}." for i, x in enumerate(ref or [])] + ([RULE] if ref else []); att = [f"{WHO[x][0]}的三視圖" for x in ref or []]
    if n == "10": k = 1; head = ["FIRST IMAGE = a finished frame of this same anime. Match its lines, its flat two-tone shading and its colours. Do not copy its person, pose or place.", "SECOND IMAGE = the ancient stone disc from the first shot of this anime. Copy only the shape of the sign at the top."]; att = ["你做好的第 02 鏡", "第 01 鏡（intro_01）"]
    elif n != "02": head.append(MATCH.format(n=ORD[k])); att.append("你做好的第 02 鏡")
    st = "\n".join(head) + "\n\n" + st + "\n\n" + STYLE
    att = "、".join("①②③"[i] + " " + x for i, x in enumerate(att))
    if n == "01":
        md += [f"\n## {n}｜{t}｜{sec} 秒\n", S[0][4] + "\n", "### 影片（4 秒，第一格放石盤圖），存檔名：intro_01.mp4\n```\n" + DISC + "\n```\n"]
        im = Image.open(O + "art/intro_01.webp"); im.thumbnail((960, 540)); bb = io.BytesIO(); im.convert("RGB").save(bb, "JPEG", quality=86)
        cards.append((n, f"<section><h2>{n}　{t}</h2><p class=s>{sec} 秒　圖已完成。存檔名：intro_01.mp4</p><figure><img alt='五符紋石盤' src='data:image/jpeg;base64,{base64.b64encode(bb.getvalue()).decode()}'><figcaption>intro_01，做第 10 鏡時要附上。長按或按右鍵存圖。</figcaption></figure>{box('影片（4 秒，第一格放石盤圖）', DISC)}<p class=s>符紋亮起由遊戲端疊上，影片裡不要發光。</p></section>")); continue
    save = f"intro_{n}.png" + (f"、intro_{n}.mp4" if vd else "")
    md += [f"\n## {n}｜{t}｜{sec} 秒\n", f"附圖：{att}　存檔名：{save}　{note}\n", "### 圖片（16:9）\n```\n" + st + "\n```\n"]
    b = box("圖片（16:9）", st)
    if vd:
        vd += "\n" + VID; md += ["### 影片（4 秒，第一格放上面那張圖）\n```\n" + vd + "\n```\n"]; b += box("影片（4 秒，第一格放這張圖）", vd)
    else: b += "<p class=s>只要圖。運鏡、光影和飄動的粒子由遊戲端做。</p>"
    if n == "12": md += ["### 選單循環影片（8 秒，首格和尾格都放這張圖），存檔名：menu_loop.mp4\n```\n" + LOOP + "\n```\n"]; b += box("選單循環影片（8 秒，首格和尾格都放這張圖）", LOOP)
    fig = f"<figure><img alt='參考圖' src='data:image/jpeg;base64,{b64('ref_backs.png')}'><figcaption>ref_backs.png，長按或按右鍵存圖</figcaption></figure>" if ref == "backs" else ""
    cards.append((n, f"<section{' class=first' if n == '02' else ''}><h2>{n}　{t}</h2><p class=s>{sec} 秒　存檔名：{save}</p>{f'<p>{note}。</p>' if note else ''}<p>附圖：{att}</p>{fig}{b}</section>"))
cards.sort(key=lambda c: (c[0] != "02", c[0]))
md += ["\n## 標題 LOGO：灰鷹騎士團（字和圖一張完成）\n", "附圖：① logo_layout.png（排版底稿）、② 第 02 鏡（洛恩）　存檔名：logo.png\n```\n" + LOGO + "\n```\n", "### 修圖：構圖不動，只換成片頭的畫法\n附圖：① 已出的 logo（art/logo_v1.webp）、② 選單畫面、③ 第 02 鏡（洛恩）\n```\n" + LOGO_FIX + "\n```\n"]
cards.append(("98", f"<section><h2>標題 LOGO：灰鷹騎士團</h2><p>字和圖一張完成，存檔名 logo.png。附圖：① 下面這張排版底稿、② 第 02 鏡（洛恩）。遊戲裡疊在 8 秒選單循環上。</p><figure><img alt='標題排版底稿' src='data:image/png;base64,{base64.b64encode(open(O + 'logo_layout.png', 'rb').read()).decode()}'><figcaption>logo_layout.png，長按或按右鍵存圖。</figcaption></figure>{box('標題 LOGO（16:9）', LOGO)}<p><b>修圖：構圖不動，只換成片頭的畫法。</b>附圖：① 剛出的 logo、② 選單畫面、③ 第 02 鏡（洛恩）。</p>{box('LOGO 換畫法（16:9，存檔名 logo.png）', LOGO_FIX)}</section>"))
md += ["\n## 音樂（SUNO 自訂模式）\n", "160 BPM 時一小節剛好 1.5 秒，每一鏡都切在小節線上。出歌後由遊戲端依小節剪成 21 秒。\n", "### Style\n```\n" + MUS_STYLE + "\n```\n", "### Exclude\n```\n" + MUS_EX + "\n```\n", "### Lyrics（只放段落標記）\n```\n" + MUS_LY + "\n```\n", "## 音樂 B 版：交響進行曲\n", "### Style\n```\n" + MUS_STYLE_B + "\n```\n", "### Exclude\n```\n" + MUS_EX_B + "\n```\n", "### Lyrics\n```\n" + MUS_LY_B + "\n```\n"]
cards.append(("99", f"<section><h2>音樂（SUNO）</h2><p class=s>自訂模式。160 BPM 時一小節 1.5 秒，每一鏡都切在小節線上。</p>{box('Style', MUS_STYLE)}{box('Exclude Styles', MUS_EX)}{box('Lyrics（只放段落標記）', MUS_LY)}</section>")); cards.append(("99b", f"<section><h2>音樂 B 版（SUNO）</h2><p class=s>交響進行曲，不用電吉他和爵士鼓。一樣 160 BPM。</p>{box('Style', MUS_STYLE_B)}{box('Exclude Styles', MUS_EX_B)}{box('Lyrics（只放段落標記）', MUS_LY_B)}</section>"))
open(O + "PROMPTS.md", "w").write("\n".join(md))
open(O + "prompts.html", "w").write("""<!doctype html><html lang=zh-Hant><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>灰鷹傭兵團 開場動畫提示詞</title><meta name="claude:search" content="Copy-ready image and video prompts for a 21-second game opening animation in eleven anime-style shots plus a title menu picture. Each shot has a reference picture and copy buttons. Written in Chinese with English prompts.">
<style>:root{--bg:#f4f1ea;--fg:#26221c;--mut:#6d6456;--card:#fffdf8;--line:#d9d0bf;--ac:#7a4a1c;color-scheme:light}@media(prefers-color-scheme:dark){:root{--bg:#17151a;--fg:#ece6d8;--mut:#a79e8c;--card:#211e25;--line:#3a3540;--ac:#e0a857;color-scheme:dark}}:root[data-theme=light]{--bg:#f4f1ea;--fg:#26221c;--mut:#6d6456;--card:#fffdf8;--line:#d9d0bf;--ac:#7a4a1c;color-scheme:light}:root[data-theme=dark]{--bg:#17151a;--fg:#ece6d8;--mut:#a79e8c;--card:#211e25;--line:#3a3540;--ac:#e0a857;color-scheme:dark}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.65 system-ui,"Noto Sans TC","PingFang TC",sans-serif}main{max-width:860px;margin:auto;padding:28px 16px 60px}h1{font-size:1.6rem;margin:0 0 8px;text-wrap:balance}h2{font-size:1.2rem;margin:0}ol{padding-left:1.3em}.s,figcaption{color:var(--mut);font-size:.88rem;margin:4px 0 12px}section.first{border:2px solid var(--ac)}section{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:18px;margin:20px 0}figure{margin:0}img{width:100%;display:block;border-radius:4px}.p{margin-top:14px}.h{display:flex;justify-content:space-between;align-items:center;gap:12px;margin-bottom:6px}button{font:inherit;font-size:.9rem;min-height:40px;padding:4px 16px;border-radius:6px;border:1px solid var(--ac);background:transparent;color:var(--ac);cursor:pointer;flex:none}button:focus-visible{outline:3px solid var(--ac);outline-offset:2px}textarea{width:100%;font:13px/1.5 ui-monospace,Menlo,monospace;background:var(--bg);color:var(--fg);border:1px solid var(--line);border-radius:6px;padding:10px;resize:vertical}</style>
<main><h1>開場動畫 21 秒，賽璐璐片頭</h1><ol><li>第 02 鏡的圖已通過，其他每一鏡都把它一起附上，當作畫風標準。</li><li>建議順序：03 到 07 五個人物，再做 09、11，最後 10、12。</li><li>三視圖請用一般頭身比例的那張，不要用 Q 版。附圖順序照編號放。</li><li>每一鏡都有 4 秒影片提示詞，做完圖再做影片；符紋發光、運鏡和剪接由遊戲端做。</li></ol>""" + "".join(c[1] for c in cards) + """</main>
<script>document.querySelectorAll('button').forEach(b=>b.onclick=async()=>{const t=b.closest('.p').querySelector('textarea');t.focus();t.select();t.setSelectionRange(0,t.value.length);let ok=false;try{ok=document.execCommand('copy')}catch(e){}if(!ok){try{await navigator.clipboard.writeText(t.value);ok=true}catch(e){}}b.textContent=ok?'已複製':'已選取，請手動複製';setTimeout(()=>b.textContent='複製',1800)})</script></html>""")
