#!/usr/bin/env python3
"""Generate the original Lorencia medieval-setts variant and optional tiling proof."""

import argparse
import io
import math
from pathlib import Path
import random

from PIL import Image

from make_ashlar import SIZE, encode_ozj
from make_ashlar_v2 import channel, grid_noise, mix, smooth
from make_paving_v1 import write_mosaic

# Broad, uneven courses, with joints offset and stones of substantially different widths.
HEIGHTS = (28, 37, 26, 37)
WIDTHS = ((30, 44, 21, 33), (40, 23, 38, 27), (24, 35, 29, 40), (34, 17, 47, 30))
OFFSETS = (2, 19, 5, 23)


def segment(position, widths):
    for index, width in enumerate(widths):
        if position < width:
            return index, position, width
        position -= width
    raise ValueError("Position fell outside repeating course")


def stone_colour(x, y, fields, stones):
    broad, mottling, grain, bend = fields
    base = broad(x, y)
    mineral = mottling(x, y)
    grit = grain(x, y)
    warp = bend(x, y)
    yy = (y + 3.2 * warp + 1.15 * mineral) % SIZE
    row, dy, height = segment(yy, HEIGHTS)
    fraction = dy / height - 0.5
    xx = (x + OFFSETS[row] + 4.7 * bend(y, x) + 1.35 * mineral + 5.5 * fraction
          * math.sin(math.tau * x / SIZE)) % SIZE
    column, dx, width = segment(xx, WIDTHS[row])
    tx, ty = min(dx, width - dx), min(dy, height - dy)
    # A rounded rectangular bevel at corners, rather than equal polygon cells.
    distance = max(0, 3.9 - math.hypot(max(0, 3.9 - tx), max(0, 3.9 - ty)))
    soft_width = 1.05 + 1.55 * (warp + 1) / 2
    face = smooth(min(1, distance / soft_width))
    variation, tint = stones[row][column]
    surface = 101 + variation + 10 * base + 9 * mineral + 7 * grit
    surface -= 11 * max(0, -mineral - 0.20)
    surface += 7 * max(0, grit - 0.35)
    joint = 88 + 10 * base + 7 * mineral + 6 * grit
    # Muted earth partially fills joints; don't draw a constant outline.
    face = mix(face, 1, smooth(min(1, max(0, (base + mineral + 0.24) * 0.68))) * 0.48)
    level = mix(joint, surface, face) + 2.8 * math.exp(-((distance - 2.2) / 1.1) ** 2) * face
    warmth = 1.95 + 3.2 * base + 2.4 * mineral + tint * face
    return tuple(map(channel, (level + warmth, level + 0.7, level - 1.3 * warmth)))


def paving():
    rng = random.Random(2026121617)
    fields = tuple(grid_noise(rng, n) for n in (5, 15, 57, 8))
    stones = [[(rng.uniform(-5.5, 5.5), rng.uniform(-3.1, 4))
               for _ in row] for row in WIDTHS]

    def sample(x, y):
        return stone_colour(x + 65, y + 51, fields, stones)

    for i in range(SIZE):
        assert sample(0, i) == sample(SIZE, i)
        assert sample(i, 0) == sample(i, SIZE)
    result = Image.new("RGB", (SIZE, SIZE))
    result.putdata([sample(x, y) for y in range(SIZE) for x in range(SIZE)])
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--mosaic", type=Path)
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    asset = encode_ozj(paving())
    args.output.write_bytes(asset)
    if args.mosaic:
        write_mosaic(args.mosaic, Image.open(io.BytesIO(asset[24:])))


if __name__ == "__main__":
    main()
