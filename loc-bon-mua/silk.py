"""'Lộc bốn mùa' - Hồ Đình Bắc. 9:16 for Facebook Reels, bilingual subtitles, built on Hà Hồ's own flower photos.

The photos are the family's own and are kept in ./photos (not committed):
  cuc-hoa-mi.jpg (daisies in a vase), cam-tu-cau.jpg (hydrangeas), cuc-cam.jpg (orange chrysanthemums), cay-thu.jpg (autumn tree)
Each line of the poem gets its own photo, with a slow zoom (Ken Burns) and effects that follow the words:
  spring daisies -> summer rain on the hydrangeas -> night falls on the chrysanthemums -> a four-photo collage of the seasons.

Usage: python3 silk.py stills 5 23 27 31 36 44 | python3 silk.py full START END out.mp4 | python3 silk.py dur
"""
import sys, os, math, json, subprocess, importlib.util
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

HERE = os.path.dirname(os.path.abspath(__file__))
PHOTOS = os.environ.get("PHOTO_DIR", os.path.join(HERE, "photos"))
_spec = importlib.util.spec_from_file_location("village", os.path.join(HERE, "..", "chi-bon-mua-troi", "silk.py"))
V = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(V)        # shared text / seal / silk helpers
W, H, FPS = V.W, V.H, V.FPS
C, env, ink_text, line_mask, paste_rgba = V.C, V.env, V.ink_text, V.line_mask, V.paste_rgba
xx, yy = V.xx, V.yy
rng = np.random.default_rng(5)

TITLE, TITLE_EN = "Lộc bốn mùa", "The Gifts of the Four Seasons"
LINES = [("Mắt em cười như hoa cỏ mùa xuân", "Your smiling eyes are spring's flowers in the grass"),
         ("Khi em khóc ngỡ mưa chan ngày hạ", "When you cry, it feels like summer rain pouring down"),
         ("Một thoáng dỗi hờn đêm nghiêng gối nhớ", "One moment's sulk, a night of pillows tilted with longing"),
         ("Lộc bốn mùa em có cả trong anh", "In me, you hold the gifts of all four seasons")]

TM = {"title": [0.5, 9.0], "lines": [[10 + 3.2 * j for j in range(4)]], "stanza_end": [26.0]}
TM["end"] = [26.4, 33.0]; TM["dur"] = 33.5
_tj = os.path.join(HERE, "timing.json")
if os.path.exists(_tj):
    TM.update(json.load(open(_tj)))
T_TITLE, T_END, DUR = tuple(TM["title"]), tuple(TM["end"]), TM["dur"]
LN = TM["lines"][0]; SE = TM["stanza_end"][0]

# ---- photos: crop to 9:16 around the subject (cutting out the balloon, chairs and street), pre-scaled for zooming ----
CROPS = {"cuc-hoa-mi": (300, 150, 1145, 1652), "cam-tu-cau": (150, 0, 1284, 2016),
         "cuc-cam": (700, 260, 1404, 1512), "cay-thu": (0, 300, 1134, 2016)}
ZOOM = 1.12
def load(name):
    im = Image.open(os.path.join(PHOTOS, name + ".jpg")).convert("RGB").crop(CROPS[name])
    im = ImageEnhance.Color(im).enhance(0.92)
    return im.resize((int(W * ZOOM), int(H * ZOOM)), Image.LANCZOS)
PH = {k: load(k) for k in CROPS}
def kenburns(name, u, direction=1):
    """u in 0..1 -> a slowly zooming and panning 1080x1920 view of the photo"""
    im = PH[name]; z = 1.0 + (ZOOM - 1.0) * (u if direction > 0 else 1 - u)
    w, h = im.width / z, im.height / z
    cx = im.width / 2 + (u - 0.5) * 30 * direction; cy = im.height / 2 - (u - 0.5) * 40
    cx = min(max(cx, w / 2), im.width - w / 2); cy = min(max(cy, h / 2), im.height - h / 2)   # keep the window inside the photo
    box = (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
    return np.asarray(im.resize((W, H), Image.BILINEAR, box=box)).astype(np.float32)

# shots: (photo, start, end, zoom direction)
SHOTS = [("cam-tu-cau", 0.0, 8.0, 1), ("cuc-cam", 7.0, 15.0, -1), ("cuc-hoa-mi", 14.0, LN[1] - 0.2, 1),
         ("cam-tu-cau", LN[1] - 1.2, LN[2] - 0.2, -1), ("cuc-cam", LN[2] - 1.2, LN[3] - 0.2, 1)]
FADE = 1.2
COLLAGE0 = LN[3] - 1.0                                  # the four seasons together
TILES = [("cuc-hoa-mi", 30, 790), ("cam-tu-cau", 555, 790), ("cuc-cam", 30, 1355), ("cay-thu", 555, 1355)]
TW, TH = 495, 540
def tile(name):
    im = Image.open(os.path.join(PHOTOS, name + ".jpg")).convert("RGB").crop(CROPS[name])
    r = TW / TH; w, h = im.size
    if w / h > r: im = im.crop(((w - h * r) / 2, 0, (w + h * r) / 2, h))
    else: im = im.crop((0, (h - w / r) / 2, w, (h + w / r) / 2))
    return np.asarray(im.resize((TW, TH), Image.LANCZOS)).astype(np.float32)
TILE_IM = {k: tile(k) for k, _, _ in TILES}
COLLAGE_BG = np.asarray(PH["cuc-hoa-mi"].resize((W, H)).filter(ImageFilter.GaussianBlur(30))).astype(np.float32) * 0.85 + C(240, 232, 214) * 0.15

RAIN = dict(x=rng.uniform(-200, W + 200, 240).astype(np.float32), y0=rng.uniform(0, H, 240).astype(np.float32),
            v=rng.uniform(900, 1300, 240).astype(np.float32), L=rng.uniform(26, 56, 240).astype(np.float32))
PETALS = [dict(x=rng.uniform(0, W), y0=rng.uniform(0, H), v=rng.uniform(40, 80), sw=rng.uniform(20, 50), ph=rng.uniform(0, 6.3),
               r=rng.uniform(4, 7), rot=rng.uniform(0, 360), spin=rng.uniform(-90, 90)) for _ in range(16)]
VIGN = (1 - 0.45 * (((xx - W / 2) / (W / 2)) ** 2 * 0.7 + ((yy - H * 0.6) / (H / 2)) ** 2 * 0.6))[..., None]

# ---- text: a soft paper band at the top keeps the words readable over busy photos ----
F_VN, F_EN = ImageFont.truetype(V.LORA, 50), ImageFont.truetype(V.LORA_I, 31)
LINE_M = [(line_mask(vn, F_VN, 250 + j * 138), line_mask(en, F_EN, 302 + j * 138)) for j, (vn, en) in enumerate(LINES)]
TITLE_M = [line_mask(TITLE, ImageFont.truetype(V.LORA_I, 120), 330), line_mask(TITLE_EN, ImageFont.truetype(V.LORA_I, 42), 440),
           line_mask("Thơ: Hồ Đình Bắc", ImageFont.truetype(V.LORA_I, 46), 515)]
band = np.clip(1 - np.abs(yy - 480) / 400, 0, 1) ** 0.35
BAND = np.asarray(Image.fromarray((band * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(50))).astype(np.float32)[..., None] / 255
SILK = 1 + (V.SILK - 1) * 0.5                                # a lighter silk weave over the photos

def frame_at(t):
    fr = np.zeros((H, W, 3), np.float32); wsum = np.zeros((H, W, 1), np.float32)
    acc = []
    for name, a, b, dr in SHOTS:
        e = env(t, a - 0.001, b + FADE, FADE if a > 0 else 0.001, FADE)
        if e > 0: acc.append((e, kenburns(name, np.clip((t - a) / (b + FADE - a), 0, 1), dr)))
    col = env(t, COLLAGE0, DUR + 5, 1.5, 1)
    if col > 0: acc.append((col, COLLAGE_BG.copy()))
    tot = sum(e for e, _ in acc) or 1.0
    for e, im in acc: fr += im * (e / tot)
    # summer rain over the hydrangeas ("mưa chan ngày hạ")
    rain = env(t, LN[1] - 0.6, LN[2] - 0.2, 1.0, 1.0)
    if rain > 0:
        im = V.Lm(); d = ImageDraw.Draw(im)
        ys = (RAIN["y0"] + RAIN["v"] * t) % (H + 100) - 50; xs = RAIN["x"] - 0.15 * ys
        for x, y, L in zip(xs, ys, RAIN["L"]):
            d.line([(x, y), (x + 0.15 * L, y - L)], fill=170, width=2)
        V.over(fr, C(230, 236, 244), V.A(im, 0.7) * 0.6 * rain)
        fr = fr * (1 - 0.12 * rain * C(1.0, 0.98, 0.9))
    # night falls on the chrysanthemums ("đêm nghiêng gối nhớ")
    night = env(t, LN[2] - 0.6, LN[3] - 0.4, 1.4, 1.2)
    if night > 0:
        fr = fr * (1 - night * (1 - C(0.55, 0.6, 0.85) * np.clip(VIGN, 0.4, 1)))
        fr += (C(250, 210, 150) - fr) * np.exp(-(((xx - 760) / 240) ** 2 + ((yy - 760) / 240) ** 2))[..., None] * 0.18 * night
    # the collage: all four seasons in one, tiles arriving one by one
    if col > 0:
        for k, (name, tx, ty) in enumerate(TILES):
            te = env(t, COLLAGE0 + 0.4 + 0.5 * k, DUR + 5, 0.9, 1) * col
            if te > 0:
                sub = fr[ty:ty + TH, tx:tx + TW]
                sub += (TILE_IM[name] - sub) * te
                fr[ty - 4:ty, tx - 4:tx + TW + 4] += (C(250, 246, 236) - fr[ty - 4:ty, tx - 4:tx + TW + 4]) * te
                fr[ty + TH:ty + TH + 4, tx - 4:tx + TW + 4] += (C(250, 246, 236) - fr[ty + TH:ty + TH + 4, tx - 4:tx + TW + 4]) * te
                fr[ty:ty + TH, tx - 4:tx] += (C(250, 246, 236) - fr[ty:ty + TH, tx - 4:tx]) * te
                fr[ty:ty + TH, tx + TW:tx + TW + 4] += (C(250, 246, 236) - fr[ty:ty + TH, tx + TW:tx + TW + 4]) * te
        for pt in PETALS:                                       # petals drifting over the collage
            y = (pt["y0"] + pt["v"] * t) % (H + 100) - 50; x = pt["x"] + pt["sw"] * math.sin(t * 1.1 + pt["ph"])
            r = pt["r"]
            im = Image.new("L", (int(r * 4), int(r * 4)), 0)
            ImageDraw.Draw(im).ellipse([r, r * 1.4, r * 3, r * 2.6], fill=255)
            m = np.asarray(im.rotate(pt["rot"] + pt["spin"] * t, resample=Image.BILINEAR)).astype(np.float32) / 255
            V.paste_mask(fr, m, x, y + m.shape[0] / 2, C(250, 248, 240), 0.85 * col)
    # paper band, silk weave, text
    fr += (C(240, 232, 214) - fr) * BAND * 0.86
    fr = fr * SILK
    ink_text(fr, TITLE_M[0], env(t, *T_TITLE, 1.5, 1.2), V.INK)
    ink_text(fr, TITLE_M[1], env(t, T_TITLE[0] + 0.7, T_TITLE[1], 1.5, 1.2), V.INK2)
    ink_text(fr, TITLE_M[2], env(t, T_TITLE[0] + 1.2, T_TITLE[1], 1.5, 1.2), V.INK2)
    for j, (mv, me) in enumerate(LINE_M):
        e = env(t, LN[j], SE, 1.3, 1.0)
        if e > 0:
            rise = int((1 - min(1, (t - LN[j]) / 1.3)) * 10)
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
