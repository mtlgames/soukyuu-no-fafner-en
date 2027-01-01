"""Relocate stage and executable strings for ULJS-00006. Read only original slots."""
import struct

import eboot_text
import extract


def encode(text):
    # '<' is the game's colour escape. Use the spare ASCII lookup entry for ink.
    return text.replace("<", "\x7f").encode("cp932") + b"\0"


# Full-width punctuation sits at the left edge of its cell, letters in the middle: squeezed to half width that gave
# "we' ll" and "morning." with the dot on the g. {glyph: pixels to the right}
SHIFT = {2686: 8, 3571: 7, 1792: 4, 1345: 4}  # ’ ” ． ，


def font(original):
    """Draw @ in the unused 〆 slot, preserving the other glyph in its nibble, and centre the punctuation."""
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
    for index, right in SHIFT.items():
        row, col = divmod(index // 2, 20)
        for y in range(24):
            at = (24 * row + y) * 240 + col * 12
            for x in range(23, -1, -1):
                mask, source = 3 << 2 * (index % 2), x - right
                ink = original[at + source // 2] >> 4 * (source % 2) & mask if source >= 0 else 0
                out[at + x // 2] = out[at + x // 2] & ~(mask << 4 * (x % 2)) | ink << 4 * (x % 2)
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


# (instruction, old, new) 16-bit immediates of the list layouts.
PANEL = ((0x4582c, 16, 12), (0x457cc, 13, 12), (0x45d54, 16, 14), (0x45da0, 16, 14),
         # Intel gear rows: 18-letter names at 5px, then colon and type moved left so "Special" (42px) fits
         (0x4561c, 12, 10), (0x4564c, 115, 111), (0x456a0, 127, 117),
         (0x45b10, 142, 138), (0x45b60, 156, 144),  # the same columns on the Wingman panel (0x45840)
         # Wingman panel: 6px names clear the colon; HP value moved right of "Durability"
         (0x45adc, 14, 12), (0x45a10, 70, 88),
         # wingman command strip: 5px letters, so "Attack" and "All In" leave a gap in their 40px cells
         (0x3c56c, 12, 10),
         # enemy Intel panels: the line under attack / gear names is sized for half the letters, rounded down; +6px
         (0x45f00, 8, 14), (0x463c8, 8, 14),
         # the same panels: tabs under "Durability", "Attack" and "Enemies"
         *((pos, 0x32, 0x4a) for pos in (0x45dd8, 0x45e70, 0x45fc8, 0x46190, 0x46264, 0x46334)),
         # Sound Settings: "Effects" clears its slider; right-hand footer button clears "Adjust"
         (0x7ae90, 0x1c, 0x18), (0x6e240, 0x168, 0x16e))


# The game copies some strings with a fixed number of loads, sized for the Japanese: English was cut off and left
# unterminated. {instruction: (original word, new word)}; each block becomes a copy up to the NUL.
COPY = {
    # weapon type (0x44c94), 5 bytes: copy v0 -> a0, then jr ra
    **dict(zip(range(0x44ce8, 0x44d14, 4), zip(
        (0x80430000, 0x80450001, 0x80460002, 0x80470003, 0xa0830000, 0xa0850001, 0xa0860002, 0xa0870003,
         0x80430004, 0x03e00008, 0xa0830004),
        (0x90430000, 0x24420001, 0xa0830000, 0x1460fffc, 0x24840001, 0x03e00008, 0, 0, 0, 0, 0)))),
    # "#Re-arm Point", 10 bytes: always take the aligned branch, which now copies a0 -> v1
    0x47a2c: (0x10400013, 0x10000013),
    **dict(zip(range(0x47a80, 0x47a98, 4), zip(
        (0x8c860000, 0x8c870004, 0x84820008, 0xac660000, 0xac670004, 0xa4620008),
        (0x90820000, 0x24840001, 0xa0620000, 0x1440fffc, 0x24630001, 0)))),
    # "Unknown", 5 bytes: copy v0 -> s1 through a0
    **dict(zip(range(0x56214, 0x5623c, 4), zip(
        (0x80430000, 0x80440001, 0x80450002, 0x80460003, 0xa2230000, 0xa2240001, 0xa2250002, 0xa2260003,
         0x80430004, 0xa2230004),
        (0x02202021, 0x90430000, 0x24420001, 0xa0830000, 0x1460fffc, 0x24840001, 0, 0, 0, 0)))),
    # Not a copy: the letters of a menu label (0x6bbcc). Every caller halves them into full-width cells for the
    # highlight and the box, which dropped the last letter of an odd count: answer one more, so they round up.
    0x6bbf4: (0x02028023, 0x02021023),  # subu v0, s0, v0
    0x6bbf8: (0x02001021, 0x24420001),  # addiu v0, v0, 1
}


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
    for pos, (old, new) in COPY.items():
        assert struct.unpack_from("<I", elf, pos)[0] == old, hex(pos)
        struct.pack_into("<I", out, pos, new)
    for pos, old, new in PANEL:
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
