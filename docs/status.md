# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 4. Extract, not started. Phases 0-3 passed (identity build verified 2026-12-30).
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
- **Next:** phase 4. Extract the 14 FES pools and EBOOT text to `script/` with byte roundtrip and coverage
  tests against the original. Verify FES references and distinguish UI strings from binary noise in the
  EBOOT ranges (`docs/re/text.md`). Keep the phase 3 gate building with no replacements.
- **Before the glossary (phase 4-6):** look up official English title and names (D2).
- **Open:** font layout (`fontlist.fnt`), half-width support, movie voices (`docs/re/`).
- **Open bugs:** none known.
- **Waiting on the user:** nothing blocking. Non-blocking: keyboard input in the windowed emulator (`tools/ppsspp/`)
  is unverified, because testing it takes over the screen; the headless pipeline does not depend on it.
