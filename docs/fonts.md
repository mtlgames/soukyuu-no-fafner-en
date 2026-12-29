# Fonts

Every font or glyph sheet the build reads ends up inside the released patch, so its licence must allow that. One row
per file; a font with no known licence doesn't go into a release.

The six families and Tiny5 are unmodified files from github.com/google/fonts, folder `ofl/<family>/`, checked by git blob
hash against commit d50d12f (2026-12-30). Only the variable fonts' file names differ. Each folder in `fonts/` holds its
`OFL.txt`. They are used to draw pictures (`tools/gfx.py`, `tools/movies.py`): no font file goes into the patch.

| File | Source (URL, version) | Licence | Redistributable in a patch | Used for | Changes made |
|---|---|---|---|---|---|
| `tools/insert.py:font` | Drawn for this project | Same as repository | yes | ASCII @ | 18×17 ink in one 24×24 cell |
| `fonts/playfairdisplay/PlayfairDisplay-wght.ttf` | google/fonts, 1.203 | SIL OFL 1.1 | yes | chapter cards | weight 900 |
| `fonts/crimsontext/CrimsonText-Bold.ttf` | google/fonts, 1.100 | SIL OFL 1.1 | yes | title menu, logo subtitle, dojo plaque and scroll, movie credits and subtitles | none |
| `fonts/sairasemicondensed/SairaSemiCondensed-Bold.ttf` | google/fonts, 0.072 | SIL OFL 1.1 | yes | headings, results, map plates, copyright line, dojo rules | none |
| `fonts/sairaextracondensed/SairaExtraCondensed-Bold.ttf` | google/fonts, 0.072 | SIL OFL 1.1 | yes | OUT OF AREA, shop sign | none |
| `fonts/cinzel/Cinzel-wght.ttf` | google/fonts, 2.000 | SIL OFL 1.1 | yes | FAFNER in the logo | weight 900 |
| `fonts/pirataone/PirataOne-Regular.ttf` | google/fonts, 1.001 | SIL OFL 1.1 | yes | "Dead Aggressor" in the logo | none |
| `fonts/tiny5/Tiny5-VF.ttf` | google/fonts, 2.007 | SIL OFL 1.1 | yes | lettering under 12 px (shop sign, dojo rules), unsmoothed at 8 px | none |

The remaining text glyphs come from the player's verified disc: the build reads both copies of
`data/extra/fontlist.fnt` locally. No glyph sheet extracted from the game is checked in.
