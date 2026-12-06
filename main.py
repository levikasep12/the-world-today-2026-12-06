#!/usr/bin/env python3
"""Ship this entry's news image to the grader's output folder.

The image (entry.png, rendered by draw.py at build time) is a
one-page world-news front page for Sunday, 6 December 2026. This
program validates it against the competition gate -- a whole PNG,
at most 1 MiB, at most 1024 by 1024 pixels -- and copies it byte
for byte to $MAKEFUN_OUTPUT_DIR/entry.png (default
/output/entry.png). Standard library only. The image path comes
from this file's own directory, never the working directory, and
two runs write identical bytes.
"""

import os
import struct
import sys
import zlib
from pathlib import Path

BYTE_CAP = 1024 * 1024
PIXEL_CAP = 1024
MAGIC = b"\x89PNG\r\n\x1a\n"


def read_png_size(blob):
    """(width, height) from the IHDR chunk, or ValueError."""
    if len(blob) < 24 or not blob.startswith(MAGIC):
        raise ValueError("entry.png does not start with the PNG signature")
    if blob[12:16] != b"IHDR":
        raise ValueError("entry.png's first chunk is not IHDR")
    return struct.unpack(">II", blob[16:24])


def verify_whole_png(blob):
    """Walk the chunk list: lengths sane, CRCs match, IEND last."""
    at = len(MAGIC)
    finished = False
    while at < len(blob):
        if at + 8 > len(blob):
            raise ValueError("entry.png stops inside a chunk header")
        size = struct.unpack(">I", blob[at:at + 4])[0]
        kind = blob[at + 4:at + 8]
        stop = at + 8 + size + 4
        if stop > len(blob):
            raise ValueError(f"entry.png chunk {kind!r} runs past the file end")
        stored = struct.unpack(">I", blob[stop - 4:stop])[0]
        computed = zlib.crc32(blob[at + 4:stop - 4]) & 0xFFFFFFFF
        if stored != computed:
            raise ValueError(f"entry.png chunk {kind!r} fails its CRC check")
        if kind == b"IEND":
            finished = True
            if stop != len(blob):
                raise ValueError("entry.png carries trailing bytes after IEND")
        at = stop
    if not finished:
        raise ValueError("entry.png never reaches an IEND chunk")


def gate_check(blob):
    """Refuse anything the sealed gate would refuse."""
    if len(blob) > BYTE_CAP:
        raise ValueError(f"entry.png is {len(blob)} bytes, over the 1 MiB cap")
    width, height = read_png_size(blob)
    if width > PIXEL_CAP or height > PIXEL_CAP:
        raise ValueError(f"entry.png is {width}x{height}, over 1024x1024")
    verify_whole_png(blob)
    return width, height


def main():
    here = Path(__file__).resolve().parent
    source = here / "entry.png"
    if not source.is_file():
        raise ValueError("entry.png is missing beside main.py")
    blob = source.read_bytes()
    width, height = gate_check(blob)
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "entry.png").write_bytes(blob)
    print(f"entry.png -> {out_dir / 'entry.png'} ({len(blob)} bytes, {width}x{height})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
