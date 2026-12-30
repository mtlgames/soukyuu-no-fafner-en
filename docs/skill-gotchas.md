# Skill gotchas

One line each: the reference file it belongs in, then the fact.

- setup.md: context-mode cuts Bash output above ~4 KB, so read references in chunks and redirect long `--help` output to a file.
- setup.md: the guard hook also blocks `emu.py --help | head`; redirect the help to a file.
- platform-psp.md: a game's own LZ container can XOR every data byte (here 0x72, also the uncompressed entries), so a kana or magic scan of the archive sees noise; check for `MIG` XOR one byte.
- graphics.md: GIMs inside `.gfp`/`.gmo` files are missed by a `*.gim` sweep; run `gim.py scan` over the other extensions too.
- setup.md: the guard hook matches the publish command's name inside docs text written by a heredoc; use the Write tool.
- platform-psp.md: iso9660.patch appends an oversized file and leaves the old copy readable. Clear the original test payload in the scratch ISO to prove a relocation.
- platform-psp.md: ELF relocations can be out of instruction order. Pair lows by base register and target segment, then check control flow before treating apparent string interiors as pointers.
- pipeline.md: NUL splitting misses aligned strings glued to floats. Check relocation targets independently, including short repeated choices.
- platform-psp.md: the game can mask ASCII < as markup and map @ to a trademark. Test printable ASCII through the live renderer, including punctuation.
- emulator-qa.md: a debug draw can run behind the prologue background. For the dormant font demo and battle notice use the foreground depth 0xfff8 and check distinct shots.
- translation.md: a line fixed after its batch review is unreviewed text. Compare the reviewed hashes with the script (`batches.py coverage` here): 440 stage lines had changed, five of them with an Important problem.
- translation.md: `split` and the batch review can miss a whole bank (482 menu lines here); check coverage by ID, not by batch count. Never turn an `issue` into `fixed` from a diff.
- translation.md: a per-line reviewer without the chapter can undo a deliberate hedge ("almost out of fuel"). Run the story pass after its fixes and list such rulings in the reviewer brief.
- translation.md: coverage ("a report read this line") isn't clearance: nine Important lines were waived in polish.md and hidden from the next reviewer in the brief, and the check passed. Hold each finding by ID and text digest until the text changes or a later report reads it and drops it (`batches.py reviews` here).
- graphics.md: a gate that walks the output folder passes when the folder is empty. Check against a survey list kept apart from the generator.
- graphics.md: thresholded outline fonts are ragged at 8-9 px. Tiny5 (OFL) at its native 8 px stays legible.
- emulator-qa.md: a warp run with no output for minutes may be queued: other projects hold the emulator slots. Check the load, then set EMU_SLOTS for your own run.
- pipeline.md: boxes.py treats an uncommented TSV header as a text group. Start the header with # and check row counts separately.
- platform-psp.md: the game copies some executable strings with a fixed count of inline loads (lb/lw x N), so longer English is cut and left unterminated; scan every text reference for this before trusting a width gate.
