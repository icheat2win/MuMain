#!/usr/bin/env python3
"""Bake original vectors and the selected generated iron material to client OZT textures.

The material plate has no live content. Its six mock cells are never used as a strip:
one blank well is stamped into each independently measured real target.
"""

import math
import pathlib
import random
import struct
import subprocess
import tempfile

from PIL import Image, ImageChops, ImageDraw, ImageFilter

HERE = pathlib.Path(__file__).resolve().parent
DESTINATION = HERE.parents[1] / "src/bin/Data/Interface/RmlUi/themes/modern"
SCALE = 1.5
EDGE = Image.Resampling.LANCZOS


def bake_svg(scratch, stem, width):
    png = scratch / f"{stem}.png"
    subprocess.run(["inkscape", str(HERE / f"{stem}.svg"), f"--export-filename={png}", f"--export-width={width}"], check=True)
    with Image.open(png) as bitmap:
        return bitmap.convert("RGBA")


def bake_ozt(rgba, stem):
    assert 0 < rgba.width <= 1024 and 0 < rgba.height <= 1024
    header = struct.pack("<BBBHHBHHHHBB", 0, 0, 2, 0, 0, 0, 0, 0, rgba.width, rgba.height, 32, 8)
    pixels = rgba.transpose(Image.Transpose.FLIP_TOP_BOTTOM).tobytes("raw", "BGRA")
    (DESTINATION / f"{stem}.OZT").write_bytes(b"\0\0\2\0" + header + pixels)


def hammered_ground(rgba):
    rng = random.Random(57491)
    grain = Image.new("L", (240, 33))
    grain.putdata([rng.randrange(256) for _ in range(240 * 33)])
    coarse = grain.resize(rgba.size, Image.Resampling.BICUBIC).filter(ImageFilter.GaussianBlur(1.05))
    pixels = []
    for (r, g, b, a), n in zip(rgba.getdata(), coarse.getdata()):
        if a:
            strength = min(1., (r + g + b) / 180.)
            delta = round(strength * ((n - 128) / 18 + rng.gauss(0, 3.3)))
            pixels.append((max(0, min(255, r + delta)), max(0, min(255, g + delta)), max(0, min(255, b + delta)), a))
        else:
            pixels.append((0, 0, 0, 0))
    rgba.putdata(pixels)


def rect(canvas, material, source, target, radius=0):
    x, y, w, h = (round(v * SCALE) for v in target)
    tile = material.crop(source).resize((w, h), EDGE)
    if radius:
        mask = Image.new("L", (w * 2, h * 2))
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), radius=round(radius * SCALE * 2), fill=255)
        tile.putalpha(ImageChops.multiply(tile.getchannel("A"), mask.resize((w, h), EDGE)))
    canvas.alpha_composite(tile, (x, y))


def liquid_grain():
    # Deterministic warped tonal grain. No color, silhouettes, amounts, or fill shape;
    # the client composites it below the lens inside each actual live fill.
    size = 96
    rng = random.Random(788421)

    def noise(grid):
        layer = Image.new("L", (grid, grid))
        layer.putdata([rng.randrange(256) for _ in range(grid * grid)])
        return layer.resize((size, size), Image.Resampling.BICUBIC)

    broad, drift, detail, grain = (noise(n) for n in (5, 6, 15, 54))
    rgba = Image.new("RGBA", (size, size))
    pixels = []
    for y in range(size):
        for x in range(size):
            whorl = (drift.getpixel((x, y)) - 128) / 128
            warp = min(size - 1, max(0, round(x + whorl * 9)))
            cloud = detail.getpixel((warp, y)) / 255
            macro = (broad.getpixel((x, y)) - 128) / 128
            grit = (grain.getpixel((x, y)) - 128) / 128
            veins = max(0., 1. - abs(cloud - (.55 + .15 * macro)) * 14)
            # Fine highlights are restrained so RGB balance still comes from
            # the underlying ruby/cobalt gradient.
            lighter = (.023 * veins + .080 * veins**2 * max(0., macro) + .032 * max(0., grit))
            darker = .18 * max(0., .62 - cloud) + .10 * max(0., -macro)
            opacity = lighter - darker
            tone = 224 if opacity > 0 else 0
            pixels.append((tone, tone, tone, round(abs(opacity) * 255)))
    rgba.putdata(pixels)
    return rgba


def rim(canvas, material, crop, cx, cy):
    size = 114
    tile = material.crop(crop).resize((size, size), EDGE)
    mask = Image.new("L", tile.size)
    mask.putdata([
        round(255 * min(1., max(0., (radius - 48.8) / 2.2), max(0., (56.95 - radius) / 1.55)))
        for y in range(size)
        for x in range(size)
        for radius in (math.hypot(x + .5 - size / 2, y + .5 - size / 2),)
    ])
    tile.putalpha(ImageChops.multiply(tile.getchannel("A"), mask))
    canvas.alpha_composite(tile, (round(cx * SCALE - size / 2), round(cy * SCALE - size / 2)))


with tempfile.TemporaryDirectory() as work:
    scratch = pathlib.Path(work)
    iron = bake_svg(scratch, "modern_hud_casting", 960)
    hammered_ground(iron)
    with Image.open(HERE / "smedejern-material.png") as original:
        material = original.convert("RGBA")
    assert material.size == (2149, 732)

    # Clean empty structural sections; no old/generator cell repeated accidentally.
    rect(iron, material, (790, 257, 1491, 287), (139, 38, 365, 6), 2)
    rect(iron, material, (789, 407, 1490, 432), (139, 74, 365, 5), 2)
    # Keep the copied-in cuts as separate layers: the themed document applies
    # each well exactly to one live cell, also on the compact layout.
    rim(iron, material, (88, 158, 396, 467), 60, 40)
    rim(iron, material, (1754, 159, 2061, 467), 580, 40)
    bake_ozt(iron, "modern_hud_casting")
    bake_ozt(bake_svg(scratch, "modern_hud_glass", 96), "modern_hud_glass")
    bake_ozt(liquid_grain(), "modern_hud_liquid_grain")
    bake_ozt(material.crop((827, 289, 939, 407)).resize((64, 76), EDGE), "modern_hud_well")
    bake_ozt(material.crop((1510, 306, 1731, 352)).resize((108, 24), EDGE), "modern_hud_channel")
