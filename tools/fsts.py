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
XOR = bytes(b ^ KEY for b in range(256))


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


def decompress(data, *, matches=None):
    """MAGIC, u32 plain size, then LZSS (4 KB zero-filled ring from 0xFEE), every byte XOR KEY.
    STORED entries have the same 8-byte header and the bytes XOR KEY, not compressed.
    Optionally remember match choices for a byte-exact re-encode of the same plaintext."""
    if data[:4] == STORED:
        return data[8:8 + struct.unpack_from("<I", data, 4)[0]].translate(XOR)
    if data[:4] != MAGIC:
        return bytes(data)
    size = struct.unpack_from("<I", data, 4)[0]
    src = data[8:].translate(XOR)
    out, i, flags = bytearray(4096), 0, 0
    while len(out) - 4096 < size:
        flags >>= 1
        if not flags & 0x100:
            flags = src[i] | 0xFF00
            i += 1
        if flags & 1:
            out.append(src[i])
            i += 1
        else:
            pos = src[i] | (src[i + 1] & 0xF0) << 4
            length = (src[i + 1] & 0x0F) + 3
            i += 2
            if matches is not None:
                matches.append((len(out) - 4096, pos, length))
            # Map the ring slot onto the preceding 4096 bytes. Overlapping copies repeat.
            distance = (len(out) + 0xFEE - pos) % 4096 or 4096
            start = len(out) - distance
            chunk = out[start:start + length]
            if distance < length:
                chunk = (chunk * ((length + distance - 1) // distance))[:length]
            out.extend(chunk)
    if len(out) - 4096 != size:
        raise ValueError(f"decompressed {len(out) - 4096} bytes, header says {size}")
    return bytes(out[4096:])


def _greedy_matches(plain):
    """Longest match, nearest on ties. Allow a match to overlap the write cursor."""
    data = bytes(4096) + plain
    i = 4096
    while i + 3 <= len(data):
        best = 2
        for length in range(3, min(18, len(data) - i) + 1):
            start = data.rfind(data[i:i + length], i - 4096, i + length - 1)
            if start < 0:
                break
            best, pos = length, (start + 0xFEE) & 0xFFF
        if best == 2:
            i += 1
        else:
            yield i - 4096, pos, best
            i += best


def compress(plain, *, stored=False, matches=None):
    """Encode a member, retaining the original match choices only for unchanged data."""
    size = struct.pack("<I", len(plain))
    if stored:
        return STORED + size + plain.translate(XOR)
    choices = iter(_greedy_matches(plain) if matches is None else matches)
    match = next(choices, None)
    body = bytearray()
    i = 0
    while i < len(plain):
        flags = len(body)
        body.append(0)
        for bit in range(8):
            if i == len(plain):
                break
            if match is not None and match[0] == i:
                _, pos, length = match
                body.extend((pos & 255, (pos >> 4 & 0xF0) | (length - 3)))
                i += length
                match = next(choices, None)
            else:
                body[flags] |= 1 << bit
                body.append(plain[i])
                i += 1
    return MAGIC + size + body.translate(XOR)


def repack(data, transform):
    """Rebuild a load bundle. Keep every record, including duplicate names."""
    names, length = struct.unpack_from("<II", data, 12)
    out = bytearray(data[:names + length])
    out.extend(bytes(-len(out) % 2048))
    for name, off, size, stored, rec in entries(data):
        payload, plain_size = transform(name, data[off:off + stored], size)
        struct.pack_into("<III", out, rec + 4, len(out), plain_size, len(payload))
        out.extend(payload)
        out.extend(bytes(-len(out) % 2048))
    return out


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
