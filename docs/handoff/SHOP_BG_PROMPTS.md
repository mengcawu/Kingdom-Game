# 四間店的室內背景提示詞（由 tools/shop_prompts.py 產生，請改腳本不要改這份）

FLOW 圖片模式、16:9、最高解析度。先做武器店，通過後當其他三間的第二張附圖，畫風才會一致。中間三分之一留給店主立繪，上 15%、下 25% 會裁掉（遊戲只用 512×176 的橫條）。放雲端「店主NPC」。朵拉的旅店窗外是白天（使用者指定）。

## 武器店｜存檔名 bg_weapon.png

附圖：① 武器店老闆的半身照

```
REFERENCE IMAGE = drawing style only. Copy ONLY its ink lines, hatching, cel shading and paper grain. Do NOT draw this person. Draw an EMPTY ROOM with nobody in it.

SCENE: inside an old blacksmith's weapon shop in a medieval mountain town, daytime.
BACK WALL: large dark blue-grey stone blocks, a heavy dark oak beam along the ceiling.
LEFT THIRD: a wooden wall rack with three plain steel longswords hanging point down and two battle axes; below it a round steel shield with a plain surface and a steel breastplate on a wooden stand. A bundle of spears leans against the wall at the far left.
RIGHT THIRD: a big stone forge built into the wall, its centre at about 85% of the picture width, with glowing orange coals and a low fire under a soot-black stone hood; next to it an iron anvil on a tree stump, a hammer resting on it, tongs hanging on the wall.
LIGHT: the forge is the main light, warm orange, coming from the RIGHT and fading quickly toward the middle; a faint cool daylight from the upper left puts thin highlights on the steel. Deep shadow in between.

COMPOSITION (strict): 16:9, camera at a standing person's eye level, looking straight at ONE flat back wall that runs parallel to the picture. No corner view, no wide-angle distortion, no tilt.
- A shopkeeper portrait will be pasted over the middle later. Keep the MIDDLE THIRD of the picture calm and plain: bare dark blue-grey stone wall in shadow. No bright light, no window and no important object there.
- Put all interesting objects in the LEFT THIRD and the RIGHT THIRD.
- Everything important lies between 15% and 75% of the picture height. The top 15% is only dark ceiling, the bottom 25% is only bare floor in shadow; both strips will be cut off.
- Real sizes: the back wall is about three metres away; one hanging longsword is about 35% of the picture height, the forge about 55%.
- NO shop counter, NO table and NO chair in front or in the middle.

DRAWING STYLE: hand-painted background from a 1990s Japanese fantasy game artbook. Dark brown ink outlines, thinner and softer than on the person in the reference, some fine ink hatching in the shadows, cel shading in 2-3 tones with soft warm gradients, light paper grain. Rich, precise detail in wood, stone and metal. All objects sit firmly on the wall, shelf or floor with proper contact shadows, one single unified scene.
The whole room is DARKER, LESS SATURATED and LOWER IN CONTRAST than a character portrait, so that a person pasted in front stands out clearly. Edges of the picture slightly darker.
NOT a photo, NOT 3D, NOT pixel art, NOT flat vector, NOT modern anime.
No people, no animals, no silhouettes, no portraits on the wall. No text, no letters, no numbers, no signs, no labels with writing, no logo, no emblem, no frame, no border, no user interface, no watermark.
```

## 道具店｜存檔名 bg_item.png

附圖：① 道具店老闆的半身照、② 做好的武器店背景

```
FIRST IMAGE = drawing style only. Copy ONLY its ink lines, hatching, cel shading and paper grain. Do NOT draw this person. Draw an EMPTY ROOM with nobody in it.
SECOND IMAGE = a finished background of the same game. Match its camera height, distance to the wall, line weight, detail level and darkness exactly. Do NOT copy its room, its furniture or its objects.

SCENE: inside a cosy, crowded herb and potion shop in a medieval mountain town, daytime.
BACK WALL: old dark walnut planks, a low beam along the ceiling with bundles of dried herbs, garlic and flowers hanging only over the left and right thirds.
LEFT THIRD: a small window with thick old glass panes, clear blue daytime sky and a green hill outside; under it a wooden shelf with clay jars, a brass balance scale and a mortar and pestle.
RIGHT THIRD: tall wooden shelves filled with small round and slim glass bottles in muted ruby red, amber, blue and moss green, corked jars, rolled cloth bandages, leather pouches and a small wooden box of crystals; one small lit brass lantern hangs beside the shelves.
LIGHT: soft daylight falls in from the LEFT window with a little dust floating in the beam; a weak warm glow from the lantern on the right. The bottles show tiny highlights, they do not glow.

COMPOSITION (strict): 16:9, camera at a standing person's eye level, looking straight at ONE flat back wall that runs parallel to the picture. No corner view, no wide-angle distortion, no tilt.
- A shopkeeper portrait will be pasted over the middle later. Keep the MIDDLE THIRD of the picture calm and plain: plain dark walnut planks in shadow. No bright light, no window and no important object there.
- Put all interesting objects in the LEFT THIRD and the RIGHT THIRD.
- Everything important lies between 15% and 75% of the picture height. The top 15% is only dark ceiling, the bottom 25% is only bare floor in shadow; both strips will be cut off.
- Real sizes: the back wall is about three metres away; one bottle is about 7% of the picture height, the window about 35%.
- NO shop counter, NO table and NO chair in front or in the middle.

DRAWING STYLE: hand-painted background from a 1990s Japanese fantasy game artbook. Dark brown ink outlines, thinner and softer than on the person in the reference, some fine ink hatching in the shadows, cel shading in 2-3 tones with soft warm gradients, light paper grain. Rich, precise detail in wood, stone and metal. All objects sit firmly on the wall, shelf or floor with proper contact shadows, one single unified scene.
The whole room is DARKER, LESS SATURATED and LOWER IN CONTRAST than a character portrait, so that a person pasted in front stands out clearly. Edges of the picture slightly darker.
NOT a photo, NOT 3D, NOT pixel art, NOT flat vector, NOT modern anime.
No people, no animals, no silhouettes, no portraits on the wall. No text, no letters, no numbers, no signs, no labels with writing, no logo, no emblem, no frame, no border, no user interface, no watermark.
```

## 教堂｜存檔名 bg_church.png

附圖：① 教堂女祭司的半身照、② 做好的武器店背景

```
FIRST IMAGE = drawing style only. Copy ONLY its ink lines, hatching, cel shading and paper grain. Do NOT draw this person. Draw an EMPTY ROOM with nobody in it.
SECOND IMAGE = a finished background of the same game. Match its camera height, distance to the wall, line weight, detail level and darkness exactly. Do NOT copy its room, its furniture or its objects.

SCENE: inside a small, quiet, elegant highland church built of stone, daytime. An invented fantasy faith of the sun.
BACK WALL: smooth pale blue-grey stone blocks, divided by slim round stone columns, low vaulted ribs above.
MIDDLE: one round stone window opening, centred at 50% of the picture width and 32% of the picture height, its diameter 22% of the picture width, with very simple tracery in the shape of a sun with eight straight rays and pale milky-white and pale-blue glass. It is dim and soft, only slightly brighter than the wall.
LEFT THIRD: one tall narrow arched window of coloured glass in simple geometric pieces, deep blue, wine red and old gold; below it an iron stand with several small lit candles.
RIGHT THIRD: the same tall arched window; below it a small stone altar shelf with a folded white cloth, a silver bowl and a vase of white highland flowers; a dark-blue cloth with a thin gold edge hangs on the column beside it.
LIGHT: cool, calm daylight; two soft beams fall from the side windows toward the floor and leave faint coloured patches on the stone; tiny warm points at the candles. No strong yellow behind the middle, because the priestess is blonde.

COMPOSITION (strict): 16:9, camera at a standing person's eye level, looking straight at ONE flat back wall that runs parallel to the picture. No corner view, no wide-angle distortion, no tilt.
- A shopkeeper portrait will be pasted over the middle later. Keep the MIDDLE THIRD of the picture calm and plain: pale blue-grey stone in soft shadow, with only the dim round window described above. No bright light and no other object there.
- Put all interesting objects in the LEFT THIRD and the RIGHT THIRD.
- Everything important lies between 15% and 75% of the picture height. The top 15% is only dark ceiling, the bottom 25% is only bare floor in shadow; both strips will be cut off.
- Real sizes: the back wall is about three metres away; a candle is about 6% of the picture height, a side window about 45%.
- NO shop counter, NO table and NO chair in front or in the middle.

DRAWING STYLE: hand-painted background from a 1990s Japanese fantasy game artbook. Dark brown ink outlines, thinner and softer than on the person in the reference, some fine ink hatching in the shadows, cel shading in 2-3 tones with soft warm gradients, light paper grain. Rich, precise detail in wood, stone and metal. All objects sit firmly on the wall, shelf or floor with proper contact shadows, one single unified scene.
The whole room is DARKER, LESS SATURATED and LOWER IN CONTRAST than a character portrait, so that a person pasted in front stands out clearly. Edges of the picture slightly darker.
NOT a photo, NOT 3D, NOT pixel art, NOT flat vector, NOT modern anime.
No people, no animals, no silhouettes, no portraits on the wall. No text, no letters, no numbers, no signs, no labels with writing, no logo, no emblem, no frame, no border, no user interface, no watermark.
```

## 旅店｜存檔名 bg_inn.png

附圖：① 朵拉的半身照、② 做好的武器店背景

```
FIRST IMAGE = drawing style only. Copy ONLY its ink lines, hatching, cel shading and paper grain. Do NOT draw this person. Draw an EMPTY ROOM with nobody in it.
SECOND IMAGE = a finished background of the same game. Match its camera height, distance to the wall, line weight, detail level and darkness exactly. Do NOT copy its room, its furniture or its objects.

SCENE: inside a warm, tidy country inn in a medieval mountain town, in the late morning, bright daytime outside.
BACK WALL: cream-coloured old plaster between dark oak posts and beams, dark wood panelling on the lower part.
LEFT THIRD: a stone fireplace, its centre at about 13% of the picture width, with a small calm fire; on its mantel shelf two pewter mugs and a small clay vase of wild flowers.
RIGHT THIRD: a wooden window with four panes, its centre at about 72% of the picture width, its curtains tied back; outside a clear BLUE DAYTIME SKY with white clouds and a green sunlit hill. To the right of the window a shelf with pewter mugs above three stacked oak barrels with taps. A small wooden board with a few hanging iron room keys between fireplace and middle.
LIGHT: fresh, soft daylight comes in through the RIGHT window and falls across the wall; the fire on the left gives only a weak warm glow. It is DAY: no moon, no stars, no dark sky, no sunset, no candles burning.

COMPOSITION (strict): 16:9, camera at a standing person's eye level, looking straight at ONE flat back wall that runs parallel to the picture. No corner view, no wide-angle distortion, no tilt.
- A shopkeeper portrait will be pasted over the middle later. Keep the MIDDLE THIRD of the picture calm and plain: plain cream plaster above plain dark wood panelling, in soft shadow. No bright light, no window and no important object there.
- Put all interesting objects in the LEFT THIRD and the RIGHT THIRD.
- Everything important lies between 15% and 75% of the picture height. The top 15% is only dark ceiling, the bottom 25% is only bare floor in shadow; both strips will be cut off.
- Real sizes: the back wall is about three metres away; one mug is about 6% of the picture height, the window about 35%, the fireplace about 55%.
- NO shop counter, NO table and NO chair in front or in the middle.

DRAWING STYLE: hand-painted background from a 1990s Japanese fantasy game artbook. Dark brown ink outlines, thinner and softer than on the person in the reference, some fine ink hatching in the shadows, cel shading in 2-3 tones with soft warm gradients, light paper grain. Rich, precise detail in wood, stone and metal. All objects sit firmly on the wall, shelf or floor with proper contact shadows, one single unified scene.
The whole room is DARKER, LESS SATURATED and LOWER IN CONTRAST than a character portrait, so that a person pasted in front stands out clearly. Edges of the picture slightly darker.
NOT a photo, NOT 3D, NOT pixel art, NOT flat vector, NOT modern anime.
No people, no animals, no silhouettes, no portraits on the wall. No text, no letters, no numbers, no signs, no labels with writing, no logo, no emblem, no frame, no border, no user interface, no watermark.
```
