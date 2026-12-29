"""Relocate stage and executable strings for ULJS-00006. Read only original slots."""
import struct

import eboot_text
import extract


def encode(text):
    # '<' is the game's colour escape. Use the spare ASCII lookup entry for ink.
    return text.replace("<", "\x7f").encode("cp932") + b"\0"


def font(original):
    """Draw @ in the unused 〆 slot, preserving the other glyph in its nibble."""
    out = bytearray(original)
    glyph = (
        "      #######     ",
        "    ###########   ",
        "   ###       ###  ",
        "  ##           ## ",
        " ##    #### ##  ##",
        " ##   ########  ##",
        "##   ###  ###   ##",
        "##   ##    ##   ##",
        "##  ##    ##    ##",
        "##  ##    ##   ## ",
        "##  ###  ###  ### ",
        " ##  ##### #####  ",
        " ##   ###   ###   ",
        "  ##              ",
        "   ###       ##   ",
        "    ###########   ",
        "      #######     ",
    )
    row, col = divmod(4013 // 2, 20)
    for y in range(24):
        for x in range(24):
            ink = 3 <= y < 20 and 3 <= x < 21 and glyph[y - 3][x - 3] == "#"
            pos = (24 * row + y) * 240 + col * 12 + x // 2
            mask = 12 << (4 * (x % 2))
            out[pos] = out[pos] | mask if ink else out[pos] & ~mask
    return bytes(out)


def stage(data, values):
    pool, = struct.unpack_from("<H", data, 18)
    out = bytearray(data[:pool])
    for slot in extract.fes_slots(data):
        off = len(out) - pool
        for site in slot.ptr:
            struct.pack_into("<H", out, site, off)
        if slot.box == "data":
            out.extend(data[slot.offset:slot.offset + slot.size])
        else:
            out.extend(encode(values[slot.offset]))
        if len(out) - pool > 65536:
            raise ValueError(f"FES pool exceeds u16 at {slot.offset:#x}")
    return bytes(out)


def executable(elf, values):
    out = bytearray(elf)
    assert elf[0xb9688 + 8026:0xb9688 + 8028] == "〆".encode("cp932")
    for ch, glyph in zip("@\\`{|}~\x7f", "〆＼｀｛｜｝～＜", strict=True):
        pos = 0xb959c + 2 * (ord(ch) - 32)
        out[pos:pos + 2] = glyph.encode("cp932")
    # OP 11 uses x=12 and a page indicator at x=448. Keep 24px height
    # but use 20px horizontal cells for 42 Latin letters clear of the arrow.
    for pos, width in ((0x56704, 20), (0x565f8, 20), (0x56664, 18), (0x5669c, 18)):
        assert struct.unpack_from("<I", elf, pos)[0] == 0x24070018
        struct.pack_into("<I", out, pos, 0x24070000 + width)
    # Fit all 12 skill rows above the button legend. Measure and draw
    # enemy names at the same width in the narrow right-hand panel.
    for pos, old, new in ((0x4582c, 16, 12), (0x457cc, 13, 12),
                          (0x45d54, 16, 14), (0x45da0, 16, 14)):
        assert struct.unpack_from("<H", elf, pos)[0] == old
        struct.pack_into("<H", out, pos, new)

    # Best-fit decreasing within original text runs, never across a segment
    # boundary. Restrict split references to the same signed low half window
    # so even shared LUI instructions and their relocation entries stay intact.
    free = []
    items = []
    for pos, box, size, refs in eboot_text.slots(elf):
        if box == "data":
            continue
        base = 0x80 if pos < 0xb5100 else 0xb5100
        if free and free[-1][1] == pos and free[-1][2] == base:
            free[-1][1] += size
        else:
            free.append([pos, pos + size, base])
        out[pos:pos + size] = bytes(size)
        raw = encode(values[pos]) if box != "firmware" else values[pos].encode() + b"\0"
        items.append((raw, base, pos, refs))

    def window(pos, base):
        return (pos - base + 0x8000) >> 16

    assigned = {}
    for raw, base, pos, refs in sorted(items, key=lambda item: -len(item[0])):
        split = any(isinstance(ref, list) for ref in refs)
        key = base, raw, window(pos, base) if split else None
        if key not in assigned:
            fits = [r for r in free if r[2] == base and r[1] - r[0] >= len(raw)
                    and (not split or window(r[0], base) == window(pos, base))]
            if not fits:
                raise ValueError(f"no room for {pos:#x} ({len(raw)} bytes, {sum(b-a for a,b,_ in free)} free)")
            region = min(fits, key=lambda r: r[1] - r[0])
            start = assigned[key] = region[0]
            out[start:start + len(raw)] = raw
            region[0] += (len(raw) + 3) & ~3
        value = assigned[key] - base
        for ref in refs:
            if isinstance(ref, int):
                struct.pack_into("<I", out, ref, value)
            else:
                struct.pack_into("<H", out, ref[1], value & 0xffff)
    return bytes(out)
