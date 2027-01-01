# Text

## Extraction (verified by `tests/test_extract.py`)

`python -X utf8 tools/extract.py` reads the SHA-1-checked disc and writes only missing banks to `script/`.
Use `--out work/dump` for a fresh comparison. The 8,120 entries have stable IDs, file offsets and pointer sites
in decimal. `max` is the original slot in bytes excluding the mandatory NUL. Use the finer layout groups in
`tools/marker.py` and `docs/boxes.tsv` for English. `tbl/jp.tbl` and `tbl/utf8.tbl` cover the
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
- **Placement:** `insert.executable` pools only the original aligned text runs. It shares identical strings,
  fits the longest first, keeps the segment and leaves shared LUI values unchanged. It rejects a string
  that cannot fit. The digit table and relocation records stay in place. Check the pool with real English too.

## Data file space
Files sit on 0x800 boundaries, so a .fes can grow to the next boundary in place. Beyond that, rebuild the .DAT and
rewrite `FAFNIR.IDX` (`archives.md`); `iso9660.patch` moves a grown file to the end of the image.

## Font and widths (verified on the signed marker ISO)

ELF file offsets. The loader at 0x21D90 reads `data/extra/fontlist.fnt` (also in FILESET gameinit).
The 1,002,240 bytes are 480 pixels wide, row-major, 240 bytes per row. For glyph i take cell i//2
in a 20-column grid of 24×24 cells. Even x uses the low nibble. Even i uses bits 0–1 of the nibble,
odd i uses bits 2–3. The palette tables start at 0xBCCD8. The SJIS index at 0xB9688 is bucketed by the
low nibble of the second byte (0x21D24). The test for glyph 4013 verifies its paired glyph stays intact.

The game has a fixed half-width path. The draw loop at 0x222CC maps ASCII via 0x220C4 and 0xB959C,
advances by half the horizontal cell size (integer division), and honors stored LF. Use `insert.encode`
for game text after expanding {br}. The renderer parses literal < as a color tag, so its printable version
uses 0x7F. The original @ glyph is a trademark. The build routes ASCII @ to an original drawing in the
unused 〆 cell, leaving full-width ＠ intact. It also restores backslash, grave accent, braces, bar and tilde.
Do not use $ or % immediately before a digit in FES prose (substitution at 0x56244).

The stock 12px advance clipped a 40-letter line. The changed horizontal sizes in `tools/insert.py`
keep 24px height. At x12, two 42-letter rows end before the page arrow at x448. Opcode 0x0F has two
layouts. Portrait command 0x17 with layout 8 or 9 puts text below the portrait (44×2). Layout 12 or 13
puts it beside the face (24×3). `marker.battle_groups` uses the preceding actor and source line shape to
infer the layout across continuations. Recheck event branches during the English tour. Opcode 0x0E
uses a separate 38×3 overlay. The intel panel now advances 12px vertically so all twelve skill names
stay above the footer. Its enemy heading uses 7px per letter. Gear rows: names at 5px, colon and type moved
left (`insert.PANEL`), so 18-letter names and "Special" fit. The Wingman panel (`0x45840`, shown from Wingmen and
from Intel) has its own gear rows (names 6px) and draws the HP value at x 88, clear of "Durability".

**Joined strings.** The Memory Stick errors are drawn with `%s%d%s` (0xb238c): the head string needs its trailing space.

**Fixed-size string copies.** Some code copies a string with as many loads as the Japanese needed, so longer
English was cut off without a NUL: weapon type (0x44ce8, 5 bytes), "#Re-arm Point" (0x47a7c, 10), "Unknown"
(0x56214, 5). `insert.COPY` turns each into a copy up to the NUL. A new truncated label: look for this first.

## Reproduce phase 5

`python -X utf8 tools/marker_check.py --rebuild` creates `build/fafner_marker.iso`, leaving the
normal build alone. Without --rebuild the check can reuse a matching disc and current scene proofs.
It verifies all original references against regenerated bytes, reads the signed module and IDX entries
back from disc, runs the warps, viewer and smoke route, then checks the field and row budgets.
Shots and the exported `text.tsv` are under `work/qa/marker/`. To inspect a single scene, use
`warp.py run` with the appropriate --scenes file. Run boxes.tsv before firmware.tsv to create the save.

FES IDs use the original pool offset even in the relocated viewer. EBOOT markers use a three-digit
hex index into the verified address-sorted `script/eboot.json`. The blank and colon are structural,
left as spaces and a colon. The indexed full-width digit table is data. The other strings include
developer menus (invoked from the debugger) and dormant font samples at 0x229D0 and 0x22F38
(no direct callers found). The font demo shot uses 0x229D0. The battle notice shot uses the real
centered notification renderer with a 42-letter stage probe. Both use a temporary foreground layer
in PPSSPP. Neither override ships. The PSP title and the title in save metadata have the same test
value. The load screenshot measures the firmware field. Headless PPSSPP has no Sony XMB.

Box widths are working limits. The markers fill representative fields, with shorter unique IDs elsewhere
to stay inside the ELF and u16 pools. The gate checks the exported groups, including repeated uses of
the same label, and does not prove every branch or dynamic combination. In particular, check actual
weapon/slot pairs, generated printf strings, proportional save-dialog text and the command overlay
against bright battle backgrounds with the English build. The five command cells extend beyond the
decorative header even with the original spacing. Do not expand beyond six letters without widening it.
