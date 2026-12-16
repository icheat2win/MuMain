#!/usr/bin/env python3
"""Generate the original Lorencia ashlar pilot; reads no source art (requires Pillow)."""

import argparse
import io
import math
import random
from pathlib import Path

from PIL import Image

SIZE = 128
COURSES = 4
BLOCKS = 4
SEED = 1260


def stone_texture():
    """Draw a repeating, staggered slate-grey ashlar course at native resolution."""
    rng = random.Random(SEED)
    values = [[rng.randrange(-9, 10) for _ in range(BLOCKS)] for _ in range(COURSES)]
    edges = [[rng.randrange(-3, 4) for _ in range(BLOCKS)] for _ in range(COURSES)]
    pixels = []
    step = SIZE // BLOCKS
    for y in range(SIZE):
        course, dy = divmod(y, SIZE // COURSES)
        for x in range(SIZE):
            shifted = (x + (course % 2) * (step // 2)) % SIZE
            block = (int(shifted) // step) % BLOCKS
            edge = edges[course][block] * math.sin(math.pi * dy / (SIZE // COURSES))
            dx = (shifted - edge) % step
            edge_distance = min(dx, step - dx, dy, SIZE // COURSES - dy)
            grain = rng.randrange(-8, 9)
            ripple = 4 * math.sin(2 * math.pi * (3 * x + 5 * y) / SIZE)
            if edge_distance < 1:
                grey = 55 + grain // 2
            else:
                bevel = 15 if dy < 3 or dx < 3 else -17 if edge_distance < 3 else 0
                grey = round(107 + values[course][block] + bevel + grain + ripple)
            pixels.append((grey + 4, grey + 3, grey))
    image = Image.new("RGB", (SIZE, SIZE))
    image.putdata(pixels)
    return image


def encode_ozj(image):
    """The client skips a 24-byte OZJ header, then decodes an RGB JPEG."""
    jpeg = io.BytesIO()
    image.save(jpeg, "JPEG", quality=91, subsampling=0)
    return bytes(24) + jpeg.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    target = parser.parse_args().output
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(encode_ozj(stone_texture()))


if __name__ == "__main__":
    main()
