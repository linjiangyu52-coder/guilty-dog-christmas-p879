"""Quality Control Passed: entry for Caught Red-Pawed on make.fun.

The picture (dog.jpg, beside this file) shows a corgi in a chef hat
stamping PASSED on its inspection clipboard at a ruined Christmas
dinner, gravy on its muzzle and cranberry pawprints on the cloth.
This program copies that picture to /output/entry.png after checking
it against the contest gate: a whole JPEG, at most 1 MiB, and at most
1024 pixels on either side. Only the standard library is used.
"""

import os
import shutil
import struct

HERE = os.path.dirname(os.path.abspath(__file__))
PICTURE = os.path.join(HERE, "dog.jpg")
OUTPUT = "/output/entry.png"
MAX_BYTES = 1024 * 1024
MAX_SIDE = 1024

# JPEG start-of-frame markers that carry the image dimensions.
SOF_MARKERS = {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7,
               0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}


def jpeg_dimensions(data: bytes) -> tuple[int, int]:
    """Return (width, height) parsed from a JPEG byte string."""
    if data[:2] != b"\xff\xd8":
        raise ValueError("not a JPEG: missing start-of-image marker")
    pos = 2
    while pos + 4 <= len(data):
        if data[pos] != 0xFF:
            raise ValueError(f"corrupt JPEG segment at offset {pos}")
        marker = data[pos + 1]
        if marker in SOF_MARKERS:
            height, width = struct.unpack(">HH", data[pos + 5:pos + 9])
            return width, height
        if marker == 0xD9:
            break
        segment_length = struct.unpack(">H", data[pos + 2:pos + 4])[0]
        pos += 2 + segment_length
    raise ValueError("no start-of-frame segment found")


def check_gate(path: str) -> tuple[int, int, int]:
    """Validate the picture against the gate; return (w, h, bytes)."""
    with open(path, "rb") as handle:
        data = handle.read()
    if len(data) > MAX_BYTES:
        raise ValueError(f"picture is {len(data)} bytes, over the 1 MiB gate")
    if data[-2:] != b"\xff\xd9":
        raise ValueError("truncated JPEG: missing end-of-image marker")
    width, height = jpeg_dimensions(data)
    if width > MAX_SIDE or height > MAX_SIDE:
        raise ValueError(f"picture is {width}x{height}, over the 1024 gate")
    return width, height, len(data)


def main() -> None:
    width, height, size = check_gate(PICTURE)
    os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)
    shutil.copyfile(PICTURE, OUTPUT)
    print(f"wrote {OUTPUT}: JPEG {width}x{height}, {size} bytes, gate ok")


if __name__ == "__main__":
    main()
