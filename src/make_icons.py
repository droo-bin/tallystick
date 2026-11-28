"""Draws the Tallystick app icons and docs/logo.svg: the brand mark on the brand teal.

The mark is a rounded tile cut down the middle by a notched line, like a tally stick split
in two: a honey half and a white half that only fit back together one way. It is the same
shape as the mark in the app's header (src/creator.html).

Run once; the PNGs are committed in src/icons/ and copied by build.js."""
import os
from PIL import Image, ImageChops, ImageDraw

TEAL, HONEY, LIGHT = (31, 94, 87), (233, 180, 76), (255, 255, 255)
HERE = os.path.dirname(os.path.abspath(__file__))
out = os.path.join(HERE, "icons")
os.makedirs(out, exist_ok=True)

# The mark on a 26 x 26 grid (the header's 28 x 28 viewBox minus its 1-unit margin).
TILE, RADIUS = 26, 6
ZIG_Y = [0, 4.5, 9, 13.5, 18, 22.5, 26]
LEFT_EDGE = [11.5, 8.5, 11.5, 8.5, 11.5, 8.5, 11.5]     # where the honey half stops
RIGHT_EDGE = [14.5, 11.5, 14.5, 11.5, 14.5, 11.5, 14.5]  # where the white half starts
LEFT = [(0, 0)] + list(zip(LEFT_EDGE, ZIG_Y)) + [(0, TILE)]
RIGHT = [(TILE, 0)] + list(zip(RIGHT_EDGE, ZIG_Y)) + [(TILE, TILE)]


def mark(px):
    """The mark alone, px pixels square, on a transparent background."""
    k = px / TILE
    tile = Image.new("L", (px, px), 0)
    ImageDraw.Draw(tile).rounded_rectangle([0, 0, px - 1, px - 1], radius=RADIUS * k, fill=255)
    img = Image.new("RGBA", (px, px), (0, 0, 0, 0))
    for poly, colour in ((LEFT, HONEY), (RIGHT, LIGHT)):
        half = Image.new("L", (px, px), 0)
        ImageDraw.Draw(half).polygon([(x * k, y * k) for x, y in poly], fill=255)
        img.paste(colour + (255,), (0, 0), ImageChops.multiply(half, tile))
    return img


def draw(size, safe, rounded):
    s = size * 4  # supersample for smooth edges
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if rounded:
        d.rounded_rectangle([0, 0, s - 1, s - 1], radius=int(s * 0.22), fill=TEAL)
    else:
        d.rectangle([0, 0, s, s], fill=TEAL)
    m = int(s * safe)
    img.alpha_composite(mark(m), ((s - m) // 2, (s - m) // 2))
    return img.resize((size, size), Image.LANCZOS)


def svg(size=512, safe=0.56, radius=113):
    """docs/logo.svg: the same drawing as vectors."""
    k = size * safe / TILE
    o = (size - TILE * k) / 2
    pts = lambda poly: " ".join(f"{o + x * k:.1f},{o + y * k:.1f}" for x, y in poly)
    r = RADIUS * k
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" width="{size}" height="{size}" role="img" aria-label="Tallystick logo: a tile split in two by a notched cut">
  <title>Tallystick</title>
  <!-- Same mark as the app icons and header (src/make_icons.py): a tally stick split in two halves that fit back together one way. -->
  <defs><clipPath id="tile"><rect x="{o:.1f}" y="{o:.1f}" width="{TILE * k:.1f}" height="{TILE * k:.1f}" rx="{r:.1f}"/></clipPath></defs>
  <rect width="{size}" height="{size}" rx="{radius}" fill="#1F5E57"/>
  <g clip-path="url(#tile)">
    <polygon points="{pts(LEFT)}" fill="#E9B44C"/>
    <polygon points="{pts(RIGHT)}" fill="#FFFFFF"/>
  </g>
</svg>
'''


if __name__ == "__main__":
    draw(192, 0.58, True).save(os.path.join(out, "icon-192.png"))
    draw(512, 0.58, True).save(os.path.join(out, "icon-512.png"))
    draw(512, 0.48, False).save(os.path.join(out, "maskable-512.png"))   # full bleed, mark inside the safe circle
    draw(180, 0.56, False).convert("RGB").save(os.path.join(out, "apple-touch-icon.png"))
    draw(32, 0.72, True).save(os.path.join(out, "favicon-32.png"))
    with open(os.path.join(HERE, "..", "docs", "logo.svg"), "w") as f:
        f.write(svg())
    print("icons written to", out, "and docs/logo.svg")
