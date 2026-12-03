#!/usr/bin/env python3
"""Entry for make.fun "Sum up 3 December's world news in one image"
(competition news-image-20261203).

The entry image is the entry.png beside this file. This program copies
it, byte for byte, to /output/entry.png (or to $MAKEFUN_OUTPUT_DIR
when that variable is set, which the local runner uses).

Deterministic by construction: it only copies a fixed file, uses no
network, no randomness and no timestamps, so two runs write the
same bytes. It also reports the gate limits (whole PNG or JPEG,
at most 1 MiB and 1024 by 1024 pixels) on stderr when the image
is past any of them, so a local run shows it before submitting.

Run locally:
    mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
"""

import os
import shutil
import struct
import sys

MAX_BYTES = 1_048_576
MAX_WIDTH = 1024
MAX_HEIGHT = 1024


def png_size(path):
    """Width and height from a PNG's IHDR chunk, or None if not a PNG."""
    with open(path, "rb") as f:
        header = f.read(33)
    if len(header) < 33:
        return None
    if header[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    if header[12:16] != b"IHDR":
        return None
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    dst = os.path.join(out_dir, "entry.png")

    size = os.path.getsize(src)
    dims = png_size(src)
    problems = []
    if size > MAX_BYTES:
        problems.append(f"image is {size} bytes, over the 1 MiB limit")
    if dims is None:
        problems.append("image is not a PNG")
    elif dims[0] > MAX_WIDTH or dims[1] > MAX_HEIGHT:
        problems.append(
            f"image is {dims[0]}x{dims[1]}, over the 1024x1024 limit"
        )
    for problem in problems:
        print(f"gate limit: {problem}", file=sys.stderr)

    os.makedirs(out_dir, exist_ok=True)
    shutil.copyfile(src, dst)


if __name__ == "__main__":
    main()
