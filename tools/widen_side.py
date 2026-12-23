"""把太扁的側面加寬：在平塗處插入整欄像素，不縮放。
標準：側面頭寬約為正面 85～90%，身寬約 60～75%。
用法：python3 widen_side.py <站姿資料夾> <兵種…>（覆寫 *_west.png、*_east.png，每個兵種只跑一次）"""
import sys
import numpy as np
from PIL import Image

ALL = (0, 40)
ADD = {  # (起訖列, 插入欄, 加幾欄)，由右往左排；最後是整體左移量
    "mage": ([(ALL, 20, 3), ((24, 40), 17, 1), (ALL, 16, 1)], 2),
    "monk": ([(ALL, 20, 3), ((24, 40), 17, 1), (ALL, 16, 1)], 2),
    "heavy": ([(ALL, 25, 1), (ALL, 18, 2)], 0),
    "knight": ([((23, 40), 18, 2), ((0, 23), 23, 2)], 0),
    "guard": ([((23, 40), 23, 1), ((23, 40), 18, 1)], 0),
    "bandit": ([((22, 32), 21, 2), ((32, 40), 18, 2)], 0),
}
src = sys.argv[1]
for n in sys.argv[2:]:
    a = np.asarray(Image.open(f"{src}/{n}_west.png").convert("RGBA")).copy()
    cuts, shift = ADD[n]
    for (y0, y1), x, k in cuts:
        r = a[y0:y1]
        assert not r[:, 40 - k:, 3].any(), (n, "超出畫布")
        a[y0:y1] = np.concatenate([r[:, :x], np.repeat(r[:, x:x + 1], k, 1), r[:, x:40 - k]], 1)
    a = np.roll(a, -shift, 1)
    Image.fromarray(a).save(f"{src}/{n}_west.png")
    Image.fromarray(a[:, ::-1]).save(f"{src}/{n}_east.png")
