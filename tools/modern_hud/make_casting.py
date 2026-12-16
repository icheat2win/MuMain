#!/usr/bin/env python3
"""Bake original vectors and the selected generated iron material to client OZT textures.

The material plate has no live content. Its blank recesses map to the real action
layout one-to-one; they never contain icons, values, overlays, or effects.
"""

import pathlib
import random
import struct
import subprocess
import tempfile

from PIL import Image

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


def project_casting(material, compact=False):
    """Project the blank concept casting in measured sections, not one stretch.

    The image has the same 4 potion and 6 skill wells as the live document
    (including the current skill).  Only their blank metal is baked: all
    content, live fill, value text, interaction and highlights remain RmlUi.
    """
    inside_left, inside_right = (30, 90) if compact else (23, 97)
    x_guides = [
        (32, 0), (119, inside_left), (244, 60), (370, inside_right),
        (396, 104), (418, 112), (501, 143), (508, 144), (591, 175),
        (597, 176), (679, 207), (687, 208), (770, 240), (804, 245),
        (832, 247), (938, 278), (942, 279), (1043, 310),
        (1049, 311), (1149, 342), (1154, 343), (1247, 374),
        (1255, 375), (1347, 406), (1354, 413), (1444, 444),
        (1468, 449), (1510, 456), (1732, 537), (1762, 542),
        (1776, 640-inside_right), (1904, 580), (2033, 640-inside_left), (2117, 640),
    ]
    # End caps retain near-circular aperture; the bridge is fitted against
    # actual controls so the deep upper/lower bevel remains visible around them.
    end_y = [(157, 0), (189, 5 if compact else 13), (317, 35 if compact else 50),
             (443, 65 if compact else 87), (496, 79 if compact else 98)]
    bridge_y = [(157, 0), (258, 22 if compact else 33), (280, 25 if compact else 41),
                (294, 29 if compact else 47), (309, 32 if compact else 51),
                (402, 66 if compact else 85), (423, 69 if compact else 88),
                (445, 72 if compact else 91), (474, 76 if compact else 95),
                (496, 79 if compact else 98)]
    stats_y = [(157, 0), (258, 22 if compact else 33), (280, 25 if compact else 41),
               (307, 30 if compact else 46), (347, 41 if compact else 57),
               (359, 44 if compact else 60), (398, 55 if compact else 71),
               (423, 69 if compact else 88), (445, 72 if compact else 91),
               (474, 76 if compact else 95), (496, 79 if compact else 98)]
    # Interpolate source coordinates on a mesh; at the orb-to-bridge seam
    # smoothly switch vertical fitting over the shoulder, not over the circle.
    def inverse(guides, t):
        for (src0, out0), (src1, out1) in zip(guides, guides[1:]):
            if t <= out1:
                return src0 + (src1-src0) * (t-out0)/(out1-out0)
        return guides[-1][0]

    canvas = Image.new("RGBA", (960, round((79 if compact else 98) * SCALE)))
    mesh = []
    step = 6
    def source_point(x, y):
        dx, dy = x / SCALE, min(y / SCALE, bridge_y[-1][1])
        edge = min(dx, 640-dx)
        mix = min(1., max(0., (edge - 91.) / 20.))
        mix = mix * mix * (3-2*mix)
        # Fit the genuine two well cutouts to the existing AG/SD rows.
        stats_mix = min(1., max(0., min(dx-445., 546.-dx) / 10.))
        stats_mix = stats_mix * stats_mix * (3.-2.*stats_mix)
        tray_y = (1-stats_mix)*inverse(bridge_y,dy)+stats_mix*inverse(stats_y,dy)
        return inverse(x_guides, dx), (1-mix)*inverse(end_y,dy)+mix*tray_y

    for y in range(0, canvas.height, step):
        for x in range(0, canvas.width, step):
            right, bottom = min(x+step, canvas.width), min(y+step, canvas.height)
            quad = [source_point(u,v) for u,v in ((x,y),(x,bottom),(right,bottom),(right,y))]
            mesh.append(((x,y,right,bottom), tuple(k for xy in quad for k in xy)))
    return material.transform(canvas.size, Image.Transform.MESH, mesh, Image.Resampling.BICUBIC)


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


with tempfile.TemporaryDirectory() as work:
    scratch = pathlib.Path(work)
    with Image.open(HERE / "smedejern-material.png") as original:
        material = original.convert("RGBA")
    assert material.size == (2149, 732)
    bake_ozt(project_casting(material), "modern_hud_casting")
    bake_ozt(project_casting(material, compact=True), "modern_hud_casting_compact")
    bake_ozt(bake_svg(scratch, "modern_hud_glass", 96), "modern_hud_glass")
    bake_ozt(liquid_grain(), "modern_hud_liquid_grain")
    bake_ozt(material.crop((827, 289, 939, 407)).resize((64, 76), EDGE), "modern_hud_well")
    bake_ozt(material.crop((1510, 306, 1731, 352)).resize((108, 24), EDGE), "modern_hud_channel")
