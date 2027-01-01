# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 9. v1.0 published 2027-01-01, repo public:
  https://github.com/mtlgames/soukyuu-no-fafner-en/releases/tag/v1.0 (all phases 0-9 passed).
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
  Phase 9: agent playtesters played all 14 stages (both routes), Tactical Briefings, 3D battle & pause menu, Result,
  Game Over, Interval (with Save/Load), Endings A & B (with clear save), Extras, and Sound Settings on the release
  candidate (`build/fafner_en.iso`, SHA-1 `ba68a1f857443719b6327cb8489073150a9ddeec`), with every report line verified
  and ruled in `docs/bugs.md`. 4 page screenshots committed in `docs/screenshots/`, `README.md` and
  `docs/release/README.md` completed with base ROM hashes, and `python -X utf8 tools/release.py --version 1.0 --force`
  passed all gates (`build`, `tests`, `smoke`, `jp_left`, `qa_gate`, `page_shots`, `textcover`, `boxes`, `polish`,
  `readme`, `debug_off`, `xdelta3` patch, re-apply byte-exact verify, `patchaudit.py` ok at 19.2 MB carried / 0 MB
  verbatim) producing `release/Soukyuu_no_Fafner_EN_v1.0.zip` (patch + README only).
- **Next:** player bug reports (`gh issue list --label bug`). The disk was cleaned after the release: before building,
  run Unpack (AGENTS.md), fetch xdelta3 again (`fetch_emu.py`) and allow about 20 minutes for the movie render.
- **Open:** emulator runs wait for a free slot when other projects are testing; `EMU_SLOTS=28` in the environment widens the
  pool. The Sony XMB (save titles, PARAM.SFO) and real hardware are untested. Any edit to `tools/movies.py`, `tools/pmf.py` or
  their tables marks the movies stale, and a full render takes about 20 minutes. Known blemishes: `ENDING_B` frames
  1600-1950 (patchy refill where the photo cards move), `OPENING` 712-800 (the flying logo is plain blue with slightly
  jagged edges) and 1030-1050 (dissolve).
- **Open bugs:** none known (see `docs/bugs.md` for playtest triage).
- **Waiting on the user:** nothing blocking. Non-blocking: D10 in `docs/decisions.md` raised `MAX_CARRY_MB` in
  `tools/release.py` from 16 MB to 22 MB for the 4 translated PMF movies (16.2 MB of 19.2 MB carried; 0 MB verbatim);
  confirm if you want a tighter cap. Keyboard input in the windowed emulator (`tools/ppsspp/`) is unverified, because
  testing it takes over the screen; the headless pipeline does not depend on it. Readings of some staff names in
  `gfx/credits.tsv` (everyone but the voice cast and Yamanobe, Hirai, Washio, Nakanishi, Chino) are the most usual ones,
  not confirmed.
