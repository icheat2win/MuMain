#!/usr/bin/env python3
"""Generate the optional Lorencia blue-hour grading table without source art."""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
import grading_table as lut


def smoothstep(low, high, value):
    t = lut.clamp((value - low) / (high - low))
    return t * t * (3 - 2 * t)


def blue_hour(color):
    """Shift the lower midtones towards slate blue without lifting luminance."""
    red, green, blue = color
    y = lut.luma(color)
    # Don't colour black; blend back to literal identity before the bright cutoff.
    weight = smoothstep(0.025, 0.14, y) * (1 - smoothstep(0.33, 0.57, y))
    # Keep warm local lights and fire readable even below the highlight cutoff.
    weight *= 1 - smoothstep(0.08, 0.32, min(red - blue, (green - blue) * 2))
    shift = min(0.19 * weight, red / 0.40, green / 0.105, 1 - blue)
    gain = 1 - 0.045 * weight
    return ((red - 0.40 * shift) * gain, (green - 0.105 * shift) * gain, (blue + shift) * gain)


def checked_rows():
    brighter, highlights = lut.check(blue_hour)
    if brighter > lut.TOLERANCE or highlights > lut.TOLERANCE:
        raise ValueError(f"Grading guard failed: brighter={brighter}, highlight_shift={highlights}")
    rows = lut.table_rows(blue_hour)
    # Test the actual 8-bit bytes, in the same R/G/B layout the game reads.
    identity_rows = lut.table_rows(lut.identity)
    for y, row in enumerate(rows):
        for x in range(lut.SIZE**2):
            start = x * 4
            output = row[start:start + 3]
            identity = identity_rows[y][start:start + 3]
            incoming = ((x % lut.SIZE) / (lut.SIZE - 1), y / (lut.SIZE - 1), (x // lut.SIZE) / (lut.SIZE - 1))
            if lut.luma(incoming) >= lut.HIGHLIGHT_LUMA and output != identity:
                raise ValueError(f"Highlight changed at ({x}, {y})")
            if lut.luma(output) > lut.luma(identity) + 1:
                raise ValueError(f"Colour brightened at ({x}, {y})")
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    target = parser.parse_args().output
    lut.write_png(target, checked_rows())


if __name__ == "__main__":
    main()
