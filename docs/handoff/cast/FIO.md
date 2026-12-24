# 菲歐：素材提示詞

順序：① 大頭照 → ② 三視圖（只附大頭照）→ ③ Q 版小人物（附 `lorn_stand_ref.png`＋三視圖）→ ④ 戰鬥站姿與影片（`battle_art/PROMPTS.md` 的「第 5 章｜菲歐」）。

地圖上的守風人是白兜帽加青綠滾邊，所以菲歐也用白斗篷、青綠滾邊與單線漩渦；她的兜帽放下來，和族人區別。

放進遊戲：`game/assets/{busts,portraits}/fio.webp`、`units/fio/`、`battle/fio/`＋`battle.json`，再把 `db.gd` 裡 `fio` 的 `"art": "monk"` 拿掉。戰鬥法術已經接好（`SPELL` 的 `wind`）。

## ① 大頭照（FLOW 圖片模式，1:1；附妮可大頭照當畫風參考）
```
FIRST IMAGE = art style reference only. Copy ONLY its drawing style: line weight, hatching, cel shading, skin rendering, paper grain. Do NOT copy the person, hair, clothes or pose.

Close-up portrait for a 1990s Japanese/Taiwanese fantasy strategy RPG, square 1:1 image.
Framing (strict): the head is large and fills about 60% of the image height. The top of the hair sits just below the top edge with a small gap of background. The chin is at about 70% of the image height. The face is slightly left of centre. Below the chin only the neck, the collar and the very top of the shoulders and chest are visible, cut off by the bottom edge. Three-quarter view, the character's head and body turned toward the LEFT side of the image, eyes looking at the viewer.

Art style: hand-painted 1990s Japanese fantasy game illustration, like a printed game manual or artbook from 1995. Bold dark ink outlines of varying weight, fine ink hatching lines in the shadows (under the cheekbones, on the neck, in the hair), cel shading in 2-3 tones with warm soft gradients on the skin, visible painted paper grain over the whole image. Realistic semi-mature proportions. NOT modern anime, NOT flat digital cel shading, NOT thin uniform lines. Solid flat deep-blue background. No text, no frame, no border. No weapons, no staff.

Character: Fio, a young adult elf wind mage, last of the family that guards an ancient stone gate on a windy highland. Quiet, honest and a little puzzled by outsiders; she listens before she speaks.
Face:
- a slender oval face with clear cheekbones and a fine chin
- long, narrow, pointed elf ears, clearly visible on both sides of the hair, pointing back
- clear pale grey-green eyes, wide awake, a direct and curious look
- thin straight eyebrows, one very slightly raised
- closed mouth, almost no smile, calm
- light, wind-tanned skin, a few faint freckles across the nose
Hair: chin-length jade-green hair with ragged, wind-blown ends, all swept slightly to one side; one long thin lock on her LEFT side, wrapped in white cord, with a tiny bronze bell at the end.
Outfit: a white hooded cloak with the hood DOWN around her neck, a teal border along the edge, closed with a small bronze clasp engraved with one single-line spiral. A grey-green high collar underneath. Simple and practical: no jewels, no crown, no flowers, no leaves.
```

## ② 三視圖（圖片模式，16:9；只附菲歐大頭照）
```
Character design sheet of the same young woman as the reference portrait, in the same art style (mid-1990s anime game illustration, bold outlines, hard cel shading).

STRICT LAYOUT — exactly THREE full-body views side by side, left to right, evenly spaced, all the same size and height, feet on the same ground line, plain white background:
1. FRONT view: facing the viewer directly, perfectly symmetrical, both eyes visible.
2. SIDE view: exact 90-degree profile, facing RIGHT — only one eye visible, nose pointing right.
3. BACK view: seen directly from behind — no face visible, only the back of the head.
Not three-quarter views. Each view must be clearly one of these three angles.

Pose: standing straight and calm in a relaxed neutral pose, left arm slightly away from the body so the silhouette is clear, right hand holding a staff upright beside her, the butt resting on the ground next to her right foot.

Keep her face, hair and age exactly as in the reference: a young adult elf, chin-length jade-green hair with ragged wind-blown ends, one long thin lock on her LEFT side wrapped in white cord with a tiny bronze bell, long pointed ears, pale grey-green eyes, a calm, curious look. Slender, average height for a young woman.
Outfit: a white hooded cloak with the hood DOWN, reaching mid-thigh, split in the middle of the back, teal border along every edge, one single-line teal spiral embroidered in the centre of the back, closed at the neck with a small bronze clasp engraved with the same spiral. Under it a grey-green sleeveless tunic with a high collar and a short skirt, a plain leather belt with one small pouch, long white undersleeves tied at the wrists with cord, dark-brown leggings, soft tan leather boots up to the knee. Neat, simple travelling clothes.
Weapon: a pale ash-wood staff slightly taller than she is, its top bent into an open crook, with three small bronze chimes hanging inside the crook.

Consistency between views: the staff is in her RIGHT hand in every view — in the front view it appears on the viewer's LEFT, in the back view on the viewer's RIGHT, in the side view (facing right) the staff is on the near side, standing upright in front of her body. The long corded lock is on her LEFT side — visible on the viewer's RIGHT in the front view, hidden in the side view facing right, on the viewer's LEFT in the back view.

No text, no labels, no arrows.
```

## ③ Q 版小人物（圖片模式，16:9；① lorn_stand_ref.png ② 菲歐三視圖）
```
Pixel art of a tiny chibi map unit for a 1990s tactical RPG. Draw THREE views of the SAME character in one row, evenly spaced, same size, standing on the same ground line: FRONT view, SIDE view facing LEFT, BACK view.

STRICT PROPORTION LOCK — copy the body proportions of the FIRST image exactly, do NOT make the figure taller or more adult:
- Each figure is about 30 pixels wide and 38 pixels tall (in big pixel blocks), not counting the staff.
- The HEAD (from the top of the hair to the chin) is 22 pixels tall — more than half of the whole figure — and about as wide as the whole body.
- The body (shoulders to the soles) is only 16 pixels tall.
- Super-deformed chibi, about 1.7 heads tall. The head must be BIGGER than the body. NOT 2.5 heads, NOT 3 heads, NOT a normal anime proportion.
Copy also the rendering of the FIRST image: thick black 1-pixel outlines, eyes with a thick black upper lid line and white eyes, no nose, no mouth, small fists. Same pixel block size. Do NOT copy that character's hair, cape or clothes.

The character is the one in the SECOND image: an elf girl with chin-length wind-blown jade-green hair, pointed ears clearly sticking out on both sides, pale green eyes, one thin white-corded lock on her LEFT side. A white hooded cloak with the hood DOWN and a teal border, a grey-green tunic, dark leggings, tan boots. A slim pale-wood staff with a bent crook held upright in her RIGHT hand, the crook slightly above her head, in front of her body in the side view.
In the back view: the jade-green hair above, the white cloak with one small teal spiral below it.

Every pixel block the same size, clean flat colours, limited palette. Plain pure white background. No ground, no shadow, no text.
```
