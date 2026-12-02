"""'Tiếng chim cu gáy' - Hồ Đình Bắc. 9:16 for Facebook Reels, bilingual subtitles.

A turtle dove born in a cage in the city, which has never seen the golden fields it should belong to,
and in the end slips its cage and flies away. Two places, cross-faded with the poem:
  - the countryside it never knew: open golden rice fields, a dike road along a winding river (drawn here;
    ../chi-bon-mua-troi/silk.py is loaded only for the shared text, silk and seal helpers)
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

# ---------------- the countryside it never knew: open rice fields, a dike road, a winding river ----------------
# (a new landscape, different from the village used in the earlier poems)
fbm = V.fbm
HORIZON = 1010
sky_u = np.clip(yy / HORIZON, 0, 1)[..., None]
COUNTRY = C(170, 192, 214) + (C(244, 226, 190) - C(170, 192, 214)) * sky_u ** 1.1
clc = fbm([(5, 24, 30, 1.0), (12, 60, 10, 0.6)])
over(COUNTRY, C(250, 246, 236), np.clip((clc - 0.5) * 3, 0, 1) * np.clip(1 - yy / 900, 0, 1)[..., None] * 0.65)
CSKY = (yy < HORIZON).astype(np.float32)[..., None]
# faint far hills and the distant bamboo line of another village
far = Lm(); ImageDraw.Draw(far).polygon([(x, HORIZON - 40 - 30 * math.sin(x / 160) - 20 * math.sin(x / 57)) for x in range(-20, W + 40, 20)] + [(W + 40, H), (-20, H)], fill=255)
over(COUNTRY, C(176, 186, 190), A(far, 3) * 0.8)
tl = Lm(); dtl = ImageDraw.Draw(tl)
for _ in range(260):
    x = rng.uniform(-10, W + 10); h_ = rng.uniform(14, 34)
    dtl.ellipse([x - 12, HORIZON - h_, x + 12, HORIZON + 6], fill=255)
TL_M = A(tl, 1.5)
over(COUNTRY, C(120, 140, 108), TL_M * 0.85)
CSKY = CSKY * (1 - A(far, 3)) * (1 - TL_M)
# the river winding from the horizon down to the right foreground
riv_l, riv_r = [], []
for i in range(41):
    u = i / 40
    y = HORIZON + 4 + u * (H - HORIZON)
    cx = 600 + 230 * math.sin(u * 3.6 + 0.5) * (0.35 + 0.8 * u) + 200 * u ** 2
    w2 = 8 + 210 * u ** 1.7
    riv_l.append((cx - w2, y)); riv_r.append((cx + w2, y))
rv = Lm(); ImageDraw.Draw(rv).polygon(riv_l + riv_r[::-1], fill=255)
RIVER_C = A(rv, 2)
# fields: golden rice in plots, with bunds converging to the horizon
fld = Lm(); ImageDraw.Draw(fld).rectangle([0, HORIZON, W, H], fill=255)
FIELD_M = A(fld, 2) * (1 - RIVER_C)
rows = [HORIZON + 6]
while rows[-1] < H: rows.append(rows[-1] + 10 * 1.38 ** len(rows))
row = np.searchsorted(np.array(rows), yy)
colp = np.floor((xx - 540) / np.maximum(yy - (HORIZON - 80), 1) * 1.4 + 50 + rng.uniform(0, 1, len(rows) + 2)[row]).astype(np.int32)
hh = (row * 7919 + colp * 104729) % 97 / 97.0
gold = C(214, 176, 74) + (C(196, 162, 70) - C(214, 176, 74)) * hh[..., None] + (C(170, 160, 72) - C(214, 176, 74)) * (hh > 0.85)[..., None]
rice_tex = 0.86 + 0.22 * fbm([(300, 30, 0.6, 1.0), (60, 20, 2, 0.6)])
haze = np.clip(1 - (yy - HORIZON) / 500, 0, 1)[..., None]
gold = gold * rice_tex
gold = gold + (C(230, 214, 176) - gold) * haze * 0.5
over(COUNTRY, gold, FIELD_M)
bd = (((colp != np.roll(colp, 1, axis=1)) & (row == np.roll(row, 1, axis=1))) | (row != np.roll(row, 1, axis=0))).astype(np.uint8) * 255
over(COUNTRY, C(150, 140, 84), A(Image.fromarray(bd).filter(ImageFilter.MaxFilter(3)), 0.8) * FIELD_M * 0.45)
# river water with reflections of the sky, and banks
src = COUNTRY[HORIZON - 300:HORIZON][::-1]
refl = np.zeros_like(COUNTRY); n_ = min(H - HORIZON, 300)
refl[HORIZON:HORIZON + n_] = np.asarray(Image.fromarray(np.clip(src[:n_], 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(4))).astype(np.float32)
refl[HORIZON + n_:] = C(196, 206, 214)
over(COUNTRY, refl * 0.9 + C(170, 180, 186) * 0.1, RIVER_C)
for k in range(40):
    i0 = int(rng.uniform(2, 38)); u = i0 / 40
    y = riv_l[i0][1]; xl, xr = riv_l[i0][0], riv_r[i0][0]
    x0 = rng.uniform(xl, xr); L = (xr - xl) * rng.uniform(0.1, 0.3)
    im = Lm(); ImageDraw.Draw(im).line([(x0, y), (x0 + L, y)], fill=255, width=1 + int(u * 2))
    over(COUNTRY, C(240, 240, 236) if k % 2 else C(140, 146, 150), A(im, 0.6) * RIVER_C * 0.5)
bank = Lm(); dbk = ImageDraw.Draw(bank)
dbk.line(riv_l, fill=255, width=5); dbk.line(riv_r, fill=255, width=5)
over(COUNTRY, C(120, 130, 80), A(bank, 2) * 0.7)
# the dike (đê) along the river's left bank, a grassy embankment with a dirt track on top
dk_top, dk_bot, track = [], [], []
for i in range(41):
    u = i / 40
    x, y = riv_l[i]
    off = 16 + 50 * u
    dk_top.append((x - off, y - 4 - 22 * u)); dk_bot.append((x - off - 26 - 80 * u, y + 8 + 14 * u))
    track.append((x - off - 6 - 26 * u, y - 3 - 18 * u))
dk = Lm(); ImageDraw.Draw(dk).polygon(dk_top + dk_bot[::-1], fill=255)
DIKE_M = A(dk, 1.5)
over(COUNTRY, C(140, 150, 92) * (0.85 + 0.25 * fbm([(80, 120, 2, 1.0)])), DIKE_M * 0.85)
trk = Lm(); ImageDraw.Draw(trk).line(track, fill=255, width=4)
over(COUNTRY, C(206, 186, 146), A(trk, 2) * 0.85)
# a lone tree on the dike, and tiny harvesters in nón lá bent over the rice
tx, ty = dk_top[22][0] - 40, dk_top[22][1] - 4
tr = Lm(); dtr = ImageDraw.Draw(tr); dtr.line([(tx, ty), (tx + 4, ty - 70)], fill=255, width=8)
over(COUNTRY, C(84, 70, 58), A(tr, 1))
cn = Lm(); dcn = ImageDraw.Draw(cn)
for _ in range(60):
    a_ = rng.uniform(0, 6.28); r_ = math.sqrt(rng.random()) * 60
    x, y = tx + 4 + r_ * math.cos(a_), ty - 100 + r_ * 0.6 * math.sin(a_)
    rr = rng.uniform(10, 18); dcn.ellipse([x - rr, y - rr * 0.8, x + rr, y + rr * 0.8], fill=255)
over(COUNTRY, C(74, 104, 62) * (0.85 + 0.3 * V.noise_img(200, 300, 0.8)), A(cn, 1.5))
for (hx, hy, s_) in [(170, 1240, 1.0), (240, 1262, 1.05), (330, 1250, 1.0), (760, 1150, 0.7)]:
    hm = Lm(); dh = ImageDraw.Draw(hm)
    dh.polygon([(hx - 9 * s_, hy), (hx + 12 * s_, hy - 6 * s_), (hx + 10 * s_, hy + 10 * s_), (hx - 7 * s_, hy + 12 * s_)], fill=255)
    over(COUNTRY, C(110, 80, 64), A(hm, 0.6))
    nm = Lm(); ImageDraw.Draw(nm).polygon([(hx + 14 * s_, hy - 16 * s_), (hx + 2 * s_, hy - 4 * s_), (hx + 26 * s_, hy - 4 * s_)], fill=255)
    over(COUNTRY, C(232, 216, 170), A(nm, 0.6))
# rice heads drooping in the foreground
FRONT_RICE = []
for _ in range(140):
    x = rng.uniform(-20, W + 20)
    if riv_l[40][0] - 40 < x < riv_r[40][0] + 40: continue
    FRONT_RICE.append((x, rng.uniform(1780, 1960), rng.uniform(90, 200), rng.uniform(0, 6.3), rng.uniform(-1, 1)))
def front_rice(fr, t, wind):
    m = Lm(); d = ImageDraw.Draw(m); hm = Lm(); dh = ImageDraw.Draw(hm)
    for (x, yb, h_, ph, lean) in FRONT_RICE:
        sway = 10 * wind * math.sin(t * 1.6 + ph) + 14 * lean
        tip = (x + sway, yb - h_)
        d.line([(x, yb), ((x + tip[0]) / 2 + sway * 0.3, yb - h_ * 0.55), tip], fill=255, width=2)
        for k in range(6):                                          # drooping head of grain
            gx = tip[0] + (k + 1) * 4 * (1 if lean >= 0 else -1); gy = tip[1] + k * 5
            dh.ellipse([gx - 3, gy - 4, gx + 3, gy + 4], fill=255)
    over(fr, C(150, 150, 70), A(m, 0.8))
    over(fr, C(214, 176, 70), A(hm, 0.8))
def make_boat():
    s_ = 3
    hull = Image.new("L", (64 * s_, 24 * s_), 0); d = ImageDraw.Draw(hull)
    d.polygon([(2 * s_, 14 * s_), (62 * s_, 14 * s_), (54 * s_, 22 * s_), (10 * s_, 22 * s_)], fill=255)
    d.chord([(20 * s_, 4 * s_), (40 * s_, 24 * s_)], 180, 360, fill=255)
    d.line([(50 * s_, 14 * s_), (60 * s_, 2 * s_)], fill=255, width=s_)
    return np.asarray(hull.resize((64, 24), Image.LANCZOS)).astype(np.float32) / 255
BOAT = make_boat()
STORKS = [dict(x0=rng.uniform(-300, -40), y0=rng.uniform(820, 940), ph=rng.uniform(0, 6.3), sp=rng.uniform(70, 95)) for _ in range(7)]
CSUN = np.exp(-(((xx - 420) / 320) ** 2 + ((yy - (HORIZON - 30)) / 200) ** 2))[..., None]
LEAVES = [dict(x=rng.uniform(0, W), y0=rng.uniform(0, H), v=rng.uniform(40, 80), sw=rng.uniform(20, 50), ph=rng.uniform(0, 6.3),
               r=rng.uniform(5, 9), c=C(*rng.choice([[214, 160, 60], [196, 120, 60], [226, 186, 90]])),
               rot=rng.uniform(0, 360), spin=rng.uniform(-200, 200)) for _ in range(12)]

def village(t, dawn):
    fr = COUNTRY.copy()
    glowc = C(252, 196, 150) if dawn else C(252, 220, 166)
    d = np.sqrt((xx - 420) ** 2 + (yy - (HORIZON - (26 if dawn else 120))) ** 2)[..., None]
    fr += (glowc - fr) * CSUN * (0.7 if dawn else 0.5) * CSKY
    fr += (C(246, 176, 116) - fr) * (d < 40) * 0.8 * CSKY
    fr += (glowc - fr) * RIVER_C * np.exp(-((xx - 560) / 200) ** 2)[..., None] * 0.25
    # a boat drifting downstream on the river ("thuyền trôi xuôi dòng")
    u = (t * 0.012 + 0.15) % 1.0
    i0 = min(int(u * 38) + 1, 39)
    bx = (riv_l[i0][0] + riv_r[i0][0]) / 2; by = riv_l[i0][1]
    sc = 0.5 + 1.6 * (by - HORIZON) / (H - HORIZON)
    b = np.asarray(Image.fromarray((BOAT * 255).astype(np.uint8)).resize((max(2, int(64 * sc)), max(2, int(24 * sc))), Image.LANCZOS)).astype(np.float32) / 255
    paste_mask(fr, b, bx, by + 6 * sc, C(84, 72, 62), 0.85)
    # storks crossing the fields in the first stanza
    sa = env(t, LN[0][0] - 0.5, SE[0] + 2, 1.0, 1.5)
    if sa > 0:
        m = Lm(); dm = ImageDraw.Draw(m)
        for s_ in STORKS:
            x = s_["x0"] + s_["sp"] * (t - LN[0][0] + 0.5) * 2.4
            y = s_["y0"] - 8 * math.sin(t * 2 + s_["ph"])
            fl = 8 * math.sin(t * 7 + s_["ph"])
            dm.line([(x - 14, y - fl), (x, y), (x + 14, y - fl)], fill=255, width=3)
        over(fr, C(246, 246, 240), A(m, 0.6) * sa)
    # the moon among drifting clouds ("đàn mây trăng")
    mo = env(t, LN[0][3] - 0.5, SE[0] + 1.0, 2.0, 2.0)
    if mo > 0:
        dm_ = np.sqrt((xx - 860) ** 2 + (yy - 760) ** 2)[..., None]
        fr += (C(250, 248, 236) - fr) * ((dm_ < 26) * 0.9 + np.exp(-(dm_ / 90) ** 2) * 0.3) * mo * CSKY
    off = int(t * 14) % W
    mm = np.zeros((H, W), np.float32); mm[860:1280] = V.MIST[:, off:off + W]
    fr += (C(244, 238, 226) - fr) * (mm * 0.3)[..., None]
    front_rice(fr, t, 1.0 if not dawn else 0.4)
    return fr * (C(1.03, 0.97, 0.94) if dawn else C(1.02, 1.0, 0.95))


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
