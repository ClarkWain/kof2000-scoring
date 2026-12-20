"""Build a local, big-endian analysis image from a matching user-supplied ZIP."""
import hashlib
import sys
import zipfile
from pathlib import Path

files = {
    "257-p1n.bin": "e5daaf47100bdfc8cddf53a35ab4e1ac6a92fc1eaad047bf393045145cfec257",
    "257-p2n.bin": "5fa70febe0bbaac7084acc27a74232dfa71019d38c3ae1548d39b74894d6b5b3",
}
if len(sys.argv) != 2:
    sys.exit("Usage: python inspect_rom.py PATH_TO_ZIP")
image = bytearray()
with zipfile.ZipFile(sys.argv[1]) as archive:
    for name, digest in files.items():
        item = archive.getinfo(name)
        if item.file_size > 0x400000:
            sys.exit(f"Unexpected size: {name}")
        part = bytearray(archive.read(item))
        if hashlib.sha256(part).hexdigest() != digest:
            sys.exit(f"Unsupported ROM revision: {name}")
        part[0::2], part[1::2] = part[1::2], part[0::2]
        image.extend(part)
Path(__file__).with_name("program-be.bin").write_bytes(image)
print("Verified both program files and created local program-be.bin")
