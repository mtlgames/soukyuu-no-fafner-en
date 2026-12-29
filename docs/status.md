# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 5. Engine spike and marker build, not started. Phases 0-4 passed (2026-12-30).
- **Done:** repo wired; boot route to the first dialogue (`tools/routes/boot.txt`); recon in `docs/re/`
  (`archives.md`, `text.md`, `graphics.md`); readers `tools/pidx.py`, `tools/fsts.py`; texture sheets
  `tools/gfxsheets.py`; phase 2 PSP debug tool (`tools/debug/warp.py`, `tools/debug/scenes.tsv`,
  `tools/debug/viewer.py`, `tools/debug/save.py`, `tools/debug/save_layout.md`, `tests/test_save.py`):
  all 51 cold-boot scenes (title, omake/album/BGM/freeplay, chapter cards, all 14 stage prologues,
  weapon unlock, briefing + all submenus incl. weapon list, 3D battles, battle pause, result screen,
  game over, post-battle rank dialogues, interval maps/talk, Route A & B ending movies and epilogues),
  3 edited save cases (`work/saves/case_*`), and FES string viewer verified (`54/54 ok`, zero duplicate shots).
  Phase 3 rebuilds all four DATs, both IDX tables, FSTS members and the ISO, checking the decrypted EBOOT
  against BOOT.BIN and preserving its signed bytes. `tests/test_identity.py` passed all three tests.
  `build/fafner_en.iso` still matches `rom.sha1`. PPSSPP smoke reached line three (`work/qa/identity/final.png`).
  A separate cold boot loaded a changed and relocated stage01.fes from a moved DAT (`docs/re/archives.md`).
  Phase 4 extracted 8,120 entries to `script/` (7,638 stage lines, 481 EBOOT strings, one XMB title).
  All five tests in `tests/test_extract.py` passed against the original ISO, including whole-pool roundtrips
  and the executable scan. See `docs/re/text.md` for file offsets, speaker hints and data exclusions.
- **Next:** phase 5. Trace the font loader and the conversion table reference at ELF 0x220DC.
  Test half-width English, decide the font and placement strategy, then insert ID markers, cold-boot all
  box types and measure them for `boxes.py`. Keep `build.build(..., replacements={})` byte-identical.
  Use `extract.fes_slots` to move data references too. Preserve the original viewer IDs after relocation.
  Test signed EBOOT changes and check the debug and font-test entries before dispatching any translation.
- **Before the glossary (phase 4-6):** look up official English title and names (D2).
- **Open:** font layout (`fontlist.fnt`), half-width support, movie voices (`docs/re/`).
- **Open bugs:** none known.
- **Waiting on the user:** nothing blocking. Non-blocking: keyboard input in the windowed emulator (`tools/ppsspp/`)
  is unverified, because testing it takes over the screen; the headless pipeline does not depend on it.
