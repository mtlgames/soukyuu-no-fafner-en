# Text

Shift-JIS (cp932), NUL-terminated, `\n` = line break, no other control codes. Only two places hold text: the stage
scripts and the EBOOT (the rest of the archives was scanned for kana after decompression: pixel noise only).

## Stage scripts `FAFNIR.DAT:data/script/stage01..14.fes`
Header `"FES 0.52"`; u16 at 0x0E = code start, u16 at 0x12 = **string pool** (runs to end of file).

- **Pointer:** u16 offset from the pool start, in the code, preceded by u16 0x000E, 0x000F or 0x0011 (Japanese) or
  0x0008 (voice ids and other ASCII). Verified: every one of the 7,638 Japanese strings has such a reference
  (`tools/recon_check.py`). Not yet proven: that no tagged match is a coincidental value; the VM is not disassembled.
- 14 files, about 119,000 characters. 1-3 lines, at most 20 full-width characters a line.
- Voiced lines: `id NUL text`, id like `S9-SOU-0001` (stage, speaker) or `B9-...` (battle). The speaker name is not
  in the string (guess: from the id and the EBOOT name table).
- **Limit:** u16 offsets cap a pool at 64 KB; the largest is 47,468 bytes. English at one byte per character has
  room only if it stays under about 2.7 characters per Japanese character. Otherwise: deduplicate, or move the pool
  base and split.

## EBOOT (`work/eboot/EBOOT.ELF`, offsets are file offsets)
- cp932 UI, names, weapon and skill descriptions, place names: `.rodata` 0xA6ED0-0xB33B4 and `.data`
  0xB5BD8-0xC125C. About 480 runs, including some binary noise; phase 4 makes the exact list.
- UTF-8 system save messages: `.rodata` 0xB1C58-0xB2408 (36 strings, shown by the firmware dialog).
- Pointers: ELF with `.rel.text`, `.rel.rodata`, `.rel.data`; the relocations list every reference.
- **Free space:** none reserved. In place: a string's slot plus its NUL padding. Longer: append to the module and
  repoint (`platform-psp.md`, "Growing it"). Phase 5 decides.

## Data file space
Files sit on 0x800 boundaries, so a .fes can grow to the next boundary in place. Beyond that, rebuild the .DAT and
rewrite `FAFNIR.IDX` (`archives.md`); `iso9660.patch` moves a grown file to the end of the image.

## Font `FAFNIR.DAT:data/extra/fontlist.fnt` (guess)
1,002,240 bytes = 3,480 x 288. Nibbles are mostly single bits, so probably two 2-bit glyph layers sharing 4-bit
pixels, chosen by palette. No tried layout (16x16, 24x24, swizzled, 480 px wide) is legible yet. Phase 5: find the
loader of `FONTLIST.FNT` in the EBOOT, or dump the texture from VRAM. ASCII occurs once in the script (`!`), so
whether half-width letters draw at all is unknown.
