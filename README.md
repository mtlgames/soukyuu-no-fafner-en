# Soukyuu no Fafner: Dead Aggressor English translation

Unofficial English fan translation of **Soukyuu no Fafner: Dead Aggressor** (蒼穹のファフナー, PSP, Bandai,
ULJS-00006): the source text, redrawn graphics, movie assets and tools that build the patch.

This repository holds no game data you can play; you need your own unmodified dump of the Japanese UMD.

**Found a bug?** [Report it](../../issues/new/choose): untranslated text, typos, overflow, crashes. Attaching a savestate
or save folder helps most.

## Translation status

| Part | Status |
|---|---|
| Dialogue and story | Translated (all 14 stages, both routes, intervals, battle chatter and endings; 8,120 strings) |
| Menus and system messages | Translated (title, briefings, Intel, gear, Extras, save titles, XMB title; PSP firmware dialogs follow console language) |
| Title screen, graphics with text | Translated (60 textures redrawn: logo, title menu, chapter cards, map plates, results, battle warning, dojo/shop signs; only tiny illegible background posters and 16 unused dummy portraits stay untouched) |
| Movies and credits | Translated (`OPENING`, `ENDING_A`, `ENDING_B` credits & logo in English; `MOV_01` English subtitles) |

Progress and notes: `docs/status.md`.

## Applying the patch

Apply the `.xdelta` patch from a release zip to a clean, unmodified dump of the Japanese ISO using
[xdelta3](https://github.com/jmacd/xdelta) (or Delta Patcher):

```sh
xdelta3 -d -s "Soukyuu no Fafner.iso" Soukyuu_no_Fafner_EN_v1.0.xdelta fafner_en.iso
```

- **Base ROM (Japan, ULJS-00006, Redump):**
  - Size: `421,134,336` bytes
  - CRC32: `7B90BCEC`
  - MD5: `e96fef08b55a79aa62e31de1af80fedf`
  - SHA-1: `546d3b14fc76ef8535483919b5f353bb355fe732`
- **Cold boot:** always boot the patched ISO cold (or load an in-game Memory Stick save). Do not load savestates created
  on the Japanese ISO or an earlier patch version, as savestates hold old pointers and VRAM.
- **Emulator / hardware:** tested in **PPSSPP** only (PPSSPPHeadless QA fork qa-4, default PSP-1000 settings, signed
  `~PSP` EBOOT, no texture packs or cheats). Real PSP / PS Vita (Adrenaline) hardware and the Sony XMB (save titles,
  `PARAM.SFO`) have not been tested yet.

## Known issues

- Minor movie-redraw blemishes: `ENDING_B` frames 1600–1950 (patchy background refill behind moving photo cards),
  `OPENING` frames 712–800 (flying logo is plain blue with slightly jagged edges) and 1030–1050 (dissolve).
- The epilogue caption `"A Few Days After the Battle"` sits 6 px left of centre (27 characters on a fixed 12 px
  half-width grid).
- Readings of some secondary staff names in the movie credits (`gfx/credits.tsv`) use standard readings and are not
  independently verified.
- Tested in PPSSPP only; real PSP/Vita hardware and Sony XMB are unverified.

## What's here

| Path | What it is |
|---|---|
| `build.py` | Builds `build/fafner_en.iso` from your dump. |
| `script/`, `tbl/` | Japanese source and English translation fields, plus source encoding tables. |
| `gfx/`, `fonts/` | Graphics survey, movie credit/subtitle tables, redrawn PNGs and SIL OFL fonts (`docs/fonts.md`). |
| `glossary.md` | Binding names, terms and style rules. |
| `tools/` | Python tools for building, checking, QA touring, debugging and releasing. |
| `tests/` | pytest suite. |
| `docs/re/` | Reverse-engineering notes. |
| `docs/decisions.md`, `docs/status.md`, `docs/status.json` | Rulings with their reasons; current progress and open bugs; phase checks. |
| `docs/fonts.md` | Fonts used and their licences. |
| `AGENTS.md` | Instructions for coding agents (`CLAUDE.md` points to it). |

## Build your own patched ROM

Needs Python 3.12+ with `pyeboot`, `pytest`, `Pillow`, `numpy`, `opencv-python`, and `ffmpeg` (for rendering the
movies), plus your own dump of the Japanese game.

```sh
git clone https://github.com/mtlgames/soukyuu-no-fafner-en
cd soukyuu-no-fafner-en
python -m pip install pyeboot==0.3.0 pytest pillow numpy opencv-python
# copy your dump to: rom/Soukyuu no Fafner.iso
#   (421134336 bytes, SHA-1 546d3b14fc76ef8535483919b5f353bb355fe732; the build refuses any other dump, see rom.sha1)
python -X utf8 build.py                                # -> build/fafner_en.iso
python -X utf8 tools/check.py                          # tests
```

## Support

If you enjoy this translation, you can support my work on Ko-fi:

[![Support me on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/minhnhattonthat)

## Credits & licence

- **Tools & English translation:** Minh-Nhat Ton-That (`mtlgames`), MIT licence.
- **Fonts:** Playfair Display, Crimson Text, Saira Semi Condensed, Saira Extra Condensed, Cinzel, Pirata One and Tiny5
  (Google Fonts, SIL OFL 1.1; see `docs/fonts.md`).
- The original Japanese text is Bandai's and is included only so the translation can be checked against it.
  *Soukyuu no Fafner: Dead Aggressor* is (c) XEBEC, Tatsumiyajima Yakuba and Bandai; this project is unofficial and not
  affiliated with them. Do not share pre-patched ROMs.
- The translation was made with extensive AI assistance (Claude by Anthropic, Codex by OpenAI, Gemini by Google).
  Corrections are very welcome.
