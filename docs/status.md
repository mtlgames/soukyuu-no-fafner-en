# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 2. Debug tool, not started. Phase 0 passed, phase 1 (recon) passed 2026-12-29.
- **Done:** repo wired; boot route to the first dialogue (`tools/routes/boot.txt`); recon in `docs/re/`
  (`archives.md`, `text.md`, `graphics.md`); readers `tools/pidx.py`, `tools/fsts.py`; texture sheets
  `tools/gfxsheets.py`. `build.py` still makes no edits.
- **Next:** phase 2, a warp to any stage, menu and ending from a cold boot (PPSSPP has no Lua). Leads: stage
  scripts `data/script/stage01..14.fes`; the EBOOT holds `.\DATA\DEMOTEST.DAT` and a `host0:` path (a leftover
  debug loader is a guess). Then phase 3: repack must rewrite `FAFNIR.IDX` with the .DAT; corrupt-and-boot a moved
  file to rule out EBOOT sector tables.
- **Before the glossary (phase 4-6):** look up official English title and names (D2).
- **Open:** font layout (`fontlist.fnt`), half-width support, movie voices (`docs/re/`).
- **Open bugs:** none known.
- **Waiting on the user:** nothing blocking. Non-blocking: keyboard input in the windowed emulator (`tools/ppsspp/`)
  is unverified, because testing it takes over the screen; the headless pipeline does not depend on it.
