# Text

## Extraction (verified by `tests/test_extract.py`)

`python -X utf8 tools/extract.py` reads the SHA-1-checked disc and writes only missing banks to `script/`.
Use `--out work/dump` for a fresh comparison. The 8,120 entries have stable IDs, file offsets and pointer sites
in decimal. `max` is the original slot in bytes excluding the mandatory NUL. Phase 5 still has to measure
the actual screen limits and confirm the provisional box groups. `tbl/jp.tbl` and `tbl/utf8.tbl` cover the
observed cp932 and UTF-8 characters plus printable ASCII. Byte 0A is `{br}`, and `{end}` (00) is implicit.
Keep format specifiers, full-width spaces and leading UI marks such as `!` and `#`.

The XMB title is a separate UTF-8 entry in `PSP_GAME/PARAM.SFO`, field `TITLE` at 0x158.
Use `sfo.set_str` to update its length as well as its 128-byte slot. The other two sources follow.
Recon found no further script banks in the decompressed archive scan. This gate cannot identify Japanese
drawn as graphics, assembled at runtime, or present only in audio or video.

## Stage scripts `FAFNIR.DAT:data/script/stage01..14.fes`
Header `FES 0.52`. Little-endian u16 fields at 0x08 (event count), 0x0C (event table), 0x0E (code),
0x10 (asset offsets), 0x12 (string pool through EOF), 0x14 (triggers). The IDs match the viewer, e.g.
`s01_111c` is stage 1, original pool offset 0x111C.

- All 22,384 NUL-terminated pool entries roundtrip in order, 416,529 bytes. Each of the 7,638 Japanese
  strings has one u16 pool-relative operand in strictly increasing code order. Tags are 0x0E (72 tutorial),
  0x0F (4,958 battle) and 0x11 (2,608 dialogue). Some 144 entries consist entirely of punctuation.
  The script has 1–3 lines per entry, at most 20 full-width characters a line.
- The 14,746 data entries include the blank tutorial string at stage 1 offset 0x39F2. Preserve them.
  `extract.fes_slots` yields their references too. The first 360 asset offsets are listed after the code.
  The first word of each four-byte event record points to its label. Trigger records can reuse labels.
  A stage 14 rectangle has two bounds of +10000 that coincide with the label `FRI_ESCAPE_KOYO`.
  The trigger reference is at 0x537A. Leave 0x5050 and 0x5052 alone.
- Code operands are selected by type and order. Searching for raw u16 matches would also rewrite unrelated
  constants and jumps. This is static evidence for this revision. Cold-boot a resized pool before relying on
  the references for insertion. Recompute offsets for data as well as text when lengths change.
- `voice` records a preceding 0x08 ID such as `#S1-KAZ-0001` or the literal `empty`.
  `speaker` is its middle token where present. The assignment is a hint pending scene review.
- **Limit:** u16 offsets cap a pool at 64 KB; the largest is 47,468 bytes. English at one byte per character has
  room only if it stays under about 2.7 characters per Japanese character. Otherwise: deduplicate, or move the pool
  base and split.

## EBOOT (decrypted ELF identical to BOOT.BIN, file offsets)

- `tools/eboot_text.py` maps 482 aligned slots (9,124 bytes with padding). 429 cp932 text entries span
  0xA6ED0–0xB33B4 in `.rodata` and 0xBF65C–0xC125C in `.data` (first and last starts). These include
  all 36 copies of the yes/no pair, debug labels and font test messages. Keep the indexed digit table at
  0xAFD24 as data. Float constants like 0xB5BD8 and pointer tables can look like short kanji strings.
- The other 52 text entries are UTF-8. There are 42 chapter/location labels from 0xB1C58, five save
  messages from 0xB21C4 and five metadata strings from 0xB23AC. The last ends before 0xB2420.
- Including digits, there are 495 `R_MIPS_32` sites (integer in `ptr`) and 84 split immediates
  (`[hi, lo]`). Segment file bases are 0x80 and 0xB5100. Match the relocated LUI register to the base
  of the low instruction in code order, with signed low halves. The relocation list itself is unsorted.
  No confirmed targets inside text. Check shared LUI users before moving any split reference.
- **Free space:** none reserved. In place: a string's slot plus its NUL padding. Longer: append to the module and
  repoint (`platform-psp.md`, "Growing it"). Phase 5 decides.

## Data file space
Files sit on 0x800 boundaries, so a .fes can grow to the next boundary in place. Beyond that, rebuild the .DAT and
rewrite `FAFNIR.IDX` (`archives.md`); `iso9660.patch` moves a grown file to the end of the image.

## Font `FAFNIR.DAT:data/extra/fontlist.fnt` (guess)
1,002,240 bytes = 3,480 x 288. Nibbles are mostly single bits, so probably two 2-bit glyph layers sharing 4-bit
pixels, chosen by palette. No tried layout (16x16, 24x24, swizzled, 480 px wide) is legible yet. Phase 5: find the
loader of `FONTLIST.FNT` in the EBOOT, or dump the texture from VRAM. The ELF has a full-width conversion
table at 0xB959C (reference at 0x220DC) and a Shift-JIS lookup grouped by low nibble at 0xB9688–0xBCCD7.
Whether half-width letters draw at all is unknown.
