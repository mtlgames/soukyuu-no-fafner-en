# Disc and containers

Dump in `rom.sha1`. All integers little-endian.

## Disc (verified: `tools/iso9660.py`)
- `SYSDIR/EBOOT.BIN` `~PSP`-encrypted; `pyeboot.decrypt(in, out)` gives an ELF byte-identical to `BOOT.BIN`.
- `USRDIR`: `FAFNIR.IDX` + `FAFNIR.DAT` (battle, menu, stage, script, font), `CHARA.DAT` (portraits, voices),
  `FILESET.DAT` / `BTLCHR.DAT` (per-map and per-stage load bundles, copies of files from the other two),
  `DATA/MOVIE/*.PMF`, `DATA/SOUND/BGM/*.AT3`.

## PIDX0 (verified: `tools/pidx.py`, `tools/recon_check.py`)
`"PIDX0\0\0\0"`, then u32: 0x08 roots, 0x0C entry table, 0x10 entry count, 0x18 flat table, 0x1C its size,
0x20 name pool, 0x24 its size. 16-byte hash per root from 0x40. Names are NUL-terminated, offsets from the pool.
- Tree (`FAFNIR.DAT`, `CHARA.DAT`, `FAFNIR.IDX`): 24-byte records, record 0 = root.
  Directory: `1, name, child count, first child`. File in a .DAT: `0, name, offset hi, offset lo, size, 0`.
  File in the .IDX: `0, name, archive name, offset, size, 0`.
- Flat (`FILESET.DAT`, `BTLCHR.DAT`, and the block in the .IDX): u32 n, n u32 record offsets (from the table),
  records `name, offset hi (.IDX: archive name), offset, size, ?`.
- `FAFNIR.IDX` repeats every offset and size of the four .DAT tables. **A repack must update both.**
  The EBOOT names only `FAFNIR.IDX` (guess: the game reads offsets from it alone).
- Files start on 0x800 boundaries. Whether the EBOOT also holds sector numbers or sizes is unchecked:
  corrupt-and-boot a moved file in phase 3 (`platform-psp.md`, container files).

## FSTS and LZSS (verified: all 7,621 entries decompress to the sizes in their headers; `tools/fsts.py`)
Entries of `FILESET.DAT`/`BTLCHR.DAT`. `"FSTS"`, u32 count, record table, name pool. 16-byte records:
`name, offset, plain size, stored size`. An entry is `" 3;1"` (LZSS) or `" 3;0"` (not compressed), u32 size, data;
the data of both is XOR 0x72. LZSS: flag byte LSB first (1 = literal), match = 12-bit ring position + 4-bit
length+3, 4 KB zero-filled ring starting at 0xFEE.
