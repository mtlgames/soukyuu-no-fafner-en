# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 9. Release: ready to start. Phases 0-8 passed (2027-01-01).
- **Done:** phases 0-5 as recorded in `docs/re/` (archives, text, graphics), `docs/boxes.tsv` (measured boxes),
  `tools/debug/` (warp, save editor, string viewer) and `tests/`.
  Phase 6: all 8,120 entries in `script/` have English. Codex read every line as it stands now (`batches.py coverage`,
  reports in `work/review/`), and every chapter in story order (`work/qa/story/`). After any text edit run
  `tools/review.py batch NAME=todo` (a new NAME each time) and `tools/review.py story`, or the phase 6 check fails. It also
  fails while a Critical or Important batch finding is open: change the line, or have `NAME=todo` judge it again. A
  finding can't be waived in a doc. Repeated battle barks share one translation (`batches.py` twins). English is stored
  without line breaks: `tools/layout.py` wraps it, for the check and for the build.
  60 textures redrawn (`tools/gfx.py`, `gfx/out/`), checked against `gfx/survey.tsv`; what stays Japanese and why:
  `docs/re/graphics.md`.
  Movies: English credits and logo in `OPENING`, `ENDING_A`, `ENDING_B`, subtitles in `MOV_01`, the only story movie with
  speech (`tools/movies.py`, `gfx/credits.tsv`, `gfx/subtitles.tsv`; the PMFs are rendered to `work/movies/`).
  Phase 7: `build.py` puts in text, font, textures (every copy) and 4 movies; `tools/insert_check.py` checks the built disc.
  Phase 8: `tools/tour.py` warps through every menu, stage, chapter card, ending, save dialog and story line; the sheets
  were judged by a read-only reviewer (`docs/visual-qa-brief.md`). `tools/qa_check.py` is the check: boot smoke, the four
  movies played to their end in the game (`tools/movie_check.py`), 493 sheets passed, 8,035 of 8,120 strings seen in the
  game and a reason for each of the other 85 (`docs/text_unshown.tsv`), centred boxes. It needs the tour of the current
  build in `work/qa/`; after a change to text or graphics, run `tools/tour.py` and the review again.
- **Next:** phase 9: `tools/release.py` from the skill's `assets/release.py`, READMEs, patch and zip.
- **Open:** emulator runs wait for a free slot when other projects are testing; `EMU_SLOTS=28` in the environment widens the
  pool. The Sony XMB (save titles, PARAM.SFO) and real hardware are untested. Any edit to `tools/movies.py`, `tools/pmf.py` or
  their tables marks the movies stale, and a full render takes about 20 minutes. Known blemishes: `ENDING_B` frames
  1600-1950 (patchy refill where the photo cards move), `OPENING` 712-800 (the flying logo is plain blue with slightly
  jagged edges) and 1030-1050 (dissolve).
- **Open bugs:** none known.
- **Waiting on the user:** nothing blocking. Non-blocking: keyboard input in the windowed emulator (`tools/ppsspp/`)
  is unverified, because testing it takes over the screen; the headless pipeline does not depend on it. Readings of some
  staff names in `gfx/credits.tsv` (everyone but the voice cast and Yamanobe, Hirai, Washio, Nakanishi, Chino) are the
  most usual ones, not confirmed.
