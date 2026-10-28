#!/usr/bin/env python3
"""Compose a preview of the generated CrossBar assets (ASCII only)."""
import os
import sys
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SKIN = os.path.abspath(os.path.join(HERE, "..", "skin.crossbar"))
M = os.path.join(SKIN, "media", "crossbar")
OUT = os.path.abspath(os.path.join(HERE, "..", "preview", "assets_preview.png"))
month = int(sys.argv[1]) if len(sys.argv) > 1 else 8

img = Image.open(os.path.join(M, "bg", "month%02d.jpg" % month)).convert("RGBA")
for i, dx in ((1, 0), (2, -300), (3, -700)):
    w = Image.open(os.path.join(M, "wave", "wave%d.png" % i))
    img.alpha_composite(w.crop((-dx if dx < 0 else 0, 0, -dx + 1920 if dx < 0 else 1920, 1080)))
names = ["settings", "users", "photo", "music", "video", "tv", "hdmi", "apps", "store", "addons"]
names2 = ["games", "network", "power", "folder", "favourites", "search", "movies", "tvshows", "livetv"]
glow = Image.open(os.path.join(M, "focus_glow.png"))
for row, lst in ((0, names), (1, names2)):
    for i, n in enumerate(lst):
        ic = Image.open(os.path.join(M, "icons", n + ".png"))
        x = 120 + i * 175
        y = 150 + row * 200
        if row == 0 and i == 3:
            img.alpha_composite(glow, (x + 64 - 160, y + 64 - 160))
        img.alpha_composite(ic.resize((128, 128), Image.LANCZOS), (x, y))
os.makedirs(os.path.dirname(OUT), exist_ok=True)
img.convert("RGB").save(OUT)
print("wrote", OUT)
