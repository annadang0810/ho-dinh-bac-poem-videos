"""'Tiếng chim cu gáy' - Hồ Đình Bắc. 9:16 for Facebook Reels, bilingual subtitles.

A turtle dove born in a cage in the city, which has never seen the golden fields it should belong to,
and in the end slips its cage and flies away. Two places, cross-faded with the poem:
  - the countryside it never knew (the lifelike village scene from ../chi-bon-mua-troi, reused as a library)
  - the city: high-rise blocks, tangled power lines, and a bird cage hanging from a bracket

Usage:
  python3 silk.py stills 4 14 26 40 52 58      # preview frames -> st_<t>.jpg
  python3 silk.py full START END out.mp4       # render a time range (video only)
  python3 silk.py dur
timing.json (from the voice recording) overrides the default line timing, as in the other poems.
"""
import sys, os, math, json, subprocess, importlib.util
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
# the village scene and the shared helpers (text, silk texture, seal, compositing) come from Chỉ bốn mùa trôi
_spec = importlib.util.spec_from_file_location("village", os.path.join(HERE, "..", "chi-bon-mua-troi", "silk.py"))
V = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(V)
W, H, FPS = V.W, V.H, V.FPS
C, Lm, A, over, env = V.C, V.Lm, V.A, V.over, V.env
paste_rgba, paste_mask, ink_text, line_mask = V.paste_rgba, V.paste_mask, V.ink_text, V.line_mask
xx, yy = V.xx, V.yy
rng = np.random.default_rng(41)

TITLE_LINES, TITLE_EN = ("Tiếng chim", "cu gáy"), "The Call of the Turtle Dove"
# 16 lục bát lines in four stanzas. The pause dashes in lines 6 and 10 are kept, with even spacing.
STANZAS = [
    [("Bỏ đồng lúa chín tháng mười", "Leaving the ripe rice fields of the tenth month"),
     ("Bỏ con sông chảy thuyền trôi xuôi dòng", "Leaving the river where boats drift downstream"),
     ("Bỏ heo may lạc giữa đồng", "Leaving the autumn wind lost among the fields"),
     ("Bỏ đàn mây trăng trên không lững lờ", "Leaving the clouds and moon drifting in the sky")],
    [("Tiếng con chim gáy vu vơ", "A turtle dove coos to no one at all"),
     ("Giữa chiều đô thị - thẫn thờ rỉa lông", "In the city afternoon - listlessly preening"),
     ("Nở ra đã ở trong lồng", "Hatched already inside a cage"),
     ("Biết mùa lúa chín vàng đồng nơi đâu", "How would it know where rice ripens gold?")],
    [("Lớn lên quen với nhà lầu", "It grew up used to tall buildings"),
     ("Tầng cao phố hẹp – che mầu tự do", "High floors, narrow streets - hiding the colour of freedom"),
     ("Uống ăn đã có người lo", "Its food and water are all provided"),
     ("Sống trong cung cấm, chỉ cho riêng mình", "Living in a forbidden palace, kept for one alone")],
    [("Đâu còn thấy cảnh bình minh", "No more does it see the dawn"),
     ("Trải trên đồng rộng thắm tình quê hương", "Spread over wide fields, rich with love of home"),
     ("Cho dù được chủ quý thương", "However dearly its owner may love it"),
     ("Sổ lồng vẫn quyết tìm đường bay xa.", "Out of the cage, it is set on flying far away.")],
]
NS = len(STANZAS)

ST0, ST_LEN = 7.0, 12.0
TM = {"title": [0.5, 6.5], "lines": [[ST0 + s * ST_LEN + j * 2.4 for j in range(len(STANZAS[s]))] for s in range(NS)],
      "stanza_end": [ST0 + (s + 1) * ST_LEN - 0.4 for s in range(NS)]}
TM["end"] = [ST0 + NS * ST_LEN + 0.3, ST0 + NS * ST_LEN + 6.5]
TM["dur"] = TM["end"][1] + 0.5
_tj = os.path.join(HERE, "timing.json")
if os.path.exists(_tj):
    TM.update(json.load(open(_tj)))
T_TITLE, T_END, DUR = tuple(TM["title"]), tuple(TM["end"]), TM["dur"]
LN, SE = TM["lines"], TM["stanza_end"]
S_START = [ln[0] for ln in LN]

# ---------------- the city ----------------
def noise(gw, gh, blur): return V.noise_img(gw, gh, blur)
sky_u = np.clip(yy / 1250, 0, 1)[..., None]
CITY = C(150, 162, 190) + (C(236, 206, 176) - C(150, 162, 190)) * sky_u ** 0.9
cl = noise(10, 40, 18)
over(CITY, C(232, 222, 214), np.clip((cl - 0.55) * 3, 0, 1) * np.clip(1 - yy / 900, 0, 1)[..., None] * 0.5)
WINDOWS_LIT = np.zeros((H, W, 1), np.float32)       # window lights, brighter as night falls
def skyline(base_y, hmin, hmax, wmin, wmax, col, win_col, lit_p, fade):
    m = Lm(); d = ImageDraw.Draw(m); wl = Lm(); dw = ImageDraw.Draw(wl); wd = Lm(); dd = ImageDraw.Draw(wd)
    x = -20
    while x < W + 20:
        bw = rng.uniform(wmin, wmax); bh = rng.uniform(hmin, hmax)
        d.rectangle([x, base_y - bh, x + bw, base_y + 400], fill=255)
        if rng.random() < 0.3:                                   # rooftop water tank / antenna
            d.rectangle([x + bw * 0.3, base_y - bh - 14, x + bw * 0.5, base_y - bh], fill=255)
        for wy in np.arange(base_y - bh + 10, base_y + 200, 16):
            for wx in np.arange(x + 6, x + bw - 8, 12):
                (dw if rng.random() < lit_p else dd).rectangle([wx, wy, wx + 5, wy + 7], fill=255)
        x += bw + rng.uniform(-6, 10)
    M = A(m, 0.8)
    over(CITY, col * (0.92 + 0.12 * noise(80, 20, 1)), M)
    over(CITY, col * 0.8, A(wd, 0.4) * M * 0.6)
    over(CITY, C(232, 220, 196) * 0.95, A(wl, 0.4) * M * 0.35)
    global WINDOWS_LIT
    WINDOWS_LIT = np.maximum(WINDOWS_LIT, A(wl, 0.6) * M * fade)
    return M
skyline(1180, 160, 430, 50, 120, C(160, 166, 184), None, 0.35, 0.6)
fill_ = Lm(); ImageDraw.Draw(fill_).rectangle([0, 1180, W, H], fill=255)
over(CITY, C(112, 114, 132), A(fill_, 2))          # no sky showing between the lower blocks
skyline(1330, 120, 380, 70, 150, C(126, 128, 146), None, 0.4, 0.9)
# street at the bottom
st = Lm(); ImageDraw.Draw(st).rectangle([0, 1720, W, H], fill=255)
over(CITY, C(92, 90, 96) * (0.9 + 0.15 * noise(200, 40, 1)), A(st, 1))
# near building on the left, with a bracket for the cage
nb = Lm(); ImageDraw.Draw(nb).rectangle([-10, 640, 250, H], fill=255)
NB_M = A(nb, 1)
over(CITY, C(186, 168, 146) * (0.88 + 0.16 * V.fbm([(30, 80, 3, 1.0), (120, 300, 1, 0.4)])), NB_M)
nbw = Lm(); dnb = ImageDraw.Draw(nbw)
for wy in range(700, 1700, 130):
    for wx in (40, 150):
        dnb.rectangle([wx, wy, wx + 64, wy + 80], fill=255)
over(CITY, C(96, 100, 112), A(nbw, 0.6) * 0.9)
WINDOWS_LIT = np.maximum(WINDOWS_LIT, A(nbw, 0.6) * 0.8)
# near building on the right: balconies, air-conditioner units, potted plants
rb = Lm(); ImageDraw.Draw(rb).rectangle([860, 560, W + 10, H], fill=255)
over(CITY, C(204, 196, 182) * (0.9 + 0.14 * V.fbm([(30, 80, 3, 1.0)])), A(rb, 1))
bal = Lm(); dbal = ImageDraw.Draw(bal); ac = Lm(); dac = ImageDraw.Draw(ac); pl = Lm(); dpl = ImageDraw.Draw(pl)
for by in range(700, 1700, 150):
    dbal.rectangle([850, by + 60, W, by + 66], fill=255)
    for bx in range(856, W, 14):
        dbal.line([(bx, by + 66), (bx, by + 100)], fill=255, width=2)
    dbal.rectangle([850, by + 100, W, by + 106], fill=255)
    dac.rectangle([960, by + 18, 1010, by + 54], fill=255)
    for k in range(3):
        px = 880 + k * 26
        dpl.ellipse([px - 12, by + 36, px + 12, by + 62], fill=255)
over(CITY, C(110, 104, 100), A(bal, 0.6))
over(CITY, C(226, 226, 222), A(ac, 0.6)); over(CITY, C(150, 150, 146), A(ac, 0.6) * 0.3)
over(CITY, C(90, 130, 70), A(pl, 1.0))
# tangled power lines across the street
wires = Lm(); dwr = ImageDraw.Draw(wires)
for k in range(9):
    y0 = 1010 + k * 9 + rng.uniform(-6, 6); y1 = 1060 + k * 7 + rng.uniform(-8, 8); sag = rng.uniform(40, 90)
    pts = [(x, y0 + (y1 - y0) * (x - 250) / 610 + sag * math.sin(math.pi * (x - 250) / 610)) for x in range(250, 861, 10)]
    dwr.line(pts, fill=255, width=2)
over(CITY, C(40, 38, 40), A(wires, 0.5) * 0.85)
# the bracket and hook the cage hangs from
br = Lm(); dbr = ImageDraw.Draw(br)
dbr.line([(250, 880), (470, 880)], fill=255, width=7); dbr.line([(250, 930), (330, 880)], fill=255, width=4)
CAGE_X, CAGE_TOP = 470, 900
dbr.line([(CAGE_X, 880), (CAGE_X, CAGE_TOP)], fill=255, width=3)
over(CITY, C(60, 56, 52), A(br, 0.5))

# the cage (drawn as overlay so its door can open)
def make_cage(door_open):
    s_ = 3
    im = Image.new("RGBA", (170 * s_, 220 * s_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    bar = (150, 120, 70, 255)
    d.arc([10 * s_, 0, 160 * s_, 90 * s_], 180, 360, fill=bar, width=3 * s_)                     # dome
    for k in range(13):
        x = 12 * s_ + k * 12 * s_
        top = 45 * s_ - int(math.sqrt(max(0, (75 * s_) ** 2 - (x - 85 * s_) ** 2)) * 0.6)
        d.line([(x, max(top, 2)), (x, 200 * s_)], fill=bar, width=s_)
    for y in (45, 120, 200):
        d.line([(10 * s_, y * s_), (160 * s_, y * s_)], fill=bar, width=2 * s_)
    d.rectangle([4 * s_, 200 * s_, 166 * s_, 214 * s_], fill=(110, 80, 50, 255))                  # base tray
    d.ellipse([80 * s_, -6 * s_, 90 * s_, 4 * s_], outline=bar, width=2 * s_)                     # ring on top
    if not door_open:
        d.rectangle([62 * s_, 125 * s_, 108 * s_, 195 * s_], outline=bar, width=2 * s_)
    else:
        d.polygon([(62 * s_, 125 * s_), (40 * s_, 135 * s_), (40 * s_, 190 * s_), (62 * s_, 195 * s_)], outline=bar, width=2 * s_)
    return im.resize((255, 330), Image.LANCZOS)
CAGE_SHUT, CAGE_OPEN = make_cage(False), make_cage(True)
def make_dove(wings_up=None):
    """chim cu gáy: grey-brown, pinkish breast, black collar dotted with white; wings_up for flight frames"""
    s_ = 4
    im = Image.new("RGBA", (60 * s_, 40 * s_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(4 * s_, 22 * s_), (16 * s_, 18 * s_), (16 * s_, 26 * s_)], fill=(120, 106, 94, 255))       # tail
    d.ellipse([12 * s_, 14 * s_, 44 * s_, 32 * s_], fill=(156, 136, 120, 255))                               # body
    d.ellipse([28 * s_, 18 * s_, 46 * s_, 32 * s_], fill=(196, 160, 150, 255))                               # breast
    d.ellipse([38 * s_, 8 * s_, 52 * s_, 20 * s_], fill=(150, 142, 140, 255))                                # head
    d.polygon([(51 * s_, 13 * s_), (57 * s_, 14 * s_), (51 * s_, 16 * s_)], fill=(80, 70, 66, 255))         # beak
    d.ellipse([46 * s_, 11 * s_, 48 * s_, 13 * s_], fill=(30, 24, 22, 255))
    d.rectangle([37 * s_, 17 * s_, 44 * s_, 22 * s_], fill=(40, 36, 36, 255))                               # collar
    for k in range(4):
        d.ellipse([(38 + k * 1.6) * s_, 18 * s_, (39 + k * 1.6) * s_, 19 * s_], fill=(236, 236, 230, 255))
    if wings_up is None:
        d.ellipse([16 * s_, 16 * s_, 36 * s_, 26 * s_], fill=(132, 112, 96, 255))                           # folded wing
        d.line([(28 * s_, 32 * s_), (27 * s_, 38 * s_)], fill=(170, 90, 80, 255), width=s_)                 # legs
        d.line([(32 * s_, 32 * s_), (33 * s_, 38 * s_)], fill=(170, 90, 80, 255), width=s_)
    elif wings_up:
        d.polygon([(18 * s_, 18 * s_), (36 * s_, 18 * s_), (24 * s_, 0)], fill=(132, 112, 96, 255))
    else:
        d.polygon([(18 * s_, 26 * s_), (36 * s_, 26 * s_), (24 * s_, 40 * s_)], fill=(132, 112, 96, 255))
    return im.resize((60, 40), Image.LANCZOS)
DOVE, DOVE_UP, DOVE_DN = make_dove(None), make_dove(True), make_dove(False)
def sprite(im, sc, flip=False):
    im = im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im
    return im.resize((max(2, int(im.width * sc)), max(2, int(im.height * sc))), Image.LANCZOS)

# ---------------- the village it never knew ----------------
def village(t, dawn):
    fr = V.BASE.copy()
    over(fr, C(214, 172, 72), V.SPRING_FIELD * 0.55)                 # ripe rice of the tenth month
    over(fr, C(214, 160, 64), V.LEAF_GOLD * 0.9)
    glowc = C(250, 200, 150) if dawn else C(250, 214, 160)
    sy = 900 - (60 if dawn else 0)
    d = np.sqrt((xx - 560) ** 2 + (yy - sy) ** 2)[..., None]
    fr += (glowc - fr) * V.SUN_GLOW * 0.55 * V.SKYMASK
    fr += (C(242, 180, 120) - fr) * (d < 44) * 0.75 * V.SKYMASK
    # a boat drifting downstream ("thuyền trôi xuôi dòng")
    bx = -60 + (W + 120) * ((t * 0.02) % 1.0)
    paste_mask(fr, BOAT, bx, 1062 + 2 * math.sin(t * 1.4), C(84, 72, 62), 0.85)
    # the moon among drifting clouds ("đàn mây trăng")
    mo = env(t, LN[0][3] - 0.5, SE[0] + 1.0, 2.0, 2.0)
    if mo > 0:
        dm = np.sqrt((xx - 900) ** 2 + (yy - 780) ** 2)[..., None]
        fr += (C(250, 248, 236) - fr) * ((dm < 26) * 0.9 + np.exp(-(dm / 90) ** 2) * 0.3) * mo * V.SKYMASK
    off = int(t * 14) % W
    mm = np.zeros((H, W), np.float32); mm[860:1280] = V.MIST[:, off:off + W]
    fr += (C(240, 236, 226) - fr) * (mm * 0.4)[..., None]
    return fr * (C(1.03, 0.98, 0.92) if dawn else C(1.03, 1.0, 0.94))
def make_boat():
    s_ = 3
    hull = Image.new("L", (64 * s_, 24 * s_), 0); d = ImageDraw.Draw(hull)
    d.polygon([(2 * s_, 14 * s_), (62 * s_, 14 * s_), (54 * s_, 22 * s_), (10 * s_, 22 * s_)], fill=255)
    d.chord([(20 * s_, 4 * s_), (40 * s_, 24 * s_)], 180, 360, fill=255)
    d.line([(50 * s_, 14 * s_), (60 * s_, 2 * s_)], fill=255, width=s_)
    return np.asarray(hull.resize((64, 24), Image.LANCZOS)).astype(np.float32) / 255
BOAT = make_boat()
LEAVES = [dict(x=rng.uniform(0, W), y0=rng.uniform(0, H), v=rng.uniform(40, 80), sw=rng.uniform(20, 50), ph=rng.uniform(0, 6.3),
               r=rng.uniform(5, 9), c=C(*rng.choice([[214, 160, 60], [196, 120, 60], [226, 186, 90]])),
               rot=rng.uniform(0, 360), spin=rng.uniform(-200, 200)) for _ in range(12)]

# ---------------- text ----------------
F_VN, F_EN = ImageFont.truetype(V.LORA, 50), ImageFont.truetype(V.LORA_I, 31)
ST_M = []
for st_ in STANZAS:
    ms, y = [], 250
    for vn, en in st_:
        ms.append((line_mask(vn, F_VN, y), line_mask(en, F_EN, y + 52)))
        y += 138
    ST_M.append(ms)
F_T = ImageFont.truetype(V.LORA_I, 120)
TITLE_M = [line_mask(TITLE_LINES[0], F_T, 280) + line_mask(TITLE_LINES[1], F_T, 400),
           line_mask(TITLE_EN, ImageFont.truetype(V.LORA_I, 44), 505),
           line_mask("Thơ: Hồ Đình Bắc", ImageFont.truetype(V.LORA_I, 46), 575)]
END_M = V.END_M

# ---------------- timeline ----------------
FLY0 = LN[3][3] + 1.2                  # the door opens and the dove flies out
def city_amount(t):
    """0 = village, 1 = city"""
    k = [(0, 0), (S_START[1] - 1.0, 0), (S_START[1] + 1.5, 1), (LN[3][0] - 0.5, 1), (LN[3][0] + 1.5, 0),
         (LN[3][2] - 0.8, 0), (LN[3][2] + 0.8, 1), (FLY0 + 3.0, 1), (FLY0 + 5.5, 0), (DUR + 10, 0)]
    for (t0, a), (t1, b) in zip(k, k[1:]):
        if t0 <= t <= t1:
            f = (t - t0) / max(1e-6, t1 - t0); f = f * f * (3 - 2 * f)
            return a + (b - a) * f
    return 0.0
def city_night(t):
    return float(np.interp(t, [S_START[1], S_START[2], SE[2], LN[3][2], DUR], [0.2, 0.5, 1.0, 0.1, 0.0]))

def frame_at(t):
    ca = city_amount(t)
    vil = village(t, dawn=t > LN[3][0] - 1) if ca < 0.999 else None
    if ca > 0.001:
        n = city_night(t)
        cty = CITY.copy()
        cty += (C(240, 170, 130) - cty) * np.exp(-(((xx - 600) / 500) ** 2 + ((yy - 1150) / 260) ** 2))[..., None] * 0.35 * (1 - n)
        cty = cty * (1 - 0.45 * n * C(1.0, 0.98, 0.86))
        cty += (C(250, 214, 150) - cty) * WINDOWS_LIT * 0.85 * n
        # the cage and the dove
        opened = t > FLY0 - 0.6
        paste_rgba(cty, CAGE_OPEN if opened else CAGE_SHUT, CAGE_X, CAGE_TOP + 330)
        if t < FLY0:
            preen = math.sin(t * 2.2) > 0.6 and S_START[1] <= t < SE[1]
            dv = sprite(DOVE, 2.0, flip=preen)
            paste_rgba(cty, dv, CAGE_X + (8 if preen else 0), CAGE_TOP + 296)
        fr = cty if vil is None else vil + (cty - vil) * ca
    else:
        fr = vil
    # the dove flies: out of the cage, over the city, then on toward the fields
    if t >= FLY0:
        u = (t - FLY0) / max(1.0, DUR - FLY0 - 2)
        u = min(1.0, u)
        bx = CAGE_X - 40 + (980 - CAGE_X) * u + 60 * math.sin(u * 6)
        by = CAGE_TOP + 260 - 480 * u + 40 * math.sin(u * 9)
        sc = 2.0 - 1.5 * u
        flap = DOVE_UP if math.sin(t * 16) > 0 else DOVE_DN
        paste_rgba(fr, sprite(flap, sc), bx, by, min(1, (1 - u) * 4))
    # autumn wind in the fields ("heo may lạc giữa đồng")
    la = env(t, LN[0][2] - 0.5, SE[0] + 1.0, 1.5, 1.5) * (1 - ca)
    if la > 0:
        for lf in LEAVES:
            y = (lf["y0"] + lf["v"] * t) % (H + 100) - 50
            x = (lf["x"] + t * 220 + lf["sw"] * math.sin(t * 1.3 + lf["ph"])) % (W + 100) - 50
            r = lf["r"]
            im = Image.new("L", (int(r * 4), int(r * 4)), 0)
            ImageDraw.Draw(im).ellipse([r, r * 1.5, r * 3, r * 2.5], fill=255)
            m = np.asarray(im.rotate(lf["rot"] + lf["spin"] * t, resample=Image.BILINEAR)).astype(np.float32) / 255
            paste_mask(fr, m, x, y + m.shape[0] / 2, lf["c"], 0.85 * la)
    fr += (C(238, 230, 212) - fr) * V.PANEL * (0.24 + 0.16 * ca)
    fr = fr * V.SILK
    ink_text(fr, TITLE_M[0], env(t, *T_TITLE, 1.5, 1.2), V.INK)
    ink_text(fr, TITLE_M[1], env(t, T_TITLE[0] + 0.7, T_TITLE[1], 1.5, 1.2), V.INK2)
    ink_text(fr, TITLE_M[2], env(t, T_TITLE[0] + 1.2, T_TITLE[1], 1.5, 1.2), V.INK2)
    for i, ms in enumerate(ST_M):
        for j, (mv, me) in enumerate(ms):
            la_ = LN[i][j]
            e = env(t, la_, SE[i], 1.3, 1.0)
            if e > 0:
                rise = int((1 - min(1, (t - la_) / 1.3)) * 10)
                ink_text(fr, mv, e, V.INK, rise)
                ink_text(fr, me, e * 0.95, V.INK2, rise)
    for j, m in enumerate(END_M):
        ink_text(fr, m, env(t, T_END[0] + j * 0.6, T_END[1], 1.4, 1.2), V.INK if j != 1 else V.INK2)
    sa_ = max(env(t, *T_TITLE, 1.5, 1.2), env(t, T_END[0] + 1, T_END[1], 1.4, 1.2))
    if sa_ > 0:
        paste_rgba(fr, V.SEAL, 540, 720, sa_)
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
