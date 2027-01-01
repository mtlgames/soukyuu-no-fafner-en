# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 8. QA in the emulator: ready to start. Phases 0-7 passed (2026-12-30).
  Phase 7: `build.py` puts in text, font, 60 textures (every copy) and 4 movies; `tools/insert_check.py` checks the
  built disc (81 files in 106 places, nothing else changed). Boot smoke of that build passed.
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
  Phase 7 review findings fixed (2026-12-30): weapon types and names fit the Intel rows; three fixed-size string
  copies that truncated English patched (`docs/re/text.md`); discard notice reworded and lint measures every `%s`
  label with the longest names; the gate compares the raw disc, reads back the signed EBOOT, every final pointer and
  runs `jp_left.py`; `check.py` runs lint.
  Second phase 7 review fixed (2027-01-01): Wingman panel (`0x45840`) names and Durability value no longer overlap
  (checked in game on Mamoru and Michio, from Wingmen and from Intel); the gate runs `boxes.py` on the final English
  (needs the marker shots from `tools/marker_check.py`); the save-error messages no longer glue the KB count to the text.
- **Next:** phase 8 (see Open for what to look at first).
- **Open:** the redrawn dojo (`bg_tat_gym`, `end_sak`) and the 8 px lettering were checked as encoded textures, not yet in
  the game. Branch-dependent portrait layouts and command strip contrast need a look with real English.
  5px weapon names in the Intel panel: judge legibility in the tour. The system load dialog shows the same title as PARAM.SFO.
  The Sony XMB and real hardware are untested.
  Movies are checked as decoded frames, not yet in the game. Any edit to `tools/movies.py` or its tables marks them stale,
  and a full render takes about 20 minutes. Known blemishes: `ENDING_B` frames 1600-1950 (patchy refill where the photo
  cards move), `OPENING` 712-800 (the flying logo is plain blue with slightly jagged edges) and 1030-1050 (dissolve).
- **Open bugs:** the last command labels extend past the colored backing (`work/qa/marker/command.ppst`).
- **Waiting on the user:** nothing blocking. Non-blocking: keyboard input in the windowed emulator (`tools/ppsspp/`)
  is unverified, because testing it takes over the screen; the headless pipeline does not depend on it. Readings of some
  staff names in `gfx/credits.tsv` (everyone but the voice cast and Yamanobe, Hirai, Washio, Nakanishi, Chino) are the
  most usual ones, not confirmed.
