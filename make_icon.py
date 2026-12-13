# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 huangzixin94
"""Generate a music-note icon.ico for the Soundtrack exe."""
import os
from PIL import Image, ImageDraw, ImageFont

SIZE = 256
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'icon.ico')

# Candidate fonts that carry the eighth-note glyph U+266A.
FONT_CANDIDATES = [
    r'C:\Windows\Fonts\arialbd.ttf',
    r'C:\Windows\Fonts\segoeuib.ttf',
    r'C:\Windows\Fonts\calibrib.ttf',
    r'C:\Windows\Fonts\arial.ttf',
    r'C:\Windows\Fonts\ARIALUNI.ttf',
]

GLYPH = '\u266A'  # eighth note ♪

# Dark rounded background + bright mint note, matching the player's dark theme.
BG_TOP = (28, 34, 54)
BG_BOTTOM = (18, 22, 36)
NOTE = (77, 227, 194)
RADIUS = 56


def load_font(size):
    for path in FONT_CANDIDATES:
        if not os.path.exists(path):
            continue
        try:
            f = ImageFont.truetype(path, size)
            # Confirm the glyph exists in this font.
            if f.getmask(GLYPH).getbbox():
                return f
        except Exception:
            continue
    return ImageFont.load_default()


img = Image.new('RGBA', (SIZE, SIZE), (0, 0, 0, 0))
draw = ImageDraw.Draw(img)

# Vertical gradient background.
for y in range(SIZE):
    t = y / (SIZE - 1)
    r = int(BG_TOP[0] + (BG_BOTTOM[0] - BG_TOP[0]) * t)
    g = int(BG_TOP[1] + (BG_BOTTOM[1] - BG_TOP[1]) * t)
    b = int(BG_TOP[2] + (BG_BOTTOM[2] - BG_TOP[2]) * t)
    draw.line([(0, y), (SIZE, y)], fill=(r, g, b, 255))

# Round the corners: paint transparency outside the rounded rect.
mask = Image.new('L', (SIZE, SIZE), 0)
md = ImageDraw.Draw(mask)
md.rounded_rectangle([0, 0, SIZE - 1, SIZE - 1], radius=RADIUS, fill=255)
img.putalpha(mask)

# Center the note glyph.
font = load_font(170)
bbox = draw.textbbox((0, 0), GLYPH, font=font)
tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
x = (SIZE - tw) / 2 - bbox[0]
y = (SIZE - th) / 2 - bbox[1]
draw.text((x, y), GLYPH, font=font, fill=NOTE)

sizes = [(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
img.save(OUT, format='ICO', sizes=sizes)
print('saved', OUT, os.path.getsize(OUT), 'bytes')
