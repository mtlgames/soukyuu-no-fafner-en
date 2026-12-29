# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 3. Identity build, not started. Phase 0-2 passed (phase 2 debug tool passed 2026-12-30).
- **Done:** repo wired; boot route to the first dialogue (`tools/routes/boot.txt`); recon in `docs/re/`
  (`archives.md`, `text.md`, `graphics.md`); readers `tools/pidx.py`, `tools/fsts.py`; texture sheets
  `tools/gfxsheets.py`; phase 2 PSP debug tool (`tools/debug/warp.py`, `tools/debug/scenes.tsv`,
  `tools/debug/viewer.py`, `tools/debug/save.py`, `tools/debug/save_layout.md`, `tests/test_save.py`):
  all 51 cold-boot scenes (title, omake/album/BGM/freeplay, chapter cards, all 14 stage prologues,
  weapon unlock, briefing + all submenus incl. weapon list, 3D battles, battle pause, result screen,
  game over, post-battle rank dialogues, interval maps/talk, Route A & B ending movies and epilogues),
  3 edited save cases (`work/saves/case_*`), and FES string viewer verified (`54/54 ok`, zero duplicate shots).
  `build.py` still makes no edits.
- **Next:** phase 3, identity build: unpack and repack `FAFNIR.DAT`, `CHARA.DAT`, `FILESET.DAT`, `BTLCHR.DAT`,
  `FAFNIR.IDX`, `EBOOT.BIN` and ISO9660 with no edits and assert byte-identical output as a test; corrupt-and-boot
  a moved file to rule out EBOOT sector tables.
- **Before the glossary (phase 4-6):** look up official English title and names (D2).
- **Open:** font layout (`fontlist.fnt`), half-width support, movie voices (`docs/re/`).
- **Open bugs:** none known.
- **Waiting on the user:** nothing blocking. Non-blocking: keyboard input in the windowed emulator (`tools/ppsspp/`)
  is unverified, because testing it takes over the screen; the headless pipeline does not depend on it.
