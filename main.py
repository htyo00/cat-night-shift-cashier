"""Cat night-shift cashier image entry for make.fun.

The picture: a small orange tabby in an oversized teal uniform stands
on a crate behind the checkout counter at 3 a.m., deadpan, scanning an
instant-noodle cup beside an oversized coffee. One joke, one glance.

Writes the shipped picture to /output/entry.png after checking the
gate locally: a whole PNG or JPEG, 1024x1024, at most 1 MiB.
"""

import os
import shutil
import struct

MAX_BYTES = 1_048_576
SIZE = 1024


def jpeg_dimensions(data: bytes) -> tuple[int, int]:
    """Read width and height from a JPEG start-of-frame segment."""
    pos = 2
    while pos + 9 < len(data):
        if data[pos] != 0xFF:
            raise ValueError("bad JPEG marker")
        marker = data[pos + 1]
        length = struct.unpack(">H", data[pos + 2 : pos + 4])[0]
        if marker in (0xC0, 0xC1, 0xC2):
            height, width = struct.unpack(">HH", data[pos + 5 : pos + 9])
            return width, height
        pos += 2 + length
    raise ValueError("no JPEG frame found")


def png_dimensions(data: bytes) -> tuple[int, int]:
    """Read width and height from a PNG IHDR chunk."""
    return struct.unpack(">II", data[16:24])


def check_gate(data: bytes) -> None:
    """Raise unless the bytes satisfy the competition gate."""
    if len(data) > MAX_BYTES:
        raise ValueError(f"image is {len(data)} bytes, over 1 MiB")
    if data[:3] == b"\xff\xd8\xff":
        width, height = jpeg_dimensions(data)
    elif data[:8] == b"\x89PNG\r\n\x1a\n":
        width, height = png_dimensions(data)
    else:
        raise ValueError("image is neither PNG nor JPEG")
    if (width, height) != (SIZE, SIZE):
        raise ValueError(f"image is {width}x{height}, not 1024x1024")


def main() -> None:
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    with open(source, "rb") as handle:
        check_gate(handle.read())
    os.makedirs("/output", exist_ok=True)
    shutil.copyfile(source, "/output/entry.png")


if __name__ == "__main__":
    main()
