"""'Xa quê' - Hồ Đình Bắc. 9:16 for Facebook Reels, bilingual subtitles, built on Hà Hồ's own photos from where she lives, far from home.

The photos are the family's own and are kept in ./photos (not committed). Each line of the poem gets a photo,
with a slow zoom (Ken Burns), cross-fades, and effects drawn from the words: falling leaves on the autumn wind,
a thin moon, a purple dusk, the Ngâu rain on the pond, and a bridge of magpies (cầu Ô Thước) arching across the sky.

Usage: python3 silk.py stills 4 12 30 ... | python3 silk.py full START END out.mp4 | python3 silk.py dur
"""
import sys, os, math, json, subprocess, importlib.util
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

HERE = os.path.dirname(os.path.abspath(__file__))
PHOTOS = os.environ.get("PHOTO_DIR", os.path.join(HERE, "..", "photo-library"))
_spec = importlib.util.spec_from_file_location("village", os.path.join(HERE, "..", "chi-bon-mua-troi", "silk.py"))
V = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(V)        # shared text / seal / silk helpers
W, H, FPS = V.W, V.H, V.FPS
C, env, ink_text, line_mask, paste_rgba, over, Lm, A = V.C, V.env, V.ink_text, V.line_mask, V.paste_rgba, V.over, V.Lm, V.A
xx, yy = V.xx, V.yy
rng = np.random.default_rng(9)

TITLE, TITLE_EN = "Xa quê", "Far From Home"
# 12 lines in three stanzas. The pause dash in line 11 ("rồi-con") is kept, with even spacing.
STANZAS = [
    [("Ở trong này mặt trời chói chang hơn", "Here, the sun shines fiercer than back home"),
     ("Trăng cũng vậy chưa rằm trăng đã sáng", "The moon too is bright before it is even full"),
     ("Ngày nối ngày vàng một màu hoa nắng", "Day after day, all one golden colour of sunlight"),
     ("Bởi thế chăng nên cái rét không vào", "Perhaps that is why the cold never comes in")],
    [("Ai xa quê hiểu nỗi nhớ cồn cào", "Only those far from home know this gnawing longing"),
     ("Hoàng hôn tím ở nơi này cũng khác", "Even the purple dusk is different here"),
     ("Chiều đến chậm nhìn chân trời xa tắp", "Evening comes slowly; I gaze at the far horizon"),
     ("Không gợn mây màu tím cũng dịu hơn", "Not a ripple of cloud, the purple softer too")],
    [("Chẳng có thời gian để dỗi để hờn", "There is no time to sulk, no time to resent"),
     ("Xa xôi thế điểm hẹn nào ai chọn", "So far apart, who would choose such a meeting place?"),
     ("Con nước nhỏ xuống rồi - con nước lớn", "The water runs low, and then it runs high again"),
     ("Ngày lại ngày hò hẹn cứ mãi xa", "Day after day, our meeting drifts ever farther")],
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
# 9:16 crops as (x0, y0, width) in the 1512x2016 photo; cuts out a golf sign and a cart's shadow
CROP = {"co-lau-2": (189, 0, 1134), "troi-may-chim": (189, 0, 1134), "cay-vang-troi-xanh": (150, 0, 1134),
        "co-lau-1": (189, 0, 1134), "ngong-tren-co": (300, 0, 1134), "cay-cam-doi": (330, 0, 922),
        "duong-cay-thong": (378, 0, 1134), "cay-vang-cay-do": (300, 0, 1134), "vit-ngu-ven-ho": (0, 238, 1000),
        "duong-may-xam": (380, 0, 1134), "lieu-ho": (250, 0, 1134), "troi-may": (380, 0, 1134),
        "chim-bay-3": (189, 0, 1134), "chim-bay-2": (189, 0, 1134)}
ZOOM = 1.12
def load(name):
    im = Image.open(os.path.join(PHOTOS, name + ".jpg")).convert("RGB")
    x0, y0, w = CROP[name]; h = int(w * 16 / 9)
    im = ImageEnhance.Color(im.crop((x0, y0, x0 + w, y0 + h))).enhance(0.97)
    return im.resize((int(W * ZOOM), int(H * ZOOM)), Image.LANCZOS)
PH = {k: load(k) for k in CROP}
def kenburns(name, u, direction=1):
    im = PH[name]; z = 1.0 + (ZOOM - 1.0) * (u if direction > 0 else 1 - u)
    w, h = im.width / z, im.height / z
    cx = im.width / 2 + (u - 0.5) * 30 * direction; cy = im.height / 2 - (u - 0.5) * 40
    cx = min(max(cx, w / 2), im.width - w / 2); cy = min(max(cy, h / 2), im.height - h / 2)
    return np.asarray(im.resize((W, H), Image.BILINEAR, box=(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2))).astype(np.float32)

# one photo per line (the title card plays over the first two)
LINE_PHOTO = ["co-lau-2", "troi-may-chim", "cay-vang-troi-xanh", "co-lau-1",
              "ngong-tren-co", "cay-cam-doi", "duong-cay-thong", "cay-vang-cay-do",
              "vit-ngu-ven-ho", "chim-bay-2", "lieu-ho", "chim-bay-3"]
FADE = 1.0
SHOTS = [("cay-cam-doi", 0.0, FLAT[0] - 0.6, 1)]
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
TITLE_M = [line_mask(TITLE, ImageFont.truetype(V.LORA_I, 130), 330), line_mask(TITLE_EN, ImageFont.truetype(V.LORA_I, 44), 440),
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
    # line 1: a blazing sun; line 2: a bright moon before the full; line 3: golden light; line 6/8: purple dusk
    sun = env(t, L(0) - 0.5, L(1) - 0.3, 1.0, 1.0)
    if sun > 0:
        ds = np.sqrt((xx - 820) ** 2 + (yy - 820) ** 2)[..., None]
        fr += (C(255, 250, 230) - fr) * (np.exp(-(ds / 60) ** 2) * 0.95 + np.exp(-(ds / 320) ** 2) * 0.35) * sun
    moon = env(t, L(1) - 0.5, L(2) - 0.3, 1.2, 1.0)
    if moon > 0:
        fr = fr * (1 - moon * (1 - C(0.55, 0.58, 0.78) * np.clip(VIGN, 0.45, 1)))
        dm = np.sqrt((xx - 800) ** 2 + (yy - 900) ** 2)[..., None]
        fr += (C(252, 248, 228) - fr) * ((dm < 40) * 0.95 + np.exp(-(dm / 130) ** 2) * 0.35) * moon
    gold = env(t, L(2) - 0.5, L(4) - 0.3, 1.2, 1.0)
    if gold > 0:
        fr += (C(255, 214, 140) - fr) * np.exp(-(((xx - 900) / 600) ** 2 + ((yy - 700) / 700) ** 2))[..., None] * 0.22 * gold
    purple = max(env(t, L(5) - 0.5, L(6) - 0.3, 1.2, 1.0), 0.6 * env(t, L(7) - 0.5, L(8) - 0.3, 1.2, 1.0))
    if purple > 0:
        fr = fr * (1 - 0.25 * purple * C(0.2, 0.3, 0.05))
        fr += (C(200, 130, 205) - fr) * np.exp(-((yy - 900) / 520) ** 2)[..., None] * 0.4 * purple * np.clip((1300 - yy) / 300, 0, 1)[..., None]
    late = env(t, L(6) - 0.5, L(7) - 0.3, 1.2, 1.0)                       # slow, warm late-afternoon light
    if late > 0:
        fr = fr * (1 - 0.15 * late * C(0.0, 0.1, 0.3))
    # line 11: the water rising and falling, sparkles on the pond
    wv = env(t, L(10) - 0.5, L(11) - 0.3, 1.0, 1.0)
    if wv > 0:
        sp = Lm(); dsp = ImageDraw.Draw(sp)
        for k in range(60):
            ph = (t * 1.3 + k * 0.137) % 1.0
            x = (k * 137.5) % W; y = 1300 + (k * 61) % 600 + 6 * math.sin(t * 1.2 + k)
            r = 3 + 4 * math.sin(math.pi * ph)
            dsp.ellipse([x - r * 3, y - r * 0.4, x + r * 3, y + r * 0.4], fill=int(200 * math.sin(math.pi * ph)))
        over(fr, C(255, 252, 236), A(sp, 1.2) * 0.6 * wv)
    # line 12 and the end: a skein of geese flying away to the far horizon
    gs = 0.0   # the real birds in her photo fly away instead of drawn geese
    if gs > 0:
        u = (t - L(11) + 0.3) / max(1.0, DUR - L(11))
        m = Lm(); dg = ImageDraw.Draw(m)
        cx, cy = 200 + 700 * u, 1250 - 380 * u; sc = 1.6 - 1.1 * u
        for k in range(-4, 5):
            bx = cx - abs(k) * 46 * sc; by = cy + k * 30 * sc
            fl = 8 * sc * math.sin(t * 8 + k)
            dg.line([(bx - 16 * sc, by - fl), (bx, by), (bx + 16 * sc, by - fl)], fill=255, width=max(2, int(4 * sc)))
        over(fr, C(50, 46, 52), A(m, 0.6) * 0.9 * gs * min(1, (1 - u) * 5))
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
