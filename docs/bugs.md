# Playtest bugs

Turn-by-turn agent playtest reports on the release candidate (`build/fafner_en.iso`, SHA-1
`ba68a1f857443719b6327cb8489073150a9ddeec`), covering all 14 stages (both routes), Tactical Briefings, 3D battle &
pause menu, Result screen, Game Over, Interval map (with Save/Load), Endings A & B (with clear save), Extras
(Album, Music Player, Free Play), and Sound Settings.

## 2027-01-01 - Release candidate playtest (all chapters and modes)

Sessions & reports were under `work/playtest/` (deleted in the cleanup after the v1.0 release; the rulings below stand):
- `pt_ch01` (`pt_ch01_report.md`, steps `0000`–`0067`): cold boot -> Opening, Title, Sound Settings, New Game, Chapter 1
  prologue, weapon unlocks, Tactical Briefing, Mark Elf launch, 3D battle (3rd- & 1st-person HUD) & Battle Pause menu.
- `pt_s02`, `pt_s03`, `pt_s04` (`pt_ch02_04_report.md`): Stages 2–4 prologues -> Tactical Briefings (Intel, Objectives,
  Equipment, Wingmen).
- `pt_s05`, `pt_s06`, `pt_s07` (`pt_ch05_07_report.md`, plus `pt_s05` steps `0029`–`0038`): Stages 5–7 prologues ->
  Tactical Briefings (Intel, Objectives).
- `pt_s08`, `pt_s09`, `pt_s10`, `pt_brief` (`pt_ch08_10_report.md`): Stages 8–10 prologues -> Tactical Briefings, plus
  full-weapons Tactical Briefing pass across all 6 submenus and all 8 wingmen.
- `pt_s11`, `pt_s12`, `pt_s13`, `pt_s14` (`pt_ch11_14_report.md`): Stages 11–14 (Routes A & B) prologues -> Tactical
  Briefings.
- `pt_enda`, `pt_enda2`, `pt_endb`, `pt_int`, `pt_int_maya`, `pt_omake`, `pt_result`, `pt_gameover`
  (`pt_end_misc_report.md`): Endings A & B epilogues & clear save, Interval map (Shoko, Maya, Tsubaki, Save/Load, Next
  to Stage 2), Extras (all 26 Album items, 11 Music Player tracks, 14 Free Play operations), Sound Settings, Result
  screen, and Game Over (`Retry`, `Easy`, `Title`).

### Triage

- [x] `pt_ch01` step 0052 - text - Developed Railgun popup (`"Fits the right arm"` missing trailing period) - ruled not a
  bug: `eboot_aa6a4` ends with `"Fits the right arm."` in `script/eboot.json` and the period renders right against the
  final stroke of `m` (already verified at 4x in phase 8 and noted in `docs/visual-qa-brief.md`).
- [x] `pt_ch01` step 0064 - text - Chapter 1 pre-battle 3D intro (`"A voice...  inside my head?"` extra space) - ruled
  not a bug: `s01_38d0` has a single space (`"A voice... inside my head?"`); the apparent width is the game's fixed-width
  half-width font spacing around the ellipsis, space, and `i`.
- [x] `pt_ch01` step 0058 / `pt_s03` step 0017–0018 / `pt_brief` step 0007–0010, 0012 / `pt_s11` step 0013 - wording -
  Equipment menu empty slots show `"Unequip"` - waived (matches original JP): the game reuses `eboot_bf65c`
  (`装備解除`) for both the weapon-0 picker action and empty-slot status (`右手：装備解除` in
  `work/qa/tour_jp/sheets/scene_equip0/00.png`).
- [x] `pt_ch01` step 0048 - wording - Chapter 1 mission briefing (`"Sphinx Type / A."` split across lines) - waived:
  `s01_2d98` uses `tools/layout.py`'s balanced 2-line wrap (33 / 33 chars); kept consistent with the rest of the script.
- [x] `pt_s05` step 0024 - wording - Stage 5 bathhouse dialogue (`"Huh? Why are Kenji and Mamoru coming? ...?"`) -
  waived (matches original JP): `s05_21fc` is `え？なんで剣司と衛が？{br}……？` (literal question followed by puzzled
  ellipsis-question).
- [x] `pt_brief` step 0015 - wording - Wingmen status card (`"Melee :Melee"` on Michio Hino / Canon Memphis) - waived
  (matches original JP): both `eboot_aaba0` (weapon name) and `eboot_ae900` (type tag) are `格闘` in the original
  (`格闘 ：格闘` in `work/qa/tour_jp/sheets/scene_wingman7/00.png`).
- [x] `pt_int` step 0011–0013 - text - PSP Save / Load dialog (`"Battlefield (Stage Title)"`) - ruled not a bug
  (matches original JP): `eboot_b1c58`..`eboot_b219c` faithfully translate the three JP save-point phase labels
  `(ブリーフィング)` -> `(Briefing)`, `(インターバル)` -> `(Interval)`, and `(ステージタイトル)` -> `(Stage Title)`,
  indicating the save resumes at the next stage's title card.
- [x] `pt_int` step 0014 - wording - Interval System menu (`"Return to the title?"`) - waived: `eboot_b30d0`
  (`タイトルへ戻りますか？`) is clear in context beneath `Return to Title` and passed phase 6 review.
