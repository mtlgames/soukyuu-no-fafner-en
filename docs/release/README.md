# Soukyuu no Fafner: Dead Aggressor (PSP) - English Patch v{VERSION}

Unofficial English fan translation of **Soukyuu no Fafner: Dead Aggressor** (蒼穹のファフナー, PSP, Bandai,
ULJS-00006).

This archive contains the xdelta3 patch only. Do not distribute pre-patched ROMs or ISOs.

## Translation status

| Part | Status |
|---|---|
| Dialogue and story | Translated (all 14 stages, both routes, intervals, battle chatter and endings) |
| Menus and system messages | Translated (title, briefings, Intel, gear, Extras, save titles, XMB title; PSP firmware dialogs follow console language) |
| Title screen, graphics with text | Translated (60 textures redrawn; only tiny illegible background posters and 16 unused dummy portraits stay untouched) |
| Movies and credits | Translated (`OPENING`, `ENDING_A`, `ENDING_B` credits & logo in English; `MOV_01` English subtitles) |

## Checksums

- **Base ISO (unmodified Japanese UMD dump, ULJS-00006):**
  `{BASE}` (MD5 `e96fef08b55a79aa62e31de1af80fedf`)
- **Patched ISO (v{VERSION}):**
  `{PATCHED}`

## How to patch

Apply `Soukyuu_no_Fafner_EN_v{VERSION}.xdelta` to your unmodified Japanese ISO using xdelta3 or Delta Patcher:

```sh
xdelta3 -d -s "Soukyuu no Fafner.iso" Soukyuu_no_Fafner_EN_v{VERSION}.xdelta fafner_en.iso
```

- **Cold boot required:** always start the patched ISO from a cold boot (or load a Memory Stick in-game save). Do not
  load emulator savestates from the Japanese ISO or an earlier version of this patch.
- **Japanese button layout:** Circle = Confirm, Cross = Cancel.

## Compatibility & known issues

- **Tested in PPSSPP only** (PPSSPPHeadless QA fork qa-4, default PSP-1000 settings, signed `~PSP` EBOOT, no texture
  packs or cheats). Real PSP / PS Vita (Adrenaline) hardware and the Sony XMB (save titles, `PARAM.SFO`) have not been
  tested yet.
- Minor movie-redraw blemishes: `ENDING_B` frames 1600-1950 (patchy refill behind moving photo cards), `OPENING` frames
  712-800 (plain blue flying logo with slightly jagged edges) and 1030-1050 (dissolve).
- The epilogue caption `"A Few Days After the Battle"` sits 6 px left of centre (27 letters on a fixed 12 px grid).
- Readings of some secondary staff names in the movie credits are standard readings rather than verified romanizations.

## Credits & licence

- Unofficial fan translation by Minh-Nhat Ton-That (`mtlgames`), made with extensive AI assistance (Claude, Codex,
  Gemini). Source and tools: https://github.com/mtlgames/soukyuu-no-fafner-en (MIT licence).
- Fonts used for redrawn textures and movie credits/subtitles: Playfair Display, Crimson Text, Saira Semi Condensed,
  Saira Extra Condensed, Cinzel, Pirata One, Tiny5 (SIL OFL 1.1).
- *Soukyuu no Fafner: Dead Aggressor* is (c) XEBEC, Tatsumiyajima Yakuba and Bandai. This project is not affiliated
  with them. Report bugs at https://github.com/mtlgames/soukyuu-no-fafner-en/issues.
