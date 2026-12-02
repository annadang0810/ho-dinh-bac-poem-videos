"""'Về đi thu ơi' - Hồ Đình Bắc (7/2011). 9:16 for Facebook Reels, bilingual subtitles, built on Hà Hồ's own autumn photos.

The photos are the family's own and are kept in ./photos (not committed). Each line of the poem gets a photo,
with a slow zoom (Ken Burns), cross-fades, and effects drawn from the words: falling leaves on the autumn wind,
a thin moon, a purple dusk, the Ngâu rain on the pond, and a bridge of magpies (cầu Ô Thước) arching across the sky.

Usage: python3 silk.py stills 4 12 30 ... | python3 silk.py full START END out.mp4 | python3 silk.py dur
"""
import sys, os, math, json, subprocess, importlib.util
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

HERE = os.path.dirname(os.path.abspath(__file__))
PHOTOS = os.environ.get("PHOTO_DIR", os.path.join(HERE, "photos"))
_spec = importlib.util.spec_from_file_location("village", os.path.join(HERE, "..", "chi-bon-mua-troi", "silk.py"))
V = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(V)        # shared text / seal / silk helpers
W, H, FPS = V.W, V.H, V.FPS
C, env, ink_text, line_mask, paste_rgba, over, Lm, A = V.C, V.env, V.ink_text, V.line_mask, V.paste_rgba, V.over, V.Lm, V.A
xx, yy = V.xx, V.yy
rng = np.random.default_rng(9)

TITLE, TITLE_EN = "Về đi thu ơi", "Come Back, Autumn"
STANZAS = [
    [("Về đi thu vẫn còn son", "Come back, autumn, while you are still young"),
     ("Nắng thu giờ mới viền tròn đám mây", "Autumn sun has only just rimmed the clouds"),
     ("Gió thu thoảng chút heo may", "The autumn wind carries a hint of chill"),
     ("Trăng thu một mảnh hao gầy xa xôi", "The autumn moon, a thin sliver far away")],
    [("Về đi thu chớm sang rồi", "Come back, autumn has just begun"),
     ("Hoàng hôn nhuộm tím chân trời xa xăm", "Dusk dyes the distant horizon purple"),
     ("Về đi cơ hội trong năm", "Come back, this is the one chance in the year"),
     ("Mưa ngâu chỉ có một lần mà thôi", "The Ngâu rain falls only once a year")],
    [("Thương tình cách trở xa xôi", "Pity a love kept so far apart"),
     ("Em đừng lỗi hẹn để trời không mưa", "Don't break your promise and leave the sky dry"),
     ("Chân cầu Ô Thước đang chờ", "At the foot of the Magpie Bridge, I wait"),
     ("Về đi đừng để bao giờ cách xa", "Come back, let us never be apart again")],
    [("Mưa Ngâu tháng bẩy nhạt nhoà.", "The Ngâu rain of the seventh month blurs all."),
     ("Về đi thu hỡi xót xa tình buồn..", "Come back, autumn, aching with a sorrowful love..")],
]
NS = len(STANZAS)
ST0, ST_LEN = 7.0, 12.0
TM = {"title": [0.5, 6.5], "lines": [[ST0 + s * ST_LEN + j * 2.6 for j in range(len(STANZAS[s]))] for s in range(NS)],
      "stanza_end": [ST0 + (s + 1) * ST_LEN - 0.4 for s in range(NS)]}
TM["end"] = [ST0 + NS * ST_LEN + 0.3, ST0 + NS * ST_LEN + 6.5]; TM["dur"] = TM["end"][1] + 0.5
_tj = os.path.join(HERE, "timing.json")
if os.path.exists(_tj):
    TM.update(json.load(open(_tj)))
T_TITLE, T_END, DUR = tuple(TM["title"]), tuple(TM["end"]), TM["dur"]
LN, SE = TM["lines"], TM["stanza_end"]
FLAT = [t for st in LN for t in st]                     # all 14 line start times

# ---- photos: 9:16 crops (x offset into the 1512-wide photo); the golf-course sign and box are cropped out ----
CROPX = {"tan-cam": 200, "duong-nang-may": 330, "lieu-ho": 250, "duong-troi-xanh": 300,
         "cay-vang-1": 320, "duong-may-xam": 380, "cay-vang-2": 260, "cay-lon": 0, "troi-may": 380}
ZOOM = 1.12
def load(name):
    im = Image.open(os.path.join(PHOTOS, name + ".jpg")).convert("RGB")
    w = int(im.height * 9 / 16); x0 = min(CROPX[name], im.width - w)
    im = ImageEnhance.Color(im.crop((x0, 0, x0 + w, im.height))).enhance(0.95)
    return im.resize((int(W * ZOOM), int(H * ZOOM)), Image.LANCZOS)
PH = {k: load(k) for k in CROPX}
def kenburns(name, u, direction=1):
    im = PH[name]; z = 1.0 + (ZOOM - 1.0) * (u if direction > 0 else 1 - u)
    w, h = im.width / z, im.height / z
    cx = im.width / 2 + (u - 0.5) * 30 * direction; cy = im.height / 2 - (u - 0.5) * 40
    cx = min(max(cx, w / 2), im.width - w / 2); cy = min(max(cy, h / 2), im.height - h / 2)
    return np.asarray(im.resize((W, H), Image.BILINEAR, box=(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2))).astype(np.float32)

# one photo per line (the title card plays over the first two)
LINE_PHOTO = ["tan-cam", "duong-nang-may", "lieu-ho", "duong-troi-xanh",
              "cay-vang-1", "troi-may", "cay-vang-2", "lieu-ho",
              "duong-may-xam", "cay-lon", "duong-nang-may", "duong-troi-xanh",
              "lieu-ho", "tan-cam"]
FADE = 1.0
SHOTS = [("cay-lon", 0.0, FLAT[0] - 0.6, 1)]
for i, name in enumerate(LINE_PHOTO):
    a = FLAT[i] - 0.6
    b = (FLAT[i + 1] - 0.6) if i + 1 < len(FLAT) else DUR + 1
    SHOTS.append((name, a, b, 1 if i % 2 == 0 else -1))

# ---- effects ----
RAIN = dict(x=rng.uniform(-200, W + 200, 260).astype(np.float32), y0=rng.uniform(0, H, 260).astype(np.float32),
            v=rng.uniform(900, 1300, 260).astype(np.float32), L=rng.uniform(26, 56, 260).astype(np.float32))
LEAVES = [dict(x=rng.uniform(0, W), y0=rng.uniform(0, H), v=rng.uniform(60, 120), sw=rng.uniform(30, 70), ph=rng.uniform(0, 6.3),
               r=rng.uniform(7, 13), c=C(*rng.choice([[214, 150, 60], [196, 100, 50], [230, 180, 80], [170, 80, 50]])),
               rot=rng.uniform(0, 360), spin=rng.uniform(-200, 200)) for _ in range(22)]
VIGN = (1 - 0.45 * (((xx - W / 2) / (W / 2)) ** 2 * 0.7 + ((yy - H * 0.6) / (H / 2)) ** 2 * 0.6))[..., None]
MOON_D = np.sqrt((xx - 860) ** 2 + (yy - 805) ** 2)[..., None]
MOON_CUT = np.sqrt((xx - 878) ** 2 + (yy - 795) ** 2)[..., None]
def L(i): return FLAT[i]
def leaves(fr, t, a, wind=1.0):
    for lf in LEAVES:
        y = (lf["y0"] + lf["v"] * t) % (H + 100) - 50
        x = (lf["x"] + t * 160 * wind + lf["sw"] * math.sin(t * 1.3 + lf["ph"])) % (W + 100) - 50
        r = lf["r"]
        im = Image.new("L", (int(r * 4), int(r * 4)), 0)
        ImageDraw.Draw(im).ellipse([r, r * 1.5, r * 3, r * 2.5], fill=255)
        m = np.asarray(im.rotate(lf["rot"] + lf["spin"] * t, resample=Image.BILINEAR)).astype(np.float32) / 255
        V.paste_mask(fr, m, x, y + m.shape[0] / 2, lf["c"], 0.9 * a)
def rain(fr, t, a):
    im = Lm(); d = ImageDraw.Draw(im)
    ys = (RAIN["y0"] + RAIN["v"] * t) % (H + 100) - 50; xs = RAIN["x"] - 0.12 * ys
    for x, y, Lr in zip(xs, ys, RAIN["L"]):
        d.line([(x, y), (x + 0.12 * Lr, y - Lr)], fill=190, width=2)
    over(fr, C(232, 236, 244), A(im, 0.6) * 0.7 * a)
def magpie_bridge(fr, t, a, t0):
    """cầu Ô Thước: birds gathering one by one into an arch across the sky"""
    m = Lm(); d = ImageDraw.Draw(m)
    n = 17
    for k in range(n):
        ka = min(1, max(0, (t - t0 - 0.12 * k) / 0.6))
        if ka <= 0: continue
        u = k / (n - 1)
        x = 110 + 860 * u; y = 1180 - 250 * math.sin(math.pi * u)
        x += (1 - ka) * 200 * (1 if k % 2 else -1); y += (1 - ka) * 120
        fl = 9 * math.sin(t * 9 + k)
        d.line([(x - 18, y - fl), (x, y), (x + 18, y - fl)], fill=255, width=4)
    over(fr, C(252, 248, 232), A(m, 0.6) * a)                              # birds of light against the dusk
    over(fr, C(250, 236, 200), A(m, 10) * 0.6 * a)

# ---- text ----
F_VN, F_EN = ImageFont.truetype(V.LORA, 50), ImageFont.truetype(V.LORA_I, 31)
ST_M = [[(line_mask(vn, F_VN, 250 + j * 138), line_mask(en, F_EN, 302 + j * 138)) for j, (vn, en) in enumerate(st)] for st in STANZAS]
TITLE_M = [line_mask(TITLE, ImageFont.truetype(V.LORA_I, 116), 330), line_mask(TITLE_EN, ImageFont.truetype(V.LORA_I, 44), 440),
           line_mask("Thơ: Hồ Đình Bắc", ImageFont.truetype(V.LORA_I, 46), 515)]
band = np.clip(1 - np.abs(yy - 480) / 400, 0, 1) ** 0.35
BAND = np.asarray(Image.fromarray((band * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(50))).astype(np.float32)[..., None] / 255
SILK = 1 + (V.SILK - 1) * 0.5

def frame_at(t):
    acc = []
    for name, a, b, dr in SHOTS:
        e = env(t, a - 0.001, b + FADE, FADE if a > 0 else 0.001, FADE)
        if e > 0: acc.append((e, kenburns(name, np.clip((t - a) / max(1e-3, b + FADE - a), 0, 1), dr)))
    tot = sum(e for e, _ in acc) or 1.0
    fr = sum(im * (e / tot) for e, im in acc)
    # dusk: the thin moon (line 4), the purple horizon (line 6), the magpie bridge at nightfall (line 11)
    moon = env(t, L(3) - 0.5, L(4) - 0.3, 1.2, 1.0)
    purple = env(t, L(5) - 0.5, L(6) - 0.3, 1.2, 1.0)
    purple_glow = purple
    bridge = env(t, L(10) - 0.5, L(11) - 0.3, 1.2, 1.0)
    dusk = max(moon, purple * 0.6, bridge * 0.8)
    if dusk > 0:
        fr = fr * (1 - dusk * (1 - C(0.62, 0.6, 0.78) * np.clip(VIGN, 0.45, 1)))
    if purple > 0:
        fr += (C(200, 120, 200) - fr) * np.exp(-((yy - 900) / 520) ** 2)[..., None] * 0.45 * purple_glow * np.clip((1250 - yy) / 300, 0, 1)[..., None]
    if moon > 0:
        crescent = (MOON_D < 34) & (MOON_CUT >= 30)
        fr += (C(252, 246, 220) - fr) * (crescent * 0.95 + np.exp(-(MOON_D / 100) ** 2) * 0.25) * moon
    if bridge > 0:
        magpie_bridge(fr, t, bridge, L(10) - 0.3)
    # autumn wind (line 3), the start of autumn (lines 5-7) and the ending: leaves on the wind
    lv = max(env(t, L(2) - 0.5, L(3) - 0.3, 1.0, 1.0), 0.6 * env(t, L(4) - 0.5, L(7) - 0.3, 1.0, 1.0), env(t, L(13) - 0.5, DUR + 5, 1.5, 1))
    if lv > 0: leaves(fr, t, lv)
    # rain: the Ngâu rain (line 8), a light rain on the promise (line 10), the long Ngâu rain at the end (line 13)
    rn = max(env(t, L(7) - 0.5, L(8) - 0.3, 1.0, 1.0), 0.6 * env(t, L(9) - 0.5, L(10) - 0.3, 1.0, 1.0), env(t, L(12) - 0.5, L(13) + 1.5, 1.0, 1.5))
    if rn > 0:
        fr = fr * (1 - 0.15 * rn * C(1.0, 0.98, 0.9))
        rain(fr, t, rn)
    fr += (C(240, 232, 214) - fr) * BAND * 0.86
    fr = fr * SILK
    ink_text(fr, TITLE_M[0], env(t, *T_TITLE, 1.5, 1.2), V.INK)
    ink_text(fr, TITLE_M[1], env(t, T_TITLE[0] + 0.7, T_TITLE[1], 1.5, 1.2), V.INK2)
    ink_text(fr, TITLE_M[2], env(t, T_TITLE[0] + 1.2, T_TITLE[1], 1.5, 1.2), V.INK2)
    for i, ms in enumerate(ST_M):
        for j, (mv, me) in enumerate(ms):
            e = env(t, LN[i][j], SE[i], 1.3, 1.0)
            if e > 0:
                rise = int((1 - min(1, (t - LN[i][j]) / 1.3)) * 10)
                ink_text(fr, mv, e, V.INK, rise); ink_text(fr, me, e * 0.95, V.INK2, rise)
    for j, m in enumerate(V.END_M):
        ink_text(fr, m, env(t, T_END[0] + j * 0.6, T_END[1], 1.4, 1.2), V.INK if j != 1 else V.INK2)
    sa_ = max(env(t, *T_TITLE, 1.5, 1.2), env(t, T_END[0] + 1, T_END[1], 1.4, 1.2))
    if sa_ > 0:
        paste_rgba(fr, V.SEAL, 540, 675 if t < T_TITLE[1] + 2 else 720, sa_)
    g = min(1.0, t / 1.0, (DUR - t) / 1.2)
    return np.clip(fr * g, 0, 255).astype(np.uint8)

def render(a, b, path):
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "20", "-preset", "veryfast",
                          "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    for i in range(int(round(a * FPS)), int(round(b * FPS))):
        p.stdin.write(frame_at(i / FPS).tobytes())
    p.stdin.close()
    return p.wait()

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        for s in map(float, sys.argv[2:]):
            Image.fromarray(frame_at(s)).save(f"st_{s}.jpg", quality=88)
    elif sys.argv[1] == "dur":
        print(DUR)
    else:
        sys.exit(render(float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]))
