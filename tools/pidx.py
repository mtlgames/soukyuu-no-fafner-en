"""PIDX0 archives (FAFNIR/CHARA/FILESET/BTLCHR .DAT in USRDIR). Format: docs/re/archives.md.

    python -X utf8 tools/pidx.py list ARCHIVE
    python -X utf8 tools/pidx.py x ARCHIVE OUTDIR
"""
import struct
import sys
from pathlib import Path


def u32(d, o):
    return struct.unpack_from("<I", d, o)[0]


def entries(d, *, flat=False):
    """(path, data offset, size, record offset) tuples. Use flat=True for the IDX's second table."""
    if d[:8] != b"PIDX0\0\0\0":
        raise ValueError("not a PIDX0 archive")
    count, table, pool = u32(d, 0x10), u32(d, 0x18), u32(d, 0x20)

    def name(o):
        return d[pool + o:d.index(b"\0", pool + o)].decode("cp932")

    out = []
    indexed = u32(d, 8) > 1  # in the IDX the high word names the archive
    if count and not flat:  # tree: 24-byte records, record 0 is the root
        base = u32(d, 0x0C)

        def walk(i, prefix):
            rec = base + 24 * i
            is_dir, name_off, a, b = struct.unpack_from("<4I", d, rec)
            path = prefix + name(name_off)
            if is_dir:
                for child in range(b, b + a):
                    walk(child, path + "/")
            else:  # .DAT: a = high word of the offset. .IDX: a = name of the archive holding the file
                out.append((path, b if indexed else a << 32 | b, u32(d, rec + 16), rec))

        walk(0, "")
    else:  # flat: u32 n, n record offsets, then 20-byte records
        for i in range(u32(d, table)):
            rec = table + u32(d, table + 4 + 4 * i)
            name_off, hi, lo, size = struct.unpack_from("<4I", d, rec)
            out.append((name(name_off), lo if indexed else hi << 32 | lo, size, rec))
    return out


def index_records(index):
    """Map each (DAT, path) to the offset and size fields to rewrite in the shared IDX."""
    pool = u32(index, 0x20)
    records = {}
    for flat in (False, True):
        for path, _, _, rec in entries(index, flat=flat):
            fields = rec + (8 if flat else 12)
            start = pool + u32(index, fields - 4)
            archive = index[start:index.index(b"\0", start)].decode("ascii").upper()
            key = archive, path
            if key in records:
                raise ValueError(f"duplicate IDX key {key}")
            records[key] = fields
    return records


def repack(data, archive, index, records, transform):
    """Rebuild a DAT in physical order. Append outgrown files so other offsets stay stable."""
    flat = not u32(data, 0x10)
    header_end = u32(data, 0x20) + u32(data, 0x24)
    out = bytearray(data[:header_end])
    out.extend(bytes(-len(out) % 2048))
    overflow = bytearray()
    for path, off, size, rec in sorted(entries(data), key=lambda row: row[1]):
        fields = records.pop((archive, path))
        if off != len(out) or struct.unpack_from("<II", index, fields) != (off, size):
            raise ValueError(f"IDX disagrees with {archive}: {path}")
        payload = transform(path, data[off:off + size])
        capacity = size + (-size % 2048)
        if len(payload) > capacity:
            off = len(data) + len(overflow)
            overflow.extend(payload)
            overflow.extend(bytes(-len(overflow) % 2048))
            out.extend(bytes(capacity))
        else:
            out.extend(payload)
            out.extend(bytes(capacity - len(payload)))
        struct.pack_into("<II", index, fields, off, len(payload))
        struct.pack_into("<III", out, rec + (4 if flat else 8), 0, off, len(payload))
    out.extend(overflow)
    return out


def extract(archive, outdir):
    d = Path(archive).read_bytes()
    out = Path(outdir)
    found = entries(d)
    for path, off, size, _ in found:
        if ".." in path.split("/") or ":" in path:
            raise ValueError("unsafe path " + path)
        dest = out / path
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(d[off:off + size])
    return found


def main(argv):
    if len(argv) == 2 and argv[0] == "list":
        for path, off, size, _ in entries(Path(argv[1]).read_bytes()):
            print(f"{off:9x} {size:9d} {path}")
    elif len(argv) == 3 and argv[0] == "x":
        print(len(extract(argv[1], argv[2])), "files")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
