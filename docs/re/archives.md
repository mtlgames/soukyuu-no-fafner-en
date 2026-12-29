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
- Files start on 0x800 boundaries. In the flat records the last word is the FSTS member count.
  `pidx.entries(index, flat=True)` reads the 158 flat entries. The default reads the 13,501 tree files.

## FSTS and LZSS (verified: all 7,621 entries decompress to the sizes in their headers; `tools/fsts.py`)
Entries of `FILESET.DAT`/`BTLCHR.DAT`. `"FSTS"`, u32 count, record table, name pool. 16-byte records:
`name, offset, plain size, stored size`. An entry is `" 3;1"` (LZSS) or `" 3;0"` (not compressed), u32 size, data;
the data of both is XOR 0x72. LZSS: flag byte LSB first (1 = literal), match = 12-bit ring position + 4-bit
length+3, 4 KB zero-filled ring starting at 0xFEE.

## Identity build (verified by `tests/test_identity.py`)

`build.py` reads all 39 files directly from the verified dump. It compares the decrypted EBOOT to BOOT.BIN
and retains the original signed EBOOT for the unchanged ELF. For edited BOOT.BIN, the marker build signs
the ELF with pyeboot, checks the result by decrypting and comparing it, then boots the signed disc in PPSSPP.
It rebuilds the four DATs in physical order from their directory and name blocks, emits zero sector padding,
and writes offsets and sizes to both each DAT and the shared IDX. The 16-byte root fields are preserved.
Members that outgrow their sector allocation move to the end of their DAT. A larger DAT moves to the end of
the ISO. The gate compares the complete rebuilt image against the dump byte for byte.

FSTS header words at 0x0C and 0x10 are the name pool offset and length. Both its end and each member's
end round up to a sector. There are eight duplicate names within bundles, so rebuild from ordered records.
For unchanged members the decoder remembers which matching ring positions and lengths to reuse. The encoder
regenerates flags, literals and matches and checks the resulting bytes. Edited members use greedy longest
matches, nearest on ties. Pass `replacements={game_path: bytes}` to `build.build` to edit all copies.

## Relocation proof (PPSSPP, 2026-12-30)

```sh
python -X utf8 tools/debug/relocate.py
python -X utf8 tools/debug/warp.py run stage01 --rom work/qa/relocate/moved.iso --out work/qa/relocate/proof
```

The probe changes one byte of the first line (8148 to 8149), adds 2048 bytes to stage01.fes, and clears
the old script in the orphaned DAT. The rebuilt DAT has an empty old slot too. FAFNIR.DAT moved from
LBA 173488 to 205632 and the script from 0x14E2800 to 0x2A00800. The cold-boot shot
`work/qa/relocate/proof/final.png` ends in ！ where `work/states/stage01.png` ends in ？.
This proves the stage 1 loader accepts changed data at both new offsets with the original root fields.
No adjacent little-endian u32 (LBA, sector count) pairs for the four DATs or IDX were found in BOOT.BIN.
Other loaders and maximum buffer sizes remain untested.
