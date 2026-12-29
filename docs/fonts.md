# Fonts

Every font or glyph sheet the build reads ends up inside the released patch, so its licence must allow that. One row
per file; a font with no known licence doesn't go into a release.

| File | Source (URL, version) | Licence | Redistributable in a patch | Used for | Changes made |
|---|---|---|---|---|---|
| `tools/insert.py:font` | Drawn for this project | Same as repository | yes | ASCII @ | 18×17 ink in one 24×24 cell |

The remaining glyphs come from the player's verified disc. The build reads both copies of
`data/extra/fontlist.fnt` locally. No external font or extracted sheet is checked in.
