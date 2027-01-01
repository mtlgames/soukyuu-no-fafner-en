# Graphics-text survey

Method (phase 1): static sweep of every unique `.gim`/`.png` (`tools/gfxsheets.py`, 1,063 textures) read by three
reviewers; embedded GIMs in `.gmo` (19 viewed) and `.gfp` portraits (placeholders found by colour count, so a
full-colour portrait with lettering would be missed); one movie frame every 3 s. The marker tour confirmed that
the title tabs, interval map plate, save icon, logo and three result headings remain graphic text. In contrast,
the album captions, track titles, menu choices, field labels and weapon notices took IDs. Check all graphics
again in phase 8. Paths are under `data/` in the unpacked archives; every copy of a texture
(FILESET, BTLCHR, gfp) must get the replacement.

## Japanese: redraw (D5)
| Where | Text |
|---|---|
| `menu/title/ti_men0..7` | title menu: ニューゲーム, アドバンスモード, 続きから, サウンド設定, おまけ, アルバム, BGM再生, フリープレイ |
| `menu/title/omke_00,01,02,06,09` | アルバム, BGM再生, フリープレイ, おまけ, サウンド設定 |
| `menu/title/ti_logo`, `extra/back.png`, `extra/icon.png`, `extra/icon0.png`, `PSP_GAME/ICON0.PNG` | logo 蒼穹のファフナー (some with "Dead Aggressor"); D5: keep only if there is no official English logo |
| `menu/title/ti_copy` | © XEBEC・竜宮島役場 © BANDAI 2005 |
| `menu/rat/imit_bk00..05` | map name plates: 竜宮島, アルヴィス, ブルク, シェルター, デビルレイ, 新国連軍基地 |
| `menu/rat/imit_bk06` | logo |
| `menu/*/cp_00`, `cp_00_a` .. `cp_13_a` | chapter cards: 第 話, 楽園, 戦場, リンドブルム, 戦友, 新手, 出発, 罠, 廃墟, 強襲, ザイン, 帰還, 終焉, 故郷, 飛翔 |
| `menu/*/cp_01_b` | ひらがな, 12 copies (looks like a placeholder ruby) |
| `menu/result/rslt_02..04` | ファフナー損害, 竜宮島被害, 敵撃破数 |
| `battle/interface/2d/areagai0` | 作戦エリア外 warning |
| `CHARA:data/character/bg_school_room, bg_tat_bath, bg_tat_gym, bg_tat_town_2, end_sak` | signs, posters, scrolls in background art (要流, 菓子・玩具 西尾商店; rest unreadable at sheet size) |
| `CHARA:data/character/*.gfp` frame at offset 0x20 (scst_nml_fpc, sfmi_fem_fav, smya_{agm,fem,hpm,nmh,sdm,spm}_ffc, stba_fem_fav, syki_{fem,sdm}_fav) | unfinished-expression placeholders: mood, character name, 正面. Unknown whether any scene shows them |

### Redrawn in phase 6 (`tools/gfx.py`, results in `gfx/out/`)
`gfx/survey.tsv` lists every texture above by path, as redraw or keep. `gfx.py --check` compares it with `gfx/out/`:
missing, extra, outdated or unencodable redraws fail. A newly found texture gets a row there first. What stays as it is:
- `bg_school_room`, `bg_tat_bath`: the posters are a few pixels high, no legible character.
- 16 `.gfp` portraits of exactly 131,824 bytes (scst_nml_fpc, sfmi_fem_{fav,fpc}, smya_{agm,fem,hpm,nmh,nml,sdh,sdm,spm}_ffc,
  stba_fem_fav, syki_{fem,sdm}_{fav,fpc}) are stick-figure dummies. The stage scripts load portraits by name
  (`mya_agm_fav` is in all 14) and none names a dummy, so no scene can show one.

Not a straight translation:
- `bg_tat_gym` and `end_sak` show the same dojo. Only the plaque 要流 can be read. The scroll and the numbered list are
  mock calligraphy, so their English is invented and the same in both: "A calm mind, a steady hand." and three dojo rules.
- `cp_NN_b` (kana placeholder) is blanked: the chapter card draws its number with the font.

## Movies (`DATA/MOVIE`)
- `OPENING.PMF`, `ENDING_A.PMF`, `ENDING_B.PMF`: Japanese staff credits (and cast, in the endings) burned in; D3: English.
- `MOV_00..07`: no lettering in the sampled frames.
- Voice: the ATRAC3+ track is private stream 1 (0xBD). Extracted and run through faster-whisper large-v3 in phase 6: only
  `MOV_01` has speech (two lines, 28.5 to 36.4 s, `gfx/subtitles.tsv`). `MOV_00` and `MOV_02..07` are music and effects.
- `tools/movies.py` makes the English movies from `gfx/credits.tsv` and `gfx/subtitles.tsv`. Re-encoded frames keep the
  original sequence parameters (`pmf.conform`): a movie that mixes two sets reads fine in ffmpeg but freezes in the game.
  `tools/movie_check.py` plays each one in the game to its end.

## Already English (no work; fonts to match)
HUD labels and weapon/target name plates (`battle/interface/2d`), NOW LOADING, mission banners (MISSION COMPLETE,
GAME OVER), RESULT, RANK and rank letters, OPERATION, SOUND VOLUME, MOVIE badge, unit numbers on models,
company logos.
