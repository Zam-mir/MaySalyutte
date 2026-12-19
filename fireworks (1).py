from math import sin, cos, pi, exp
from random import random
from pathlib import Path
import ctypes as ct
import subprocess
import sys
import numpy as np

FPS, LENGTH = 60, 18
BREAK = 3.50
CENTER = (540, 514)

def fireworks(t):
    sky = NightSky(t)
    sky.city_lights()
    if t < BREAK:
        path = ascent(CENTER, BREAK)
        heat = flame(t / BREAK)
        sky.fuse(path, t, heat, "|!:.+'")
    else:
        age = t - BREAK
        sky.flash(CENTER, age)
        spread = age * (1 - .27*exp(-age))
        sky.chrysanthemum(CENTER, spread)
        for shell in satellites:
            dt = age - shell.delay
            if dt < shell.life:
                sky.bloom(shell, dt)
        fall = gravity(age, drag=0.29)
        for branch in willow:
            if age < branch.life:
                sky.cascade(branch, age, fall)
    sky.reflect(sin(2 * pi * t / 3))
    return sky.expose()


# ---------------------------------------------------------------------------
# Видеода кўринмаган ёрдамчи қисмлар (юқоридаги функция ишлashi учун)
# ---------------------------------------------------------------------------
W, H, HORIZON = 1080, 1100, 960
rng = np.random.default_rng(11)

def _hash(n):
    """Тезкор детерминистик ҳэш (0..1)."""
    return ct.c_uint32(int(n) * 2654435761).value / 2**32

def _line(p, q, step=3.0):
    n = max(2, int(np.hypot(q[0] - p[0], q[1] - p[1]) / step))
    s = np.linspace(0, 1, n)[:, None]
    return np.array(p) * (1 - s) + np.array(q) * s

# ---- статик қатлам: юлдузлар, шаҳар, кўприклар ---------------------------
STAR_XY = rng.uniform((0, 0), (W, HORIZON - 80), (520, 2))
STAR_B = rng.uniform(.15, .7, 520)

_xy, _col = [], []
def _add(xy, col):
    xy = np.asarray(xy, float).reshape(-1, 2)
    _xy.append(xy)
    _col.append(np.broadcast_to(np.asarray(col, float), (len(xy), 3)))

WARM = np.array([(255, 200, 120), (200, 220, 255), (255, 255, 255), (255, 160, 80)]) / 255
# олдинги қатлам (сув/йўл чироқлари)
n = 6000
fy = HORIZON + (H - HORIZON) * rng.random(n) ** 1.4
fx = rng.uniform(0, W, n)
_add(np.c_[fx, fy], WARM[rng.integers(0, 4, n)] * rng.uniform(.06, .28, (n, 1)))
# биноlar
for _ in range(70):
    bx, bw, bh = rng.uniform(0, W), rng.uniform(8, 26), rng.uniform(10, 75)
    k = int(bw * bh / 18)
    _add(np.c_[rng.uniform(bx, bx + bw, k), rng.uniform(HORIZON - bh, HORIZON, k)],
         WARM[rng.integers(0, 4, k)] * rng.uniform(.2, .6, (k, 1)))
# кўприклар
for tx in (180, 905):
    top = (tx, 858)
    _add(_line(top, (tx, HORIZON), 2.5), (.9, .95, 1.0))
    _add([top], (1.0, .15, .1))
    _add(_line((tx - 400, HORIZON - 3), (tx + 400, HORIZON - 3), 4), (.35, .45, .6))
    for side in (-1, 1):
        for i in range(1, 17):
            _add(_line(top, (tx + side * i * 24, HORIZON - 3), 3), (.28, .4, .75))

CITY_XY = np.concatenate(_xy)
CITY_COL = np.concatenate(_col)
CITY_PH = np.array([_hash(i) for i in range(len(CITY_XY))])
WATER_TEX = (rng.uniform(0, 1.6, (H, W)) ** 3).astype(np.float32)
for _ in range(2):  # мулойим текстура
    WATER_TEX = (WATER_TEX + np.roll(WATER_TEX, 1, 1) + np.roll(WATER_TEX, -1, 1)) / 3


# ---- ёрдамчи функциялар -----------------------------------------------------
def ascent(center, T):
    """Ракета траекторияси: пастдан портлаш нуқтасигача (секинлашиб)."""
    start = np.array((center[0] - 6, HORIZON - 30), float)
    end = np.array(center, float)
    def path(tt):
        u = min(max(tt / T, 0), 1)
        return start + (end - start) * (1 - (1 - u) ** 2)
    return path

def flame(x):
    """Олов ранги: оқдан тўқ сариққа."""
    x = min(max(x, 0), 1)
    return np.array((1.0, .95 - .55 * x, .75 - .6 * x)) * 2.2

class Fall(float):
    v = 0.0

def gravity(age, drag=0.29, g=130.0):
    f = Fall(g * (age - (1 - exp(-drag * age)) / drag))
    f.v = g * (1 - exp(-drag * age))
    return f


class Shell:
    """Марказий чақнаш ичидаги рангли кичик портлашлар."""
    def __init__(self):
        a, r = random() * 2 * pi, 40 + random() * 140
        self.pos = np.array((CENTER[0] + r * cos(a), CENTER[1] + r * sin(a) * .9))
        self.delay = .05 + random() * .55
        self.life = 1.4 + random() * .6
        self.size = 70 + random() * 45
        self.color = np.array([(1, .15, .25), (.2, .4, 1), (.2, 1, .45),
                               (.8, .25, 1), (1, .35, .8), (.3, .8, 1)][int(random() * 6)])
        self.ang = np.linspace(0, 2 * pi, 70, endpoint=False) + random()

class Branch:
    """Тилла рангли тол (willow) шохчаси."""
    def __init__(self):
        a = random() * 2 * pi
        self.dir = np.array((cos(a), sin(a)))
        self.speed = 60 + 380 * random() ** .6
        self.weight = .65 + random() * .5
        self.life = 4.5 + random() * 4.5

satellites = [Shell() for _ in range(9)]
willow = [Branch() for _ in range(800)]
RAY_A = rng.uniform(0, 2 * pi, 430)
RAY_S = rng.uniform(.72, 1.0, 430)
GOLD = np.array((1.0, .78, .42))


class NightSky:
    def __init__(self, t):
        self.t = t
        self.pts = []
        self.k = 0.0
        tw = .6 + .4 * np.sin(t * 2 + STAR_XY[:, 0])
        self._put(STAR_XY, np.outer(STAR_B * tw, (.85, .9, 1.0)), big=False)

    def _put(self, xy, col, big=True):
        xy = np.asarray(xy, float).reshape(-1, 2)
        col = np.broadcast_to(np.asarray(col, float).reshape(-1, 3), (len(xy), 3))
        if big:                                  # 2x2 нуқта — учқун яққолроқ
            xy = np.concatenate([xy + o for o in ((0, 0), (1, 0), (0, 1), (1, 1))])
            col = np.tile(col, (4, 1))
        self.pts.append((xy, col))

    def city_lights(self):
        tw = .85 + .15 * np.sin(self.t * 3 + CITY_PH * 6.283)
        self._put(CITY_XY, CITY_COL * tw[:, None], big=False)

    # --- ракета ---
    def fuse(self, path, t, heat, chars):
        head = path(t)
        dots = [9, 7, 5, 4, 3, 2]
        for i, ch in enumerate(chars):          # ҳар бир белги — изнинг бир бўлаги
            tt = t - (i + .3) * .035
            seg = []
            for j in range(dots[i % len(dots)]):
                p = path(tt - j * .006)
                seg.append(p + rng.normal(0, 1.2 + i * .5, 2))
            fade = 1 - i / (len(chars) + 1)
            self._put(seg, heat * fade * .9)
        self._put([head], (3.0, 2.8, 2.2))

    # --- портлаш ---
    def flash(self, center, age):
        if age > .35:
            return
        r = np.random.default_rng(int(age * 1000))
        p = r.normal(0, 45, (350, 2)) + center
        self._put(p, np.full((350, 3), 3.2 * (1 - age / .35)))

    def chrysanthemum(self, center, spread):
        age = self.t - BREAK
        fade = max(0.0, 1 - age / 2.8) ** 1.4
        if fade <= 0:
            return
        R = 400 * spread * RAY_S
        d = np.c_[np.cos(RAY_A), np.sin(RAY_A)]
        for k in range(0, 9, 2):                # узилувчан (штрихли) из
            r = np.maximum(R - k * 7 * RAY_S, 0)[:, None]
            p = np.array(center) + d * r + (0, 6 * spread ** 2)
            self._put(p, GOLD * fade * (3.2 if k == 0 else 1.6))

    def bloom(self, shell, dt):
        if dt < 0:
            return
        r = shell.size * (1 - exp(-4 * dt))
        fade = max(0.0, 1 - dt / shell.life) ** 1.5
        p = shell.pos + r * np.c_[np.cos(shell.ang), np.sin(shell.ang)]
        tw = .6 + .4 * np.sin(dt * 25 + shell.ang * 7)
        self._put(p, np.outer(tw * fade * 3.5, shell.color))

    def cascade(self, branch, age, fall):
        fade = (1 - age / branch.life) ** 1.2
        a = 1.8
        rad = branch.speed * (1 - exp(-a * age)) / a
        rdot = branch.speed * exp(-a * age)
        head = np.array(CENTER) + branch.dir * rad + (0, fall * branch.weight)
        vel = branch.dir * rdot + (0, fall.v * branch.weight)
        k = np.arange(0, 18)[:, None]
        trail = head - vel * k * .03
        trail = trail[::1]
        w = (1 - k / 18.0) * fade
        flick = .6 + .4 * sin(age * 30 + branch.speed)
        dash = (k[:, 0] % 2 == 0)[:, None]      # штрихли из
        self._put(trail, GOLD * w * dash * 2.2 * flick)
        self._put([head], (4.0, 3.6, 2.8) * np.array(fade * flick))

    def reflect(self, k):
        self.k = k

    # --- сўнгги тасвир ---
    def expose(self):
        xy = np.concatenate([p for p, _ in self.pts])
        col = np.concatenate([c for _, c in self.pts])
        xi, yi = xy[:, 0].astype(int), xy[:, 1].astype(int)
        m = (xi >= 0) & (xi < W) & (yi >= 0) & (yi < H)
        idx = yi[m] * W + xi[m]
        img = np.stack([np.bincount(idx, weights=col[m, c], minlength=H * W)
                        for c in range(3)], -1).reshape(H, W, 3).astype(np.float32)

        # осмондаги ёруғлик шаҳар/сувда акс этади
        energy = img[:HORIZON - 60].mean((0, 1))
        water = np.linspace(1, .4, H - HORIZON)[:, None, None]
        img[HORIZON:] += (np.minimum(energy * 10, .12) * (.75 + .25 * self.k) * water
                          * WATER_TEX[HORIZON:, :, None])

        # glow: 4x кичрайтириб, хиралаштириб, қайта қўшиш
        s = img.reshape(H // 4, 4, W // 4, 4, 3).mean((1, 3))
        for _ in range(3):
            s = (s + np.roll(s, 1, 0) + np.roll(s, -1, 0)) / 3
            s = (s + np.roll(s, 1, 1) + np.roll(s, -1, 1)) / 3
        glow = np.repeat(np.repeat(s, 4, 0), 4, 1)
        img = img + glow * 3.0

        img += np.array((.012, .014, .028), np.float32)        # тунги осмон фони
        out = 1 - np.exp(-img * 1.3)
        return (out * 255).clip(0, 255).astype(np.uint8)


HERE = Path(__file__).resolve().parent

def find_music():
    """Код турган папкадан MP3 (ёки бошқа аудио) файлни топади."""
    for pat in ("music.*", "*.mp3", "*.m4a", "*.wav", "*.ogg"):
        for f in sorted(HERE.glob(pat)):
            if f.suffix.lower() in (".mp3", ".m4a", ".wav", ".ogg"):
                return f
    return None


def render(out="fireworks.mp4", fps=FPS, length=LENGTH):
    out = HERE / out
    music = find_music()
    silent = out.with_name("_silent.mp4") if music else out
    ff = subprocess.Popen(
        ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
         "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-c:v", "libx264",
         "-pix_fmt", "yuv420p", "-crf", "18", str(silent)],
        stdin=subprocess.PIPE)
    total = int(fps * length)
    for i in range(total):
        ff.stdin.write(fireworks(i / fps).tobytes())
        if i % fps == 0:
            print(f"\r{i / total:4.0%}", end="", flush=True)
    ff.stdin.close()
    ff.wait()

    if music:                                    # тасвирга мусиқа қўшиш
        print(f"\nМусиқа қўшилмоқда: {music.name}")
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-i", str(silent), "-i", str(music),
             "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac",
             "-t", str(length), "-af", f"afade=t=out:st={max(length - 2, 0)}:d=2",
             str(out)], check=True)
        silent.unlink()
    else:
        print("\nМусиқа топилмади: MP3 файлни шу папкага music.mp3 деб қўйинг.")
    print(f"Тайёр: {out}")


if __name__ == "__main__":
    # python fireworks.py            -> 60 FPS, 18 сония, мусиқа билан
    # python fireworks.py 30 6       -> 30 FPS, 6 сония (тез синов учун)
    fps = int(sys.argv[1]) if len(sys.argv) > 1 else FPS
    length = float(sys.argv[2]) if len(sys.argv) > 2 else LENGTH
    render("fireworks.mp4", fps, length)
