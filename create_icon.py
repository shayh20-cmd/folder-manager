#!/usr/bin/env python3
"""Generate icon.ico — run once before building the EXE."""
from PIL import Image, ImageDraw

DARK   = (55,  53,  47,  255)   # #37352f
ACCENT = (75,  123, 236, 255)   # #4B7BEC


def draw(size: int) -> Image.Image:
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d   = ImageDraw.Draw(img)

    pad    = max(1, size // 10)
    body_y = int(size * 0.28)
    tab_w  = int(size * 0.42)
    tab_h  = int(size * 0.15)
    r      = max(1, size // 10)

    # Tab
    d.rounded_rectangle(
        [pad, body_y - tab_h, pad + tab_w, body_y + 2],
        radius=max(1, r // 2), fill=DARK,
    )
    # Body
    d.rounded_rectangle(
        [pad, body_y, size - pad, size - pad],
        radius=r, fill=DARK,
    )
    # Accent stripe
    sy = int(size * 0.55)
    sh = max(1, int(size * 0.055))
    d.rectangle([pad, sy, size - pad, sy + sh], fill=ACCENT)

    return img


sizes = [16, 32, 48, 256]
imgs  = [draw(s) for s in sizes]
imgs[0].save(
    "icon.ico", format="ICO",
    sizes=[(s, s) for s in sizes],
    append_images=imgs[1:],
)
print("icon.ico created")
