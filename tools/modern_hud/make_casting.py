#!/usr/bin/env python3
"""Bake original Modern HUD art to the bottom-up BGRA OZT format."""

import pathlib
import random
import struct
import subprocess
import tempfile

from PIL import Image, ImageFilter

HERE = pathlib.Path(__file__).resolve().parent
DESTINATION = HERE.parents[1] / "src/bin/Data/Interface/RmlUi/themes/modern/modern_hud_casting.OZT"

with tempfile.TemporaryDirectory() as work:
    png = pathlib.Path(work) / "casting.png"
    subprocess.run(["inkscape", str(HERE / "modern_hud_casting.svg"), f"--export-filename={png}", "--export-width=960"], check=True)
    with Image.open(png) as bitmap:
        rgba = bitmap.convert("RGBA")
    assert rgba.size == (960, 132)  # Below the unmarked OZT loader's 1024-pixel limit.
    rng = random.Random(57491)
    grain = Image.new("L", (240, 33))
    grain.putdata([rng.randrange(256) for _ in range(240 * 33)])
    coarse = grain.resize(rgba.size, Image.Resampling.BICUBIC).filter(ImageFilter.GaussianBlur(1.05))
    pixels = []
    for (r, g, b, a), n in zip(rgba.getdata(), coarse.getdata()):
        if a:
            # Fine pitting is lighter at the worn bevel, quieter in recessed wells.
            strength = min(1., (r + g + b) / 180.)
            delta = round(strength * ((n - 128) / 21 + rng.gauss(0, 3.3)))
            pixels.append((max(0, min(255, r + delta)), max(0, min(255, g + delta)), max(0, min(255, b + delta)), a))
        else:
            pixels.append((0, 0, 0, 0))
    rgba.putdata(pixels)
    header = struct.pack("<BBBHHBHHHHBB", 0, 0, 2, 0, 0, 0, 0, 0, rgba.width, rgba.height, 32, 8)
    DESTINATION.parent.mkdir(parents=True, exist_ok=True)
    DESTINATION.write_bytes(b"\0\0\2\0" + header + rgba.transpose(Image.Transpose.FLIP_TOP_BOTTOM).tobytes("raw", "BGRA"))
