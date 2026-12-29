# Skill gotchas

One line each: the reference file it belongs in, then the fact.

- setup.md: context-mode cuts Bash output above ~4 KB, so read references in chunks and redirect long `--help` output to a file.
- setup.md: the guard hook also blocks `emu.py --help | head`; redirect the help to a file.
- platform-psp.md: a game's own LZ container can XOR every data byte (here 0x72, also the uncompressed entries), so a kana or magic scan of the archive sees noise; check for `MIG` XOR one byte.
- graphics.md: GIMs inside `.gfp`/`.gmo` files are missed by a `*.gim` sweep; run `gim.py scan` over the other extensions too.
- setup.md: the guard hook matches the publish command's name inside docs text written by a heredoc; use the Write tool.
- platform-psp.md: iso9660.patch appends an oversized file and leaves the old copy readable. Clear the original test payload in the scratch ISO to prove a relocation.
