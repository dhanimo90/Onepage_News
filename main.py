#!/usr/bin/env python3
"""Entry for make.fun "Sum up 3 December's world news in one image"
(competition news-image-20261203).

The entry image is held in this repository as base64 text in
entry.png.b64 (the image file itself is binary and this repository
is pushed through a text-only route). This program decodes it and
writes the PNG, byte for byte, to /output/entry.png (or to
$MAKEFUN_OUTPUT_DIR when that variable is set, which the local
runner uses). The decoded bytes are exactly the approved entry
image (1024x576, 116,062 bytes, sha256
a77e0702a767796d873f8dd8aebd2292be8cb78c6805e836df11c06e17254c20).

Deterministic by construction: it only decodes a fixed file, uses no
network, no randomness and no timestamps, so two runs write the
same bytes. It also reports the gate limits (whole PNG or JPEG,
at most 1 MiB and 1024 by 1024 pixels) on stderr when the image
is past any of them, so a local run shows it before submitting.

Run locally:
    mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
"""

import base64
import os
import struct
import sys

MAX_BYTES = 1_048_576
MAX_WIDTH = 1024
MAX_HEIGHT = 1024


def png_size(path):
    """Width and height from a PNG's IHDR chunk, or None if not a PNG."""
    with open(path, "rb") as fh:
        head = fh.read(33)
    if len(head) < 24 or head[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    if head[12:16] != b"IHDR":
        return None
    width, height = struct.unpack(">II", head[16:24])
    return width, height


def gate_notes(path):
    """One line per gate limit the image is past; empty when it is within them."""
    notes = []
    size = os.path.getsize(path)
    if size > MAX_BYTES:
        notes.append(f"picture cap: entry.png is {size:,} bytes (max {MAX_BYTES:,})")
    dims = png_size(path)
    if dims is None:
        notes.append("picture: entry.png is not a PNG whose size can be read")
    else:
        w, h = dims
        if w > MAX_WIDTH or h > MAX_HEIGHT:
            notes.append(f"picture cap: entry.png is {w}x{h} pixels (max {MAX_WIDTH}x{MAX_HEIGHT})")
        elif w < 1 or h < 1:
            notes.append(f"picture cap: entry.png is {w}x{h} pixels (min 1x1)")
    return notes


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png.b64")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    with open(src, "r", encoding="ascii") as fh:
        encoded = "".join(fh.read().split())
    decoded = base64.b64decode(encoded, validate=True)
    with open(dst, "wb") as fh:
        fh.write(decoded)
    for line in gate_notes(dst):
        print(f"main.py: wrote entry.png, but the gate refuses it: {line}", file=sys.stderr)
    dims = png_size(dst)
    print(f"wrote {dst} ({os.path.getsize(dst):,} bytes"
          + (f", {dims[0]}x{dims[1]} pixels" if dims else "") + ")")


if __name__ == "__main__":
    main()
