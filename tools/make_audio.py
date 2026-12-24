"""自製音效與配樂（程式合成，無外部素材）：python3 make_audio.py <輸出資料夾>"""
import subprocess, sys, wave, os
import numpy as np
R = 32000
rng = np.random.RandomState(1)
out = sys.argv[1]
t_ = lambda s: np.arange(int(R * s)) / R
sq = lambda f, t, d=.5: np.where((f * t) % 1 < d, 1., -1.)
def env(n, a=.004, r=.05):
    e = np.ones(n); A = max(1, int(a * R)); K = min(n, max(1, int(r * R)))
    e[:A] = np.linspace(0, 1, A)[:n]; e[-K:] *= np.linspace(1, 0, K); return e
def sweep(f0, f1, s, d=.5):
    t = t_(s); f = f0 * (f1 / f0) ** (t / s); return np.where((np.cumsum(f) / R) % 1 < d, 1., -1.)
def noise(s, k=1):
    n = int(R * s); return np.repeat(rng.uniform(-1, 1, n // k + 1), k)[:n]
def dec(x, p): return x * np.exp(-np.arange(len(x)) / R * p)
def save(n, x, v=.5):
    x = np.clip(x * v, -1, 1)
    with wave.open(f"{out}/{n}.wav", "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((x * 32000).astype("<i2").tobytes())
cat = np.concatenate
save("cursor", dec(sweep(900, 1000, .04, .25), 40), .18)
save("ok", cat([dec(sweep(660, 660, .05, .25), 12), dec(sweep(990, 990, .10, .25), 22)]), .22)
save("cancel", cat([dec(sweep(520, 500, .05, .25), 12), dec(sweep(350, 330, .09, .25), 22)]), .22)
save("text", dec(sweep(1250, 1200, .018, .3), 60), .07)
save("swing", dec(noise(.16, 2) * np.linspace(.2, 1, int(R * .16)), 9), .30)
h = noise(.28, 4); save("hit", dec(h, 14) + dec(sweep(190, 60, .28), 13) * .8, .42)
save("crit", dec(noise(.45, 3), 8) + dec(sweep(320, 45, .45), 8), .45)
save("miss", dec(noise(.14, 1), 22), .16)
save("arrow", cat([dec(noise(.05, 1), 30), dec(sweep(1500, 500, .16, .2), 10) * .4]), .3)
save("heal", cat([dec(sweep(f, f, .11, .3), 9) for f in (523, 659, 784, 1047)]), .18)
save("magic", dec(sweep(420, 1500, .5, .3), 5) * .5 + dec(sweep(630, 2250, .5, .3), 6) * .3 + dec(noise(.5, 1), 7) * .25, .26)
save("charge", (sweep(90, 420, .75, .3) * .4 + noise(.75, 3) * (noise(.75, 300) > .35) * .7) * np.linspace(.2, 1, int(.75 * R)), .24)
save("fire", dec(noise(.7, 14), 4) + dec(sweep(150, 50, .7, .3), 7) * .6, .34)
save("holy", dec(sweep(880, 1760, .6, .3), 5) * .35 + dec(sweep(1320, 2640, .6, .3), 6) * .3 + dec(noise(.6, 2), 9) * .3, .24)
save("bolt", dec(noise(.5, 2) * (noise(.5, 260) > -.2), 6) + dec(sweep(1800, 70, .5, .2), 11) * .5, .40)
save("down", dec(noise(.6, 6), 6) + dec(sweep(260, 40, .6), 6) * .7, .4)
save("chest", cat([dec(sweep(f, f, .08, .3), 8) for f in (392, 523, 659)] + [dec(sweep(784, 784, .25, .3), 7)]), .2)
save("levelup", cat([dec(sweep(f, f, d, .3), 5) for f, d in ((523, .09), (523, .09), (523, .09), (698, .2), (659, .09), (698, .09), (784, .45))]), .2)
save("bell", sum(dec(np.sin(2 * np.pi * f * t_(2.2)), p) * a for f, p, a in ((220, 1.6, 1), (553, 2.4, .6), (883, 3.4, .4), (1320, 5, .25))), .35)

t = t_(1.7); f = np.where(t < .32, 196., 294.) * (1 + .005 * np.sin(2 * np.pi * 5 * t) * (t > .6)); ph = np.cumsum(f) / R  # 遠處的號角：兩個音
save("horn", sum(np.sin(2 * np.pi * k * ph) / k for k in range(1, 7)) * np.minimum(1, t * 18) * np.where(t < .32, 1, np.exp(-(t - .32) * 1.1)) * env(len(t), .02, .5), .26)

def wind(s, f0, f1):  # 風聲：窄頻雜訊，音高跟著陣風起落
    n = int(R * s); x = rng.uniform(-1, 1, n); y = np.zeros(n); a = b = 0.; u = np.arange(n) / n
    f = f0 + (f1 - f0) * np.sin(np.pi * u) ** 1.5 + 60 * np.sin(2 * np.pi * 2.3 * u * s)
    c = 2 * np.cos(2 * np.pi * f / R) * .992; 
    for i in range(n): a, b = x[i] + c[i] * a - .984 * b, a; y[i] = a
    return y / np.abs(y).max() * np.sin(np.pi * u) ** .8
save("wind", wind(.8, 500, 1300), .42)
save("gale", wind(2.6, 260, 720) * .7 + wind(2.6, 480, 1150) * .4, .5)

N = {n: i for i, n in enumerate("C C# D D# E F F# G G# A A# B".split())}
def hz(n):
    k = N[n[:-1]] + 12 * (int(n[-1]) + 1); return 440 * 2 ** ((k - 69) / 12)
def track(seq, beat, kind, vol, total):
    x = np.zeros(int(total * R) + R); p = 0
    for tok in seq.split():
        n, d = tok.split(":"); s = float(d) * beat; i = int(p * R)
        if n != "r":
            t = t_(s * (.93 if kind != "bass" else .85)); f = hz(n)
            vib = f * (1 + .004 * np.sin(2 * np.pi * 5.5 * t) * np.clip(t * 4 - .6, 0, 1))
            ph = np.cumsum(vib) / R
            if kind == "lead": w = np.where(ph % 1 < .25, 1., -1.) * .6 + np.where((ph * 1.003) % 1 < .5, 1., -1.) * .3
            elif kind == "soft": w = 2 * np.abs(2 * (ph % 1) - 1) - 1 + .25 * np.sin(4 * np.pi * ph)
            elif kind == "bass": w = 2 * np.abs(2 * (ph % 1) - 1) - 1 + .15 * np.where(ph % 1 < .5, 1, -1)
            else: w = np.where(ph % 1 < .125, 1., -1.)
            w = w * env(len(w), .006, min(.09, s * .4)) * np.exp(-t * (1.1 if kind in ("lead", "soft") else 3.0))
            x[i:i + len(w)] += w * vol
        p += s
    return x[:int(total * R)], p
def drums(pat, beat, bars, total, v):
    x = np.zeros(int(total * R) + R); st = beat / 4
    for b in range(bars):
        for k, c in enumerate(pat):
            i = int((b * len(pat) + k) * st * R)
            if c == "k": w = dec(sweep(150, 45, .12), 22) * 1.1
            elif c == "s": w = dec(noise(.11, 2), 28) * .8
            elif c == "h": w = dec(noise(.03, 1), 90) * .35
            else: continue
            x[i:i + len(w)] += w * v
    return x[:int(total * R)]
def arp(chords, beat, pat, vol, total, kind="pluck"):
    return track(" ".join(" ".join(f"{c.split('/')[i]}:.5" for i in pat) for c in chords.split()), beat, kind, vol, total)[0]
def bass(roots, beat, rhythm, vol, total):
    return track(" ".join(" ".join(f"{r}:{d}" for d in rhythm) for r in roots.split()), beat, "bass", vol, total)[0]
def song(name, bpm, bars, lead, chords, roots, pat, rhythm, dr, kinds=("lead", "pluck"), lv=.20):
    beat = 60 / bpm; total = bars * 4 * beat
    L, p = track(lead, beat, kinds[0], lv, total)
    assert abs(p - total) < .01, (name, p / beat, bars * 4)
    x = L + arp(chords, beat, pat, .055, total, kinds[1]) + bass(roots, beat, rhythm, .24, total)
    e = int(R * beat * .75); x[e:] += x[:-e] * .16
    if dr: x += drums(dr, beat, bars, total, .20)
    x = x / np.abs(x).max() * .55
    save("_t", x, 1)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{out}/_t.wav", "-c:a", "libvorbis", "-q:a", "3", f"{out}/{name}.ogg"], check=True)
    os.remove(f"{out}/_t.wav")
P8 = (0, 1, 2, 1, 3, 2, 1, 2)
song("bgm_player", 126, 16,
     "D4:1 F4:.5 G4:.5 A4:2 A#4:.5 A4:.5 G4:1 F4:1 E4:1 F4:1.5 G4:.5 A4:1 F4:1 E4:3 r:1 "
     "D4:1 F4:.5 G4:.5 A4:2 C5:.5 A#4:.5 A4:1 G4:1 A4:1 A#4:1 A4:.5 G4:.5 F4:1 E4:1 D4:3 r:1 "
     "F4:1.5 G4:.5 A4:1 C5:1 D5:1.5 C5:.5 A4:2 A#4:1 A4:.5 G4:.5 F4:1 A#4:1 A4:3 G4:1 "
     "F4:1.5 G4:.5 A4:1 C5:1 D5:1 E5:1 F5:2 E5:1 D5:.5 C#5:.5 E5:1 C#5:1 D5:3 r:1",
     "D3/A3/D4/F4 G3/A#3/D4/G4 A#3/D4/F4/A#4 A3/C#4/E4/A4 D3/A3/D4/F4 F3/A3/C4/F4 G3/A#3/D4/G4 D3/A3/D4/F4 "
     "F3/A3/C4/F4 D3/A3/D4/F4 G3/A#3/D4/G4 A3/C4/E4/A4 F3/A3/C4/F4 A#3/D4/F4/A#4 A3/C#4/E4/A4 D3/A3/D4/F4",
     "D2 G2 A#2 A2 D2 F2 G2 D2 F2 D2 G2 A2 F2 A#2 A2 D2", P8, (1, .5, .5, 1, 1), "k.h.s.h.k.k.s.hh")
song("bgm_enemy", 138, 8,
     "E4:.5 E4:.5 G4:1 F#4:1 E4:1 A#4:2 A4:2 E4:.5 E4:.5 G4:1 B4:1 A4:1 G4:3 F#4:1 "
     "C5:1.5 B4:.5 A4:1 G4:1 F#4:2 D#4:2 E4:1 G4:1 F#4:1 D#4:1 E4:3 r:1",
     "E3/G3/B3/E4 E3/G3/A#3/E4 E3/G3/B3/E4 C3/E3/G3/C4 A3/C4/E4/A4 B3/D#4/F#4/B4 E3/G3/B3/E4 E3/G3/B3/E4",
     "E2 E2 E2 C2 A2 B2 E2 E2", (0, 0, 1, 0, 2, 0, 1, 0), (.5,) * 8, "k.hhs.hkk.hhs.sh")
song("bgm_story", 84, 8,
     "G4:1.5 A4:.5 B4:1 D5:1 C5:2 B4:1 A4:1 B4:1.5 A4:.5 G4:1 E4:1 D4:3 r:1 "
     "E4:1 G4:1 A4:1 B4:1 C5:1.5 B4:.5 A4:2 G4:1 F#4:1 A4:1 C5:1 G4:3 r:1",
     "G3/B3/D4/G4 C4/E4/G4/C5 E3/G3/B3/E4 D3/F#3/A3/D4 C3/E3/G3/C4 A3/C4/E4/A4 D3/F#3/A3/D4 G3/B3/D4/G4",
     "G2 C2 E2 D2 C2 A2 D2 G2", P8, (2, 2), "", ("soft", "soft"), .24)
song("bgm_tense", 72, 8,
     "A3:2 C4:1 B3:1 A3:3 r:1 F4:1.5 E4:.5 D4:1 C4:1 B3:3 r:1 A3:1 C4:1 E4:1 F4:1 E4:2 D#4:2 D4:1 C4:1 B3:1 G#3:1 A3:3 r:1",
     "A3/C4/E4/A4 A3/C4/E4/A4 D3/F3/A3/D4 E3/G#3/B3/E4 F3/A3/C4/F4 F3/A3/B3/D#4 D3/F3/A3/D4 A3/C4/E4/A4",
     "A2 A2 D2 E2 F2 F2 E2 A2", (0, 2, 1, 2, 0, 2, 1, 2), (3, 1), "k.......k.......", ("soft", "soft"), .26)
song("bgm_oath", 100, 8,
     "D4:1 A4:1.5 G4:.5 F#4:1 G4:1 B4:2 A4:1 B4:1 C#5:1 D5:1 E5:1 F#5:2 E5:2 "
     "D5:1.5 C#5:.5 B4:1 A4:1 B4:1 D5:1 G5:2 F#5:1 E5:1 D5:1 C#5:1 D5:4",
     "D3/F#3/A3/D4 G3/B3/D4/G4 B3/D4/F#4/B4 A3/C#4/E4/A4 B3/D4/F#4/B4 G3/B3/D4/G4 A3/C#4/E4/A4 D3/F#3/A3/D4",
     "D2 G2 B2 A2 B2 G2 A2 D2", P8, (1, 1, 1, 1), "k...s...k.k.s...")

song("bgm_festival", 126, 8,
     "G4:.5 B4:.5 D5:.5 B4:.5 G5:1 D5:1 E5:.5 D5:.5 C5:.5 B4:.5 A4:1 D4:1 B4:.5 C5:.5 D5:.5 B4:.5 E5:1 C5:1 A4:.5 B4:.5 A4:.5 F#4:.5 G4:2 "
     "G4:.5 B4:.5 D5:.5 B4:.5 G5:1 D5:1 E5:.5 F#5:.5 G5:.5 E5:.5 D5:1 B4:1 C5:.5 E5:.5 D5:.5 C5:.5 B4:1 A4:1 G4:1.5 A4:.5 G4:1 r:1",
     "G3/B3/D4/G4 A3/C4/E4/A4 C4/E4/G4/C5 D3/F#3/A3/D4 G3/B3/D4/G4 C4/E4/G4/C5 D3/F#3/A3/D4 G3/B3/D4/G4",
     "G2 A2 C2 D2 G2 C2 D2 G2", P8, (1, 1, 1, 1), "k.h.s.h.k.h.s.h.")
song("bgm_escape", 144, 16,
     "A4:.5 A4:.5 C5:.5 A4:.5 E5:1.5 D5:.5 C5:.5 B4:.5 A4:.5 B4:.5 G4:2 F4:.5 G4:.5 A4:.5 C5:.5 D5:1.5 C5:.5 B4:.5 C5:.5 B4:.5 G#4:.5 E4:2 "
     "A4:.5 A4:.5 C5:.5 A4:.5 E5:1.5 F5:.5 E5:.5 D5:.5 C5:.5 D5:.5 E5:1 G5:1 F5:1 E5:.5 D5:.5 C5:1 B4:1 A4:3 r:1 "
     "C5:1.5 D5:.5 E5:1 G5:1 F5:1.5 E5:.5 D5:2 B4:1.5 C5:.5 D5:1 F5:1 E5:1.5 D5:.5 C5:2 "
     "A4:1 B4:1 C5:1 D5:1 E5:1 D5:.5 C5:.5 B4:1 G4:1 F4:1 A4:1 G#4:1 B4:1 A4:3 r:1",
     "A3/C4/E4/A4 G3/B3/D4/G4 F3/A3/C4/F4 E3/G#3/B3/E4 A3/C4/E4/A4 C4/E4/G4/C5 D3/F3/B3/D4 A3/C4/E4/A4 "
     "C4/E4/G4/C5 D3/F3/A3/D4 G3/B3/D4/G4 C4/E4/G4/C5 F3/A3/C4/F4 E3/G3/B3/E4 E3/G#3/B3/E4 A3/C4/E4/A4",
     "A2 G2 F2 E2 A2 C2 E2 A2 C2 D2 G2 C2 F2 E2 E2 A2", P8, (.5,) * 8, "k.hhs.hkk.hhs.hh")
