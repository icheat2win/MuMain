#!/usr/bin/env python3
"""Generate the original Lorencia ground pilot and optional seamless mosaic."""

import argparse
import math
import random
from pathlib import Path

from PIL import Image

from make_ashlar import SIZE, encode_ozj
from make_ashlar_v2 import channel, grid_noise, mix, smooth

ROWS = 7
COLUMNS = 6


def make_stones(rng):
    stones = []
    for row in range(ROWS):
        for col in range(COLUMNS):
            x = ((col + 0.5 + (row % 2) * 0.44) * SIZE / COLUMNS + rng.uniform(-5.4, 5.4)) % SIZE
            y = ((row + 0.5) * SIZE / ROWS + rng.uniform(-4.2, 4.2)) % SIZE
            stones.append((x, y, rng.uniform(-4, 5), rng.uniform(-2.2, 3.2)))
    return stones


def wrapped_delta(a, b):
    return (a - b + SIZE / 2) % SIZE - SIZE / 2


def distance(x, y, stone):
    dx = wrapped_delta(x, stone[0])
    dy = wrapped_delta(y, stone[1]) * 1.16
    return math.hypot(dx, dy), stone[2], stone[3]


def palette(x, y, stones, fields):
    low, medium, fine, bend = fields
    coarse = low(x, y)
    mineral = medium(x, y)
    micro = fine(x, y)
    sx = (x + 2.0 * bend(x, y) + 0.72 * mineral) % SIZE
    sy = (y + 1.9 * low(y, x) + 0.75 * micro) % SIZE
    first, second = sorted(distance(sx, sy, stone) for stone in stones)[:2]
    # The gap between the two closest centres gives a softly rounded stone edge.
    gap = max(0.0, second[0] - first[0])
    face = smooth(min(1.0, gap / (3.4 + 0.95 * mineral)))
    body = 100 + first[1] + 8.5 * coarse + 7.6 * mineral + 4.7 * micro
    body -= 5.5 * max(0, -mineral - 0.21)
    joint = 77 + 6.1 * coarse + 5.0 * mineral + 4.0 * micro
    diffuse_wear = 2.6 * math.exp(-((gap - 4.1) / 2.15) ** 2) * face
    value = mix(joint, body, face) + diffuse_wear
    # Mostly grey; warm earth and slate alternate subtly rather than per block.
    tint = 1.45 + 2.4 * coarse + 1.8 * mineral + first[2] * face
    return tuple(map(channel, (value + tint, value + 0.7, value - tint)))


def paving():
    rng = random.Random(2026121602)
    stones = make_stones(rng)
    fields = tuple(grid_noise(rng, n) for n in (4, 13, 47, 8))
    def sample(x, y):
        return palette(x + 101, y + 30, stones, fields)

    # The analytic field crosses all four boundaries without any added seam.
    for i in range(SIZE):
        assert sample(0, i) == sample(SIZE, i)
        assert sample(i, 0) == sample(i, SIZE)
    image = Image.new("RGB", (SIZE, SIZE))
    image.putdata([sample(x, y) for y in range(SIZE) for x in range(SIZE)])
    return image


def write_mosaic(target, image):
    tile = image
    mosaic = Image.new("RGB", (SIZE * 2, SIZE * 2))
    for y in range(2):
        for x in range(2):
            mosaic.paste(tile, (x * SIZE, y * SIZE))
    target.parent.mkdir(parents=True, exist_ok=True)
    mosaic.save(target, optimize=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--mosaic", type=Path)
    args = parser.parse_args()
    image = paving()
    asset = encode_ozj(image)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(asset)
    if args.mosaic:
        import io
        write_mosaic(args.mosaic, Image.open(io.BytesIO(asset[24:])))


if __name__ == "__main__":
    main()
