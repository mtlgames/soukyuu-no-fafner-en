"""FSTS containers (the entries of FILESET.DAT and BTLCHR.DAT) and their LZSS. Format: docs/re/archives.md.

    python -X utf8 tools/fsts.py list FILE
    python -X utf8 tools/fsts.py x FILE OUTDIR
"""
import struct
import sys
from pathlib import Path

MAGIC = b" 3;1"  # b"RAIC" XOR 0x72
STORED = b" 3;0"
KEY = 0x72


def entries(d):
    """[(name, data offset, plain size, stored size, record offset)]."""
    if d[:4] != b"FSTS":
        raise ValueError("not an FSTS container")
    count, table, names = struct.unpack_from("<III", d, 4)
    out = []
    for i in range(count):
        rec = table + 16 * i
        name_off, off, size, stored = struct.unpack_from("<IIII", d, rec)
        start = names + name_off
        name = d[start:d.index(b"\0", start)].decode("cp932")
        out.append((name, off, size, stored, rec))
    return out


def decompress(data):
    """MAGIC, u32 plain size, then LZSS (4 KB zero-filled ring from 0xFEE), every byte XOR KEY.
    STORED entries have the same 8-byte header and the bytes XOR KEY, not compressed."""
    if data[:4] == STORED:
        return bytes(b ^ KEY for b in data[8:8 + struct.unpack_from("<I", data, 4)[0]])
    if data[:4] != MAGIC:
        return bytes(data)
    size = struct.unpack_from("<I", data, 4)[0]
    src = bytes(b ^ KEY for b in data[8:])
    ring, r, out, i, flags = bytearray(4096), 0xFEE, bytearray(), 0, 0
    while len(out) < size:
        flags >>= 1
        if not flags & 0x100:
            flags = src[i] | 0xFF00
            i += 1
        if flags & 1:
            chunk = (src[i],)
            i += 1
        else:
            pos = src[i] | (src[i + 1] & 0xF0) << 4
            length = (src[i + 1] & 0x0F) + 3
            i += 2
            chunk = None
        if chunk is None:
            for k in range(length):
                c = ring[(pos + k) & 0xFFF]
                out.append(c)
                ring[r] = c
                r = (r + 1) & 0xFFF
        else:
            out.append(chunk[0])
            ring[r] = chunk[0]
            r = (r + 1) & 0xFFF
    if len(out) != size:
        raise ValueError(f"decompressed {len(out)} bytes, header says {size}")
    return bytes(out)


def extract(path, outdir):
    d = Path(path).read_bytes()
    found = entries(d)
    for name, off, size, stored, _ in found:
        if ".." in name.split("/") or ":" in name:
            raise ValueError("unsafe path " + name)
        dest = Path(outdir) / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        plain = decompress(d[off:off + stored])
        if len(plain) != size:
            raise ValueError(f"{name}: {len(plain)} != {size}")
        dest.write_bytes(plain)
    return found


def main(argv):
    if len(argv) == 2 and argv[0] == "list":
        for name, off, size, stored, _ in entries(Path(argv[1]).read_bytes()):
            print(f"{off:8x} {size:8d} {stored:8d} {name}")
    elif len(argv) == 3 and argv[0] == "x":
        print(len(extract(argv[1], argv[2])), "files")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
