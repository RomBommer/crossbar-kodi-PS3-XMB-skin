#!/usr/bin/env python3
"""Procedural asset generator for the CrossBar Kodi skin.

All artwork and sounds are generated from scratch with PIL and numpy.
No third-party or trademarked assets are used. Usage:

    python3 make_assets.py [skin_dir]

skin_dir defaults to ../skin.crossbar relative to this script.
"""
import os
import sys
import math
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
SKIN = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(HERE, "..", "skin.crossbar")
MEDIA = os.path.join(SKIN, "media", "crossbar")
SOUNDS = os.path.join(os.path.dirname(SKIN), "resource.uisounds.crossbar", "resources")
W, H = 1920, 1080


def ensure(path):
    os.makedirs(path, exist_ok=True)
    return path


# ---------------------------------------------------------------- backgrounds
# (top-left color, bottom-right color) per month; muted, classic monthly feel
MONTHS = [
    ((228, 232, 238), (150, 160, 175)),  # 01 silver-white
    ((236, 206, 110), (166, 126, 50)),   # 02 gold-yellow
    ((176, 220, 140), (70, 130, 80)),    # 03 light green
    ((240, 176, 202), (160, 84, 120)),   # 04 pink
    ((120, 196, 120), (30, 100, 62)),    # 05 green
    ((170, 130, 210), (70, 44, 124)),    # 06 purple
    ((110, 214, 214), (20, 108, 130)),   # 07 teal/cyan
    ((110, 160, 232), (24, 56, 140)),    # 08 blue
    ((156, 118, 224), (50, 28, 118)),    # 09 purple-violet
    ((236, 184, 84), (150, 84, 20)),     # 10 gold/amber
    ((196, 130, 84), (92, 44, 20)),      # 11 brown/orange
    ((226, 96, 88), (110, 20, 34)),      # 12 red
]


def make_background(c0, c1):
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    # mostly vertical with a diagonal lean
    t = 0.80 * (y / H) + 0.20 * (x / W)
    t = np.clip(t, 0, 1)[..., None]
    t = t * t * (3 - 2 * t) * 0.35 + t * 0.65  # gentle ease
    a = np.array(c0, np.float32)
    b = np.array(c1, np.float32)
    img = a + (b - a) * t
    # desaturate slightly toward grey for a subtle look
    grey = img.mean(axis=2, keepdims=True)
    img = img * 0.85 + grey * 0.15
    # radial vignette
    r = np.sqrt(((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2)[..., None]
    vig = 1.0 - 0.28 * np.clip(r - 0.35, 0, None) ** 1.5
    img = img * vig
    # tiny dither noise to avoid banding
    rng = np.random.default_rng(7)
    img += rng.normal(0, 0.8, img.shape).astype(np.float32)
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGB")


def make_backgrounds():
    d = ensure(os.path.join(MEDIA, "bg"))
    for i, (c0, c1) in enumerate(MONTHS, 1):
        make_background(c0, c1).save(os.path.join(d, "month%02d.jpg" % i), quality=90, optimize=True)
    night = Image.new("RGBA", (W, H), (0, 0, 0, int(round(255 * 0.45))))
    night.save(os.path.join(d, "night.png"), optimize=True)


# ---------------------------------------------------------------------- waves
PERIOD = 1920
WW = 3840


def smoothstep_edge(d, soft):
    """1 inside (d>0), 0 outside, soft transition of width ~soft."""
    return 1.0 / (1.0 + np.exp(-d / soft))


def make_wave(seed, center, harmonics, thick0, thick_mod, alpha, line_alpha, soft):
    x = (np.arange(WW) % PERIOD).astype(np.float64)
    k = 2 * np.pi / PERIOD
    top = np.full(WW, center, np.float64)
    for n, amp, ph in harmonics:  # n integer -> period divides 1920
        top += amp * np.sin(n * k * x + ph)
    thick = thick0 + thick_mod[0] * np.sin(int(thick_mod[1]) * k * x + thick_mod[2])
    bot = top + thick
    y = np.arange(H, dtype=np.float32)[:, None]
    topc, botc = top[None, :], bot[None, :]
    inside = smoothstep_edge(y - topc, soft) * smoothstep_edge(botc - y, soft)
    # brighter toward the crest, fading down the ribbon
    depth = np.clip((y - topc) / np.maximum(botc - topc, 1), 0, 1)
    body = inside * (1.0 - 0.7 * depth) * alpha
    line = np.exp(-((y - topc) ** 2) / (2 * 2.2 ** 2)) * line_alpha
    glow = np.exp(-((y - topc) ** 2) / (2 * 14.0 ** 2)) * line_alpha * 0.25
    a = np.clip(body + line + glow, 0, 0.35)
    a8 = np.round(a * 255).astype(np.uint8)
    # seamless check
    assert np.array_equal(a8[:, :PERIOD], a8[:, PERIOD:]), "wave not tileable"
    rgba = np.empty((H, WW, 4), np.uint8)
    rgba[..., :3] = 255
    rgba[..., 3] = a8
    return Image.fromarray(rgba, "RGBA")


def make_waves():
    d = ensure(os.path.join(MEDIA, "wave"))
    specs = [
        dict(center=600, harmonics=[(1, 55, 0.3), (2, 28, 1.7), (3, 10, 4.0)],
             thick0=120, thick_mod=(40, 1, 2.0), alpha=0.16, line_alpha=0.34, soft=22),
        dict(center=640, harmonics=[(1, 42, 2.4), (2, 34, 0.4), (4, 9, 3.1)],
             thick0=90, thick_mod=(30, 2, 0.5), alpha=0.12, line_alpha=0.28, soft=18),
        dict(center=580, harmonics=[(1, 68, 4.4), (3, 16, 1.0), (5, 6, 2.2)],
             thick0=150, thick_mod=(50, 1, 5.0), alpha=0.10, line_alpha=0.24, soft=28),
    ]
    for i, s in enumerate(specs, 1):
        im = make_wave(i, **s)
        p = os.path.join(d, "wave%d.png" % i)
        im.save(p, optimize=True)
        assert os.path.getsize(p) < 1.5 * 1024 * 1024, "%s too big" % p


# ---------------------------------------------------------------------- icons
S = 4
N = 256 * S  # 1024 working canvas
LW = 15 * S  # line width
WHITE = (255, 255, 255, 255)


def new():
    im = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def P(v):
    return v * S


def line(d, pts, w=LW):
    pts = [(P(a), P(b)) for a, b in pts]
    d.line(pts, fill=WHITE, width=w, joint="curve")
    for p in (pts[0], pts[-1]):
        d.ellipse([p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2], fill=WHITE)


def rrect(d, box, r, w=LW, fill=False):
    b = [P(v) for v in box]
    if fill:
        d.rounded_rectangle(b, radius=P(r), fill=WHITE)
    else:
        d.rounded_rectangle(b, radius=P(r), outline=WHITE, width=w)


def circle(d, c, r, w=LW, fill=False):
    cx, cy, r = P(c[0]), P(c[1]), P(r)
    if fill:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=WHITE)
    else:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=WHITE, width=w)


def poly(d, pts, fill=True, w=LW):
    pts = [(P(a), P(b)) for a, b in pts]
    if fill:
        d.polygon(pts, fill=WHITE)
    else:
        line_pts = pts + [pts[0]]
        d.line(line_pts, fill=WHITE, width=w, joint="curve")


def arc(d, c, r, a0, a1, w=LW):
    cx, cy, rr = P(c[0]), P(c[1]), P(r)
    d.arc([cx - rr, cy - rr, cx + rr, cy + rr], a0, a1, fill=WHITE, width=w)
    for a in (a0, a1):
        x = cx + (rr - w / 2) * math.cos(math.radians(a))
        y = cy + (rr - w / 2) * math.sin(math.radians(a))
        d.ellipse([x - w / 2, y - w / 2, x + w / 2, y + w / 2], fill=WHITE)


def erase(im, drawfn):
    """Cut shapes out of the icon (draw with transparent)."""
    m = Image.new("L", im.size, 0)
    drawfn(ImageDraw.Draw(m))
    a = im.getchannel("A")
    a = Image.fromarray(np.clip(np.array(a, np.int16) - np.array(m, np.int16), 0, 255).astype(np.uint8))
    im.putalpha(a)


def finish(im, name):
    out = im.resize((256, 256), Image.LANCZOS)
    out.save(os.path.join(ensure(os.path.join(MEDIA, "icons")), name + ".png"), optimize=True)


def ic_settings():
    im, d = new()
    cx = cy = 128
    n = 8
    pts = []
    ro, ri = 100, 78
    for i in range(n):
        a = 2 * math.pi * i / n
        hw = math.radians(11)
        for da, r in ((-hw * 1.6, ri), (-hw, ro), (hw, ro), (hw * 1.6, ri)):
            pts.append((cx + r * math.cos(a + da), cy + r * math.sin(a + da)))
    poly(d, pts, fill=True)
    circle(d, (cx, cy), 80, fill=True)
    erase(im, lambda m: m.ellipse([P(cx - 36), P(cy - 36), P(cx + 36), P(cy + 36)], fill=255))
    finish(im, "settings")


def ic_users():
    im, d = new()
    circle(d, (128, 84), 38, fill=True)
    d.pieslice([P(48), P(138), P(208), P(298)], 180, 360, fill=WHITE)
    im2 = im.crop((0, 0, N, P(228)))
    im = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    im.paste(im2, (0, 0))
    finish(im, "users")


def ic_photo():
    im, d = new()
    rrect(d, (28, 74, 228, 206), 22, fill=True)
    poly(d, [(90, 74), (102, 48), (154, 48), (166, 74)], fill=True)
    erase(im, lambda m: m.ellipse([P(128 - 46), P(140 - 46), P(128 + 46), P(140 + 46)], fill=255))
    d = ImageDraw.Draw(im)
    circle(d, (128, 140), 28, fill=True)
    finish(im, "photo")


def ic_music():
    im, d = new()
    # two beamed notes
    d.ellipse([P(38), P(160), P(94), P(204)], fill=WHITE)
    d.ellipse([P(138), P(144), P(194), P(188)], fill=WHITE)
    d.rectangle([P(80), P(60), P(80 + 15), P(184)], fill=WHITE)
    d.rectangle([P(180), P(44), P(180 + 15), P(168)], fill=WHITE)
    poly(d, [(80, 48), (195, 24), (195, 70), (80, 94)], fill=True)
    finish(im, "music")


def ic_video():
    im, d = new()
    rrect(d, (36, 36, 220, 220), 16)
    # side perforations
    for i in range(4):
        y = 52 + i * 42
        rrect(d, (48, y, 68, y + 22), 5, fill=True)
        rrect(d, (188, y, 208, y + 22), 5, fill=True)
    line(d, [(84, 36), (84, 220)], LW * 3 // 4)
    line(d, [(172, 36), (172, 220)], LW * 3 // 4)
    line(d, [(84, 128), (172, 128)], LW * 3 // 4)
    finish(im, "video")


def tv_body(d, shift_up=0):
    rrect(d, (24, 52, 232, 188), 24)
    line(d, [(86, 216), (170, 216)])
    line(d, [(128, 188), (128, 216)], LW * 3 // 4)


def ic_tv():
    im, d = new()
    tv_body(d)
    finish(im, "tv")


def ic_hdmi():
    im, d = new()
    # plug housing with chamfered bottom corners
    poly(d, [(36, 62), (220, 62), (220, 130), (192, 168), (64, 168), (36, 130)], fill=False)
    # inner contact bar
    line(d, [(78, 110), (178, 110)], LW * 2 // 3)
    # cable
    line(d, [(100, 168), (100, 204)], LW)
    line(d, [(156, 168), (156, 204)], LW)
    line(d, [(100, 204), (156, 204)], LW)
    finish(im, "hdmi")


def ic_apps():
    im, d = new()
    for r in range(2):
        for c in range(2):
            x, y = 36 + c * 98, 36 + r * 98
            rrect(d, (x, y, x + 84, y + 84), 20, fill=True)
    finish(im, "apps")


def ic_store():
    im, d = new()
    poly(d, [(48, 92), (208, 92), (220, 216), (36, 216)], fill=True)
    # handle
    arc(d, (128, 92), 44, 180, 360)
    erase(im, lambda m: None)
    finish(im, "store")


def ic_addons():
    im, d = new()
    # open box: body + two flaps
    poly(d, [(36, 96), (220, 96), (206, 216), (50, 216)], fill=False)
    line(d, [(36, 96), (14, 56)])
    line(d, [(220, 96), (242, 56)])
    line(d, [(14, 56), (66, 56)])
    line(d, [(242, 56), (190, 56)])
    line(d, [(100, 130), (156, 130)])
    finish(im, "addons")


def ic_games():
    im, d = new()
    # body: wide rounded shape
    d.rounded_rectangle([P(20), P(78), P(236), P(176)], radius=P(46), fill=WHITE)
    # grips
    d.ellipse([P(26), P(110), P(100), P(214)], fill=WHITE)
    d.ellipse([P(156), P(110), P(230), P(214)], fill=WHITE)

    def cut(m):
        m.rectangle([P(66), P(112), P(104), P(128)], fill=255)
        m.rectangle([P(77), P(101), P(93), P(139)], fill=255)
        m.ellipse([P(160), P(100), P(180), P(120)], fill=255)
        m.ellipse([P(184), P(124), P(204), P(144)], fill=255)
    erase(im, cut)
    finish(im, "games")


def ic_network():
    im, d = new()
    circle(d, (128, 128), 98)
    line(d, [(30, 128), (226, 128)], LW * 3 // 4)
    d.ellipse([P(128 - 46), P(30), P(128 + 46), P(226)], outline=WHITE, width=LW * 3 // 4)
    line(d, [(128, 30), (128, 226)], LW * 3 // 4)
    finish(im, "network")


def ic_power():
    im, d = new()
    arc(d, (128, 138), 84, -60, 240)
    line(d, [(128, 30), (128, 128)], LW + S * 2)
    finish(im, "power")


def ic_folder():
    im, d = new()
    poly(d, [(28, 70), (28, 54), (96, 54), (116, 78), (228, 78), (228, 204), (28, 204)], fill=False)
    line(d, [(28, 100), (228, 100)], LW * 2 // 3)
    finish(im, "folder")


def star_pts(cx, cy, ro, ri, n=5):
    pts = []
    for i in range(n * 2):
        a = -math.pi / 2 + i * math.pi / n
        r = ro if i % 2 == 0 else ri
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def ic_favourites():
    im, d = new()
    poly(d, star_pts(128, 134, 108, 46), fill=False, w=LW)
    finish(im, "favourites")


def ic_search():
    im, d = new()
    circle(d, (106, 106), 64)
    line(d, [(154, 154), (216, 216)], LW + S * 4)
    finish(im, "search")


def ic_movies():
    im, d = new()
    # clapper board: body + hinged striped top
    rrect(d, (30, 104, 226, 214), 14)
    poly(d, [(24, 54), (232, 28), (240, 76), (32, 102)], fill=False)
    for x in (72, 120, 168):
        line(d, [(x, 100), (x + 28, 40)], LW * 2 // 3)
    finish(im, "movies")


def ic_tvshows():
    im, d = new()
    tv_body(d)
    poly(d, [(104, 88), (104, 152), (160, 120)], fill=True)
    finish(im, "tvshows")


def ic_livetv():
    im, d = new()
    # antenna: mast with signal arcs either side
    circle(d, (128, 92), 14, fill=True)
    line(d, [(128, 106), (128, 224)], LW)
    line(d, [(84, 224), (172, 224)], LW)
    for r in (44, 76):
        arc(d, (128, 92), r, 140, 220, LW * 3 // 4)
        arc(d, (128, 92), r, -40, 40, LW * 3 // 4)
    finish(im, "livetv")


ICONS = [ic_settings, ic_users, ic_photo, ic_music, ic_video, ic_tv, ic_hdmi, ic_apps,
         ic_store, ic_addons, ic_games, ic_network, ic_power, ic_folder, ic_favourites,
         ic_search, ic_movies, ic_tvshows, ic_livetv]


def make_icons():
    for f in ICONS:
        f()
    # focus glow 320x320
    y, x = np.mgrid[0:320, 0:320].astype(np.float32)
    r = np.sqrt((x - 159.5) ** 2 + (y - 159.5) ** 2) / 160.0
    a = np.clip(1 - r, 0, 1) ** 2.2 * 0.35
    rgba = np.empty((320, 320, 4), np.uint8)
    rgba[..., :3] = 255
    rgba[..., 3] = np.round(a * 255).astype(np.uint8)
    Image.fromarray(rgba, "RGBA").save(os.path.join(MEDIA, "focus_glow.png"), optimize=True)
    Image.new("RGBA", (16, 16), (255, 255, 255, 255)).save(os.path.join(MEDIA, "white.png"), optimize=True)


# --------------------------------------------------------------------- sounds
SR = 44100
PEAK = 10 ** (-12 / 20.0)


def tone(freq, dur, decay, attack=0.002, phase=0.0):
    t = np.arange(int(SR * dur)) / SR
    env = (1 - np.exp(-t / attack)) * np.exp(-t / decay)
    return np.sin(2 * np.pi * freq * t + phase) * env


def finalize(sig, fade_ms=4):
    sig = np.asarray(sig, np.float64)
    nf = int(SR * fade_ms / 1000)
    sig[:nf] *= np.linspace(0, 1, nf)
    sig[-nf:] *= np.linspace(1, 0, nf)
    sig = sig / np.max(np.abs(sig)) * PEAK
    return sig


def write_wav(path, sig):
    pcm = np.round(sig * 32767).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def place(parts, total):
    out = np.zeros(int(SR * total))
    for start, s in parts:
        i = int(SR * start)
        n = min(len(s), len(out) - i)
        out[i:i + n] += s[:n]
    return out


SOUNDS_XML = """<?xml version="1.0" encoding="UTF-8"?>
<sounds>
  <actions>
    <action>
      <name>left</name>
      <file>cursor.wav</file>
    </action>
    <action>
      <name>right</name>
      <file>cursor.wav</file>
    </action>
    <action>
      <name>up</name>
      <file>cursor.wav</file>
    </action>
    <action>
      <name>down</name>
      <file>cursor.wav</file>
    </action>
    <action>
      <name>select</name>
      <file>select.wav</file>
    </action>
    <action>
      <name>back</name>
      <file>back.wav</file>
    </action>
    <action>
      <name>previousmenu</name>
      <file>back.wav</file>
    </action>
  </actions>
  <windows>
    <window>
      <name>notification</name>
      <activate>notify.wav</activate>
    </window>
    <window>
      <name>contextmenu</name>
      <activate>menu_open.wav</activate>
      <deactivate>menu_close.wav</deactivate>
    </window>
    <window>
      <name>shutdownmenu</name>
      <activate>menu_open.wav</activate>
      <deactivate>menu_close.wav</deactivate>
    </window>
    <window>
      <name>selectdialog</name>
      <activate>menu_open.wav</activate>
    </window>
    <window>
      <name>yesnodialog</name>
      <activate>dialog.wav</activate>
    </window>
    <window>
      <name>okdialog</name>
      <activate>dialog.wav</activate>
    </window>
  </windows>
</sounds>
"""


def make_sounds():
    d = ensure(SOUNDS)
    # cursor: 35 ms damped 2.6 kHz tick
    cur = tone(2600, 0.035, 0.008, attack=0.0008) + 0.3 * tone(5200, 0.035, 0.004, attack=0.0008)
    write_wav(os.path.join(d, "cursor.wav"), finalize(cur, 3))
    # select: two-tone chime ~120 ms
    sel = place([(0.0, tone(1318.5, 0.08, 0.03)), (0.045, tone(1760.0, 0.075, 0.03))], 0.12)
    write_wav(os.path.join(d, "select.wav"), finalize(sel, 5))
    # back: descending blip ~90 ms
    n = int(SR * 0.09)
    t = np.arange(n) / SR
    f = 900 - 400 * (t / 0.09)
    ph = 2 * np.pi * np.cumsum(f) / SR
    env = (1 - np.exp(-t / 0.002)) * np.exp(-t / 0.035)
    write_wav(os.path.join(d, "back.wav"), finalize(np.sin(ph) * env, 5))
    # notify: gentle bell ~300 ms (inharmonic partials)
    bell = (tone(880, 0.3, 0.09) + 0.45 * tone(2217, 0.3, 0.05)
            + 0.25 * tone(3520, 0.3, 0.03) + 0.2 * tone(1320, 0.3, 0.08))
    write_wav(os.path.join(d, "notify.wav"), finalize(bell, 12))
    # menu_open: soft rising sweep ~110 ms; menu_close: the same falling
    n = int(SR * 0.11)
    t = np.arange(n) / SR
    env = (1 - np.exp(-t / 0.004)) * np.exp(-t / 0.04)
    for name, f0, f1 in (("menu_open.wav", 700, 1250), ("menu_close.wav", 1150, 650)):
        f = f0 + (f1 - f0) * (t / 0.11)
        ph = 2 * np.pi * np.cumsum(f) / SR
        sig = (np.sin(ph) + 0.25 * np.sin(2 * ph)) * env
        write_wav(os.path.join(d, name), finalize(sig, 6))
    # dialog: low two-note prompt ~200 ms
    dlg = place([(0.0, tone(659.3, 0.14, 0.05)), (0.07, tone(987.8, 0.13, 0.05))], 0.2)
    write_wav(os.path.join(d, "dialog.wav"), finalize(dlg, 8))
    with open(os.path.join(d, "sounds.xml"), "w", newline="\n") as fh:
        fh.write(SOUNDS_XML)


if __name__ == "__main__":
    make_backgrounds()
    make_waves()
    make_icons()
    make_sounds()
    print("assets written under", SKIN)
