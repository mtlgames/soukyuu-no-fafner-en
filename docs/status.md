# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 7. Insert, fit, check: ready to start. Phases 0-6 passed (2026-12-30).
- **Done:** phases 0-5 as recorded in `docs/re/` (archives, text, graphics), `docs/boxes.tsv` (51 measured boxes),
  `tools/debug/` (warp to 51 scenes, save editor, string viewer) and `tests/`.
  Phase 6: all 8,120 entries in `script/` have English (`batches.py lint`: 0 problems). Codex read every line as it stands
  now, menus included (`batches.py coverage`, reports in `work/review/`), and every chapter in story order: all 15 `ok` in
  its own words (`work/qa/story/`). All findings fixed, except the waived Minors in `docs/polish.md`. After any text edit run
  `tools/review.py batch NAME=todo` (a new NAME each time) and `tools/review.py story`, or the phase 6 check fails. It also
  fails while a Critical or Important batch finding is open: change the line, or have `NAME=todo` judge it again. A
  finding can't be waived in a doc. Repeated battle barks share one
  translation (`batches.py` twins). English is stored without line breaks: `tools/layout.py` wraps it, for the check and for
  the build. Equipment slots have their full names (Right Hand): the longest pair, 31 letters, fits in both panels in game.
  60 textures redrawn (`tools/gfx.py`, `gfx/out/`), checked against `gfx/survey.tsv`; what stays Japanese and why:
  `docs/re/graphics.md`.
  Movies: English credits and logo in `OPENING`, `ENDING_A`, `ENDING_B`, subtitles in `MOV_01`, the only story movie with
  speech (`tools/movies.py`, `gfx/credits.tsv`, `gfx/subtitles.tsv`; the PMFs are rendered to `work/movies/`).
  Pilot build with the English booted: dialogue, equipment list, battle and interval talk read correctly.
- **Next:** phase 7. `tools/english.py` puts in text and font only: add the textures (`gfx.encode`, every copy in FILESET,
  BTLCHR and the archives) and the movies (`movies.replacements()`). Then the one-command check: `batches.py lint`, control
  codes, `romdiff.py` against allowed ranges. Set phase 7's `check` in `docs/status.json`.
- **Open:** the redrawn dojo (`bg_tat_gym`, `end_sak`) and the 8 px lettering were checked as encoded textures, not yet in
  the game. Branch-dependent portrait layouts, final formatted labels ("Discarding %s and %s" with the longest names) and
  command strip contrast need a look with real English. The system load dialog shows the same title as PARAM.SFO.
  The Sony XMB and real hardware are untested.
  Movies are checked as decoded frames, not yet in the game. Any edit to `tools/movies.py` or its tables marks them stale,
  and a full render takes about 20 minutes. Known blemishes: `ENDING_B` frames 1600-1950 (patchy refill where the photo
  cards move), `OPENING` 712-800 (the flying logo is plain blue with slightly jagged edges) and 1030-1050 (dissolve).
- **Open bugs:** the last command labels extend past the colored backing (`work/qa/marker/command.ppst`).
- **Waiting on the user:** nothing blocking. Non-blocking: keyboard input in the windowed emulator (`tools/ppsspp/`)
  is unverified, because testing it takes over the screen; the headless pipeline does not depend on it. Readings of some
  staff names in `gfx/credits.tsv` (everyone but the voice cast and Yamanobe, Hirai, Washio, Nakanishi, Chino) are the
  most usual ones, not confirmed.
