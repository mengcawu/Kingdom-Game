"""片頭與選單循環轉成遊戲用的 .ogv。用法：python3 tools/intro_ogv.py <intro_edit 的輸出.mp4（不給字型，不燒標題）> <menu.mp4>
輸出 game/assets/video/intro.ogv、menu.ogv。音樂另存 audio/film.ogg（和配樂走同一條播放路徑，網頁版比較穩）。片頭最後 81 格就是選單畫面，選單檔從第 81 格起頭，接上去不會跳。"""
import os, subprocess, sys
import cv2, numpy as np
O = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../game/assets/video/")
FILM, MENU = sys.argv[1:3]; TAIL, X = 81, 18  # 片頭尾巴格數；循環接點淡接格數
a = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-i", FILM, "-an", "-c:v", "libtheora", "-b:v", "2500k", "-g", "48", O + "intro.ogv"])
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", FILM + ".wav", "-c:a", "libvorbis", "-q:a", "5", O + "../audio/film.ogg"], check=True)
c = cv2.VideoCapture(MENU); f = []
while True:
    ok, x = c.read()
    if not ok: break
    f.append(x)
L = len(f) - X
g = [cv2.addWeighted(f[L + i], 1 - (i + 1) / (X + 1), f[i], (i + 1) / (X + 1), 0) if i < X else f[i] for i in range(L)]
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1280x720", "-r", "24", "-i", "-", "-c:v", "libtheora", "-q:v", "7", "-g", "48", O + "menu.ogv"], stdin=subprocess.PIPE)
for x in g[TAIL:] + g[:TAIL]: p.stdin.write(x.tobytes())
p.stdin.close(); p.wait(); a.wait()
