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
- pipeline.md: boxes.py treats an uncommented TSV header as a text group. Start the header with # and check row counts separately.
