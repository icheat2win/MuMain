#!/usr/bin/env python3
"""Build a weathered, original 128-pixel Lorencia wall pilot (requires Pillow)."""

import argparse
import math
import random
from pathlib import Path

from PIL import Image

from make_ashlar import SIZE, encode_ozj


def mix(a, b, t):
    return a + (b - a) * t


def smooth(t):
    return t * t * (3 - 2 * t)


def grid_noise(rng, n):
    grid = [[rng.uniform(-1, 1) for _ in range(n)] for _ in range(n)]

    def sample(x, y):
        bx, by = x * n / SIZE, y * n / SIZE
        ix, iy = math.floor(bx), math.floor(by)
        sx, sy = smooth(bx - ix), smooth(by - iy)
        top = mix(grid[iy % n][ix % n], grid[iy % n][(ix + 1) % n], sx)
        bottom = mix(grid[(iy + 1) % n][ix % n], grid[(iy + 1) % n][(ix + 1) % n], sx)
        return mix(top, bottom, sy)

    return sample


def channel(value):
    return min(255, max(0, round(value)))


def pixel(x, y, fields):
    broad, flecks, grit, warp = fields
    # Warps and four staggered courses all repeat across the full texture.
    yy = (y + 3.8 * warp(x, y) + 1.15 * flecks(x, y)) % SIZE
    course, dy = divmod(yy, 32)
    xx = (x + (14 if int(course) % 2 else 0) + 5.2 * broad(x, y) + 1.55 * grit(x, y)) % SIZE
    _, dx = divmod(xx, 32)
    edge = min(dx, 32 - dx, dy, 32 - dy)

    low = broad(x, y)
    med = flecks(x, y)
    hi = grit(x, y)
    shade = 110 + 12 * low + 9 * med + 7 * hi
    # Mineral specks and dark diffuse patches, independent of edge direction.
    shade += 11 * max(0, (hi - 0.30) / 0.7)
    shade -= 14 * max(0, (-med - 0.24) / 0.76)
    mortar = 84 + 9 * low + 7 * med + 5 * hi
    blend = smooth(min(1, edge / (2.0 + 1.1 * (med + 1))))
    shade = mix(mortar, shade, blend)
    # A shallow transition suggests depth but casts no directional shadow.
    shade += 4.5 * math.exp(-((edge - 2.8) / 1.5) ** 2) * blend
    warmth = 1.9 + 3.4 * low + 2.7 * med
    return tuple(map(channel, (shade + warmth, shade + 0.6, shade - warmth)))


def texture():
    rng = random.Random(20261216)
    fields = tuple(grid_noise(rng, size) for size in (5, 14, 53, 8))
    # Verify the continuous field, not by forcing duplicate border texels.
    for i in range(SIZE):
        assert pixel(0, i, fields) == pixel(SIZE, i, fields)
        assert pixel(i, 0, fields) == pixel(i, SIZE, fields)
    result = Image.new("RGB", (SIZE, SIZE))
    result.putdata([pixel(x, y, fields) for y in range(SIZE) for x in range(SIZE)])
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    target = parser.parse_args().output
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(encode_ozj(texture()))


if __name__ == "__main__":
    main()
