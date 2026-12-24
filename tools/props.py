"""劇情小道具（手繪像素）：匕首、黑衣人的蒙面布。輸出 game/assets/ui/dagger_big.png、paper_big.png、cloth_big.png（字卡用，三倍）"""
import os
import numpy as np
from PIL import Image
U = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../game/assets/ui/")
C = {".": (0, 0, 0, 0), "k": (22, 16, 18, 255), "s": (214, 222, 232, 255), "t": (140, 152, 172, 255), "g": (230, 184, 76, 255), "h": (150, 100, 40, 255), "b": (92, 54, 32, 255),
     "a": (44, 44, 58, 255), "c": (70, 70, 90, 255), "d": (30, 30, 40, 255), "m": (232, 238, 246, 255),
     "p": (226, 204, 154, 255), "q": (200, 170, 112, 255), "r": (120, 74, 38, 255), "e": (52, 32, 24, 255), "o": (214, 108, 40, 255)}
def art(n, t):
    r = t.strip("\n").split("\n"); w = max(map(len, r)); im = Image.fromarray(np.array([[C[c] for c in l.ljust(w, ".")] for l in r], "uint8")); im.resize((im.width * 3, im.height * 3), 0).save(U + n + "_big.png")
art("dagger", """
..........kkkk
.........ksssk
........kssstk
.......ksssttk
......kssttkk.
.kkk.ksssttk..
.kggkssttkk...
..kggsttkk....
...kggtkk.....
..kbkggk......
.kbhkkggk.....
kghkk.kggk....
kggk...kkk....
.kk...........""")
art("cloth", """
..kkk..........kkk..
.kaackkkkkkkkkkcaak.
.kaaccccccccccccaak.
..kaacccccccccmmak..
..kaaaaccccccmmcak..
...kaaaaaaaaammak...
...kdaaaaaaaaammk...
....kdaaadaaaaak....
.....kdaadaaadk.....
......kddadadk......
.......kkdddk.......
.........kkk........""")
art("paper", """
.kkkkkkkkkkkkkkkk...
kpppppppppppppppqk..
kpqqqqqqqpqqqqppqk..
kpppppppppppppppqk..
kpqqqqpqqqqqqpppqk..
kpppppppppppppppqk..
kpqqqqqqpqqqqppqqk..
kppppppppppppqqrek..
kpqqqpqqqqpqqrrek...
kppppppppqqrreok....
kpqqqqpqqrreek......
kpppqqqrreok........
kqqqrrreek..........
kqrreeok............
.keek...............
..kk................""")

# 灰鷹之劍：斜放的長劍，銀刃、金色鷹翼護手、灰藍握柄
from PIL import ImageDraw
im = Image.new("RGBA", (44, 44)); d = ImageDraw.Draw(im); L = lambda a, b, c, w=1: d.line((*a, *b), fill=C[c], width=w)
L((12, 31), (40, 3), "k", 7); L((13, 30), (39, 4), "t", 5); L((13, 29), (38, 4), "s", 3); L((14, 28), (39, 3), "m", 1); L((4, 39), (12, 31), "k", 5); L((5, 38), (12, 31), "c", 3)
d.line((5, 22, 11, 27, 16, 32, 21, 38), fill=C["k"], width=6); d.line((5, 22, 11, 27, 16, 32, 21, 38), fill=C["g"], width=3); d.line((7, 25, 12, 30, 18, 36), fill=C["h"], width=1)
d.ellipse((1, 37, 7, 43), fill=C["k"]); d.ellipse((2, 38, 6, 42), fill=C["g"]); d.ellipse((11, 28, 15, 32), fill=(74, 122, 178, 255))
im.resize((88, 88), 0).save(U + "sword_big.png")
# 雲梯：靠在城牆上，高 72（牆頂到牆腳），寬 26
im = Image.new("RGBA", (26, 72)); d = ImageDraw.Draw(im)
for y in range(6, 70, 9):
    d.rectangle((3, y, 22, y + 4), fill=(30, 18, 12, 255)); d.rectangle((3, y + 1, 22, y + 2), fill=(176, 122, 66, 255)); d.line((3, y + 3, 22, y + 3), fill=(112, 70, 36, 255))
for x in (0, 20):
    d.rectangle((x, 0, x + 5, 71), fill=(30, 18, 12, 255)); d.rectangle((x + 1, 1, x + 4, 70), fill=(134, 86, 44, 255)); d.line((x + 1, 1, x + 1, 70), fill=(190, 136, 76, 255))
im.save(U + "ladder.png")
