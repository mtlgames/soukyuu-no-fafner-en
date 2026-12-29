"""ULJS-00006 original BOOT.BIN. All offsets here are ELF file offsets."""
import re
import struct
from collections import defaultdict


# (start, number of consecutive four-byte-aligned C strings). Stop before
# intervening model IDs, stage numbers, filenames, jump tables and constants.
RUNS = {
    "unit": [(0xa6ee0, 12)],
    "name": [(i, 2) for i in (0xa6f94, 0xa6fd8, 0xa702c, 0xa7084, 0xa70dc, 0xa7130,
                              0xa7184, 0xa71d4, 0xa7228, 0xa7284, 0xa72ac, 0xa72d8, 0xa72ec)],
    "skill": [(0xa7318, 21), (0xa7694, 1)],
    "enemy": [(0xa769c, 34), (0xa7958, 1), (0xa7988, 3), (0xa79e0, 1), (0xa7a08, 1)],
    "mission": [(0xa7a30, 1), (0xa7a3c, 3), (0xa7a84, 2), (0xa7aac, 1), (0xa7ab8, 2),
                (0xa7ae0, 1), (0xa7ae8, 2), (0xa7b04, 1), (0xa7b10, 4), (0xa7b68, 1),
                (0xa7b74, 1), (0xa7b80, 2), (0xa7bac, 1)],
    "result": [(i, 1) for i in (0xa7bd0, 0xa7be4, 0xa7bf8, 0xa7c08, 0xa7dc0, 0xa7dd4)],
    "test": [(0xaa42c, 4), (0xb0f4c, 4)],
    "weapon": [(0xaa514, 42)],
    "debug": [(0xad5b4, 25)],
    "battle": [(0xad9b0, 1), (0xada14, 2), (0xadaec, 7)],
    "briefing": [(0xae610, 20), (0xae8dc, 8), (0xae95c, 12), (0xae9ec, 4), (0xaea38, 1),
                 (0xaeae8, 1), (0xb0d84, 3), (0xbf65c, 2)],
    "buttons": [(0xaeba4, 4), (0xaecd0, 2), (0xb2744, 3)],
    "interval": [(0xaee30, 15), (0xaef2c, 1)],
    "data": [(0xafd24, 1)],  # indexed full-width digits, not a sentence
    "message": [(0xafd40, 1), (0xafecc, 1), (0xb329c, 1), (0xc11f0, 3)],
    "firmware": [(0xb1c58, 42), (0xb21c4, 5), (0xb23ac, 5)],
    "system": [(0xb25e0, 17), (0xb3060, 2), (0xb3094, 2), (0xb30c0, 2), (0xb30fc, 2)],
    "bgm": [(0xb2690, 11)],
    "album": [(i, 1) for i in (
        0xb2760, 0xb27c0, 0xb2818, 0xb2874, 0xb28c8, 0xb291c, 0xb297c, 0xb29dc, 0xb2a34,
        0xb2a8c, 0xb2ae4, 0xb2b3c, 0xb2b98, 0xb2bf0, 0xb2c48, 0xb2ca0, 0xb2cf8, 0xb2d50,
        0xb2da8, 0xb2e00, 0xb2e58, 0xb2eb0, 0xb2f0c, 0xb2f64, 0xb2fb8, 0xb300c)],
}


def references(elf):
    """R_MIPS_32 sites and split immediate (LUI, low) sites, by target.

    PSP relocations encode both the site and target segment. A shared LUI
    may serve several lows. Match the base register in instruction order,
    not the previous entry in the (unsorted) relocation section.
    """
    bases = (0x80, 0xb5100)
    refs = defaultdict(list)
    for start, end in ((0x106264, 0x108bcc), (0x108bcc, 0x10c834)):  # .rel.rodata, .rel.data
        for offset, flags in struct.iter_unpack("<II", elf[start:end]):
            assert flags & 255 == 2
            site = bases[(flags >> 8) & 255] + offset
            target = bases[flags >> 16] + struct.unpack_from("<I", elf, site)[0]
            refs[target].append(site)

    upper = {}
    for offset, flags in sorted(struct.iter_unpack("<II", elf[0xc2434:0x10603c])):  # .rel.text
        site = bases[0] + offset
        op, = struct.unpack_from("<I", elf, site)
        reg, seg = (op >> 21) & 31, flags >> 16
        if flags & 255 == 5:
            upper[(op >> 16) & 31] = (seg, site, (op & 0xffff) << 16)
        elif flags & 255 == 6 and reg in upper:
            target_seg, hi, value = upper[reg]
            if target_seg == seg:
                target = bases[seg] + value + struct.unpack_from("<h", elf, site)[0]
                # LW in a jump delay path uses a different LUI (BSS), across
                # the jr ra at 0x74df0. It doesn't read inside the load prompt.
                if site != 0x74e3c:
                    refs[target].append([hi, site])
    return refs


def slots(elf):
    refs = references(elf)
    starts = {}
    # Each compilation unit has its own pair, sometimes glued to float data.
    yes_no = "はい".encode("cp932").ljust(8, b"\0") + "いいえ".encode("cp932") + b"\0"
    pairs = [(m.start(), 2) for m in re.finditer(yes_no, elf)]
    for box, runs in dict(RUNS, choice=pairs).items():
        for pos, count in runs:
            for _ in range(count):
                assert pos % 4 == 0 and pos not in starts and refs[pos], hex(pos)
                end = elf.index(b"\0", pos)
                aligned = (end + 4) & ~3
                assert end > pos and not any(elf[end:aligned]), hex(pos)
                assert not any(i in refs for i in range(pos + 1, aligned)), hex(pos)
                starts[pos] = (box, aligned - pos, refs[pos])
                pos = aligned
    for pos in sorted(starts):
        yield pos, *starts[pos]
