#!/usr/bin/env python3
"""The Mirror Saw Everything.

One single-frame picture for make.fun's "One Image: The Cat Is Innocent":
a grey cat in a red bow tie sits perfectly composed, eyes serenely closed,
paws neatly together -- beside a tipped, empty fishbowl and a trail of wet
pawprints. In the tall gold mirror next to it, the reflection tells the
truth: ears flat, eyes wide, one paw raised, and a whole orange fish held
crosswise in its mouth. The cat is innocent. The mirror saw everything.

The picture ships as entry.png next to this file; the program copies it,
byte for byte, to the harness output directory as entry.png. Standard
library only, so it runs in the grader image exactly as written.
"""

import os
import struct
import sys

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1024 * 1024  # sealed gate: at most 1 MiB, 1024x1024


def source_png():
    """The picture that ships in this repository, beside main.py."""
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, "entry.png")


def output_png():
    """Where the harness expects the entry: $MAKEFUN_OUTPUT_DIR/entry.png."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    return os.path.join(out_dir, "entry.png")


def check_png(data):
    """Fail loudly rather than hand the judge a broken picture."""
    if not data.startswith(PNG_SIGNATURE):
        raise ValueError("entry.png is not a PNG")
    if len(data) > MAX_BYTES:
        raise ValueError("entry.png is over the 1 MiB gate")
    # IHDR is the first chunk: width and height are big-endian uint32
    # at byte offsets 16 and 20.
    width, height = struct.unpack(">II", data[16:24])
    if width > 1024 or height > 1024:
        raise ValueError("entry.png is over the 1024x1024 gate")
    # Walk every chunk (length, type, data, CRC) so a truncated file
    # fails here instead of at the sealed gate: the last chunk of a
    # whole PNG is IEND, and the walk must land exactly on EOF.
    pos = len(PNG_SIGNATURE)
    last_type = None
    while pos < len(data):
        if pos + 8 > len(data):
            raise ValueError("entry.png has a truncated chunk header")
        (length,) = struct.unpack(">I", data[pos:pos + 4])
        last_type = data[pos + 4:pos + 8]
        pos += 12 + length
    if pos != len(data) or last_type != b"IEND":
        raise ValueError("entry.png is not a whole PNG (no final IEND)")
    return width, height


def main():
    src = source_png()
    with open(src, "rb") as fh:
        data = fh.read()
    width, height = check_png(data)

    dst = output_png()
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    with open(dst, "wb") as fh:
        fh.write(data)

    # Verify the copy landed exact before claiming success.
    with open(dst, "rb") as fh:
        written = fh.read()
    if written != data:
        raise IOError("written entry.png differs from the source picture")
    print(f"wrote {dst}: {width}x{height}, {len(data)} bytes, exact copy")
    return 0


if __name__ == "__main__":
    sys.exit(main())
