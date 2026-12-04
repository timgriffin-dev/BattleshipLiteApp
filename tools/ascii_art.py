"""Turn an image into ASCII art for the console.

Usage:
    python3 tools/ascii_art.py IMAGE OUT.txt [--width 110] [--crop L,T,R,B]
                               [--bg-tolerance 30] [--edges 0.8] [--gamma 0.8]
                               [--light-dense] [--preview OUT.png]

How it works:
1. Sharpen and stretch the contrast, then mix in the outlines (anime is line
   art, so outlines carry the eyes, mouth and hair).
2. Shrink the image to one pixel per character. Console characters are about
   twice as tall as wide, so rows are halved to keep the proportions.
3. Swap each pixel's brightness for a character: dense characters for dark
   areas (or light ones with --light-dense), sparse ones for the rest.
4. Optionally blank out the flat background so the picture stands alone.

Needs Pillow only (python3-pil).
"""

import argparse

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont, ImageOps

# Sparsest to densest. Symbols only: letters in a ramp make big flat areas look
# like walls of text, while symbols read as shading. Plain ASCII, so any console prints it.
RAMP = " .:-=+*#%@"
CHAR_ASPECT = 0.5  # console cell width / height


def background_mask(img, tolerance):
    """White where a pixel is close to the background colour (sampled at the top-left corner)."""
    rgb = img.convert("RGB")
    bg = rgb.getpixel((0, 0))
    diff = ImageChops.difference(rgb, Image.new("RGB", rgb.size, bg)).convert("L")
    return diff.point(lambda v: 255 if v <= tolerance else 0)


def outlines(img, width, height):
    """Outline strength per character cell, found at 4x the grid resolution so thin lines survive."""
    big = img.convert("L").resize((width * 4, height * 8), Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.2))
    # FIND_EDGES marks the image border as an edge; trim it off.
    edges = big.filter(ImageFilter.FIND_EDGES).crop((2, 2, big.width - 2, big.height - 2))
    edges = ImageOps.autocontrast(ImageOps.expand(edges, 2, 0), cutoff=4)
    return ImageOps.autocontrast(edges.resize((width, height), Image.BOX), cutoff=2)


def to_ascii(img, width, bg_tolerance=0, light_dense=False, edge_weight=0.8, gamma=0.8):
    gray = img.convert("L").filter(ImageFilter.UnsharpMask(radius=3, percent=200, threshold=2))
    gray = ImageOps.autocontrast(gray, cutoff=1)
    if not light_dense:
        gray = ImageOps.invert(gray)  # dark areas get the dense characters
    gray = gray.point(lambda v: round(255 * (v / 255) ** gamma))  # < 1 darkens mid-tones into denser characters

    height = max(1, round(img.height / img.width * width * CHAR_ASPECT))
    small = gray.resize((width, height), Image.LANCZOS)
    if edge_weight > 0:
        lines = outlines(img, width, height).point(lambda v: round(v * edge_weight))
        small = ImageChops.lighter(small, lines)  # a cell gets whichever is denser: tone or outline
    blank = background_mask(img, bg_tolerance).resize((width, height), Image.BOX) if bg_tolerance else None

    last = len(RAMP) - 1
    rows = []
    for y in range(height):
        row = "".join(
            " " if blank and blank.getpixel((x, y)) > 200 else RAMP[small.getpixel((x, y)) * last // 255]
            for x in range(width)
        )
        rows.append(row.rstrip())
    return "\n".join(rows) + "\n"


def preview(text, path):
    """Render the text as light-on-dark, like a terminal, so it can be checked as an image."""
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 12)
    lines = text.splitlines()
    cw, ch = font.getbbox("M")[2], 14
    canvas = Image.new("RGB", (cw * max(map(len, lines)) + 10, ch * len(lines) + 10), "black")
    draw = ImageDraw.Draw(canvas)
    for i, line in enumerate(lines):
        draw.text((5, 5 + i * ch), line, font=font, fill="white")
    canvas.save(path)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("image")
    p.add_argument("out")
    p.add_argument("--width", type=int, default=110, help="characters per line")
    p.add_argument("--crop", help="left,top,right,bottom in pixels")
    p.add_argument("--bg-tolerance", type=int, default=0,
                   help="blank out pixels this close to the corner colour (0 = off, try 30)")
    p.add_argument("--light-dense", action="store_true", help="give light areas the dense characters")
    p.add_argument("--edges", type=float, default=0.8, help="0 to 1: how strongly outlines show")
    p.add_argument("--gamma", type=float, default=0.8, help="below 1 fills mid-tones with denser characters")
    p.add_argument("--preview", help="also write a PNG of the result")
    a = p.parse_args()

    img = Image.open(a.image)
    if a.crop:
        img = img.crop(tuple(int(v) for v in a.crop.split(",")))

    text = to_ascii(img, a.width, a.bg_tolerance, a.light_dense, a.edges, a.gamma)
    with open(a.out, "w", encoding="ascii", newline="\n") as f:
        f.write(text)
    if a.preview:
        preview(text, a.preview)


if __name__ == "__main__":
    main()
