# Decisions

The user's rulings on scope, style and trade-offs, newest last. Read before asking the user anything; if a later
decision replaces one, mark the old one "replaced by D<n>" instead of deleting it. Binding term spellings live in
`glossary.md`; this file holds the why.

| # | Date | Question | Options offered | Decision and reason |
|---|---|---|---|---|
| D1 | 2026-12-29 | Honorifics and name order | keep (-san), drop; JP or Western order | Keep honorifics; Western order, given name first (owner's standing answers for unattended runs, as D2, D3, D5-D7) |
| D2 | 2026-12-29 | Romanization source for names | official, earlier patch, Hepburn | Official English names where they exist, else an earlier fan patch, else Hepburn without macrons |
| D3 | 2026-12-29 | Credits | stay Japanese, translate | English |
| D4 | 2026-12-29 | Abbreviations | engine work first (default), abbreviate | Skill default, not asked: full names and terms, engine work before shortening |
| D5 | 2026-12-29 | Graphics text left in Japanese | none (default), list | Translate all of it (titles, menus, banners, cards); the original Japanese logo stays only if it has no official English version |
| D6 | 2026-12-29 | Specs and plans | need approval, pre-approved | Pre-approved; keep going through checkpoints, report at the end |
| D7 | 2026-12-29 | Saves or savestates the user has | provide, none | None; build the debug tool as usual |
| D8 | 2026-12-29 | Review agent | claude, codex, opencode, antigravity | codex, run through the skill's `scripts/review_agent.py`; a harness setting wins over this row |
| D9 | 2026-12-29 | Release | publish, stop before | Unattended runs end at a built and verified zip: no GitHub release, no change of repo visibility |
| D10 | 2027-01-01 | Patch carry limit (`MAX_CARRY_MB` in `tools/release.py`) | keep 16 MB (lower movie quality / drop movie redraws), raise to 22 MB | Raise `MAX_CARRY_MB` to 22 MB (sensible default under D3/D5/D6, noted for owner review in `docs/status.md`). `patchaudit.py` reports 19.2 MB carried total with 0 MB verbatim original data and a signed EBOOT: 16.2 MB is the 4 translated PMF movies (only changed GOPs re-encoded: `ENDING_B` 7.5 MB, `OPENING` 4.6 MB, `ENDING_A` 3.4 MB, `MOV_01` 0.7 MB) and only 3.0 MB is EBOOT/scripts/textures/font |
| D11 | 2027-01-01 | Publish v1.0 | - | The user asked to publish, then clean up: GitHub release v1.0 and the repo made public |
