#!/usr/bin/env python3
"""Entrypoint for the make.fun news-image-20261127 bounty.

The finished front page lives in this repository at assets/entry.png: one
image summing up the world news of Friday 27 November 2026. This program
copies those exact bytes to the path the grader reads, then proves the copy
is identical. Standard library only, no network access, no randomness, so
every run writes the same bytes.
"""

import hashlib
import os
import sys
from pathlib import Path

PNG_SIG = bytes([0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A])
LIMIT_BYTES = 1_048_576
LIMIT_EDGE = 1_024
IMAGE_REL = Path("assets") / "entry.png"


def fail(message):
    raise SystemExit("entry refused: " + message)


def image_path():
    return Path(__file__).resolve().parent / IMAGE_REL


def target_path():
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    return out_dir / "entry.png"


def inspect_png(data):
    """Check the bytes are one whole PNG inside the size limits.

    Returns the (width, height) from the IHDR chunk.
    """
    if len(data) < 8 or data[:8] != PNG_SIG:
        fail("committed image does not start with the PNG signature")
    if len(data) < 29 or data[12:16] != b"IHDR":
        fail("committed image has no IHDR chunk")
    width = int.from_bytes(data[16:20], "big")
    height = int.from_bytes(data[20:24], "big")
    if width < 1 or height < 1:
        fail(f"committed image has impossible size {width}x{height}")
    if width > LIMIT_EDGE or height > LIMIT_EDGE:
        fail(f"committed image is {width}x{height}, over {LIMIT_EDGE}x{LIMIT_EDGE}")
    if len(data) > LIMIT_BYTES:
        fail(f"committed image is {len(data)} bytes, over the 1 MiB limit")
    if data[-8:-4] != b"IEND" or data[-12:-8] != b"\x00\x00\x00\x00":
        fail("committed image is truncated: its IEND chunk is not intact")
    return width, height


def main():
    source = image_path()
    if not source.is_file():
        fail("committed image missing: " + str(source))
    data = source.read_bytes()
    width, height = inspect_png(data)

    target = target_path()
    target.write_bytes(data)
    if target.read_bytes() != data:
        fail("the written file differs from the committed image")

    digest = hashlib.sha256(data).hexdigest()
    print(f"entry.png: {width}x{height}, {len(data)} bytes, sha256={digest}")
    print(f"copied {source.name} to {target}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
