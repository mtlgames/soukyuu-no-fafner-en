"""Inspect BOOT.BIN at file offsets (requires capstone). Args: hex start:end or jal target."""
import struct
import sys
from pathlib import Path

import capstone as cs


def show(elf, ranges):
    md = cs.Cs(cs.CS_ARCH_MIPS, cs.CS_MODE_MIPS32)
    md.skipdata = True
    for arg in ranges:
        start, *end = [int(s, 16) for s in arg.split(":")]
        if not end:
            jal = struct.pack("<I", 0x0c000000 | (start - 128) >> 2)
            print(arg, "called from", *(f"{i:x}" for i in range(128, 0xa6a00, 4) if elf[i:i+4] == jal))
            continue
        for i in md.disasm(elf[start:end[0]], start):
            operand = i.op_str
            if i.mnemonic in ("j", "jal"):
                operand = hex(int(operand, 0) + 128)
            print(f"{i.address:05x} {i.mnemonic} {operand}")


if __name__ == "__main__":
    show(Path("work/iso/PSP_GAME/SYSDIR/BOOT.BIN").read_bytes(), sys.argv[1:])
