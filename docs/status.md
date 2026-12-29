# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 1. Research and recon, not started. Phase 0 (setup) passed 2026-12-29.
- **Done:** repo wired (hook, check, build, `rom.sha1`), emulators fetched, boot route to the first dialogue lines
  (`tools/routes/boot.txt`, 1,094 frames). `build.py` has no edits yet, so its output equals the dump (same SHA-1).
- **Next:** phase 1. First look at the disc, headers only:
  - `SYSDIR/BOOT.BIN` starts with a plain ELF header (1,109,194 bytes); `EBOOT.BIN` is `~PSP`-encrypted, module name
    `fafnir`. Whether both hold the same program is unchecked.
  - `CHARA.DAT`, `FAFNIR.DAT`, `FAFNIR.IDX`, `FILESET.DAT` and `BTLCHR.DAT` in `USRDIR` all start with `PIDX0`, then
    little-endian words that look like counts, offsets and sizes (guess). No sibling repo was searched for this format.
  - `USRDIR/DATA/MOVIE/*.PMF`: 11 movies. The opening has Japanese staff credits burned in: count it in the
    graphics-text survey, and check the others for voiced lines.
  - The logo reads 蒼穹のファフナー with "Dead Aggressor" under it. Look up the official English title and names (D2).
- **Open bugs:** none known.
- **Waiting on the user:** nothing blocking. Non-blocking: keyboard input in the windowed emulator (`tools/ppsspp/`)
  is unverified, because testing it takes over the screen; the headless pipeline does not depend on it.
