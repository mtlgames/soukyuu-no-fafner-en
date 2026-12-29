# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 6. Translation pending. Phases 0-5 passed (2026-12-30).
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
  Phase 5 passed `python -X utf8 tools/marker_check.py` (34 scene proofs, viewer, signed boot,
  all references verified, 51 groups, zero box problems). All 20 tests passed. The separate test image
  `build/fafner_marker.iso` has SHA-1 `190de39657da692e83d07feb99df71e87e095f53`.
  See `docs/re/text.md`, `docs/boxes.tsv`, `work/qa/marker/` and `tools/insert.py`. The viewer
  accepts original FES offsets after repacking. The marker contains IDs, not translated dialogue.
- **Next:** phase 6. Research official English title and names per D2, update glossary, adapt the
  skill's batches.py and briefs, translate and review dialogue and UI, run the story pass and redraw
  the graphics survey. Use the layout refinements in `tools/marker.py` before assigning batches.
  Keep format arguments in order and leave the structural space and colon as in the marker.
  Measure actual pool sizes early. The normal build still defaults to identity until insertion.
- **Open:** movie voices, branch-dependent portrait layouts, final formatted labels and command
  strip contrast. Test again with real English. The system load dialog shows the same title as PARAM.SFO.
  The Sony XMB and real hardware are untested.
- **Open bugs:** no known marker clipping. Check the command art in `work/qa/marker/command.ppst`
  during graphics work. The last command labels extend past the colored backing.
- **Waiting on the user:** nothing blocking. Non-blocking: keyboard input in the windowed emulator (`tools/ppsspp/`)
  is unverified, because testing it takes over the screen; the headless pipeline does not depend on it.
