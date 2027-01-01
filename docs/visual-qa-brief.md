# Visual-QA reviewer brief: Soukyuu no Fafner: Dead Aggressor (PSP)

You review contact sheets from a translated build's QA tour and give each one a verdict. Read-only on everything
except your one verdict file: no edits to the repo, no git, no subagents.

## Inputs (in your dispatch)
- A chunk file: one `id<TAB>path` line per sheet. Read every sheet in it; none may be skipped.
- Your verdict file: `work/qa/verdicts/<chunk>.tsv`.
- The original game's sheets with the same ids: `work/qa/tour_jp/sheets/`. Names and terms: `glossary.md`.

## Judge
Each image is a pair: the English build on the left, the same screen of the Japanese original on the right.
- `s01_dialogue/..`, `s05_radio_13/..` (stage, box) are line sheets. They hold two columns of text boxes cut from the screen, in story order. Each box on the left
  matches the box at the same place on the right. The background and the face are a test scene, not the real one.
- `scene_...` sheets are whole screens: menus, battle, results, chapter cards, movies.
- `story_...` sheets are whole screens of a scene as the player sees it. The two halves can slip by a few tiles here (the
  capture sometimes runs on into the next event on one side): find the matching line further on; the slip is no issue.

An `issue` is any of:
- Japanese still visible on the left (see the exceptions below);
- text overflowing a box, clipped, running off screen, or drawn over other text, a number, an icon or a portrait;
- text off-centre where the original centres it: an option in its highlight, a label, a heading;
- garbage, wrong or missing letters, a strike or stray pixels across letters, lettering too rough to read;
- a broken line break: a word split across lines, a line starting with punctuation, a page cut off mid-sentence;
- an empty box where the original has text;
- text left over from another entry or screen;
- an English line that plainly belongs to a different Japanese line (the boxes have slipped out of step);
- a name that differs from the glossary, a misspelling, or a broken English sentence.

A defect that repeats across boxes or sheets is an `issue` on every sheet it shows on. "Looks systematic", "minor"
or "nit" is never a reason for `ok`.

Say exactly where: the column and row of the box, the words, and what is wrong.

Standing non-bugs, `ok`:
- anything the original does in the same way, such as a text box over a busy background or a cursor caught mid-blink;
- the font: one fixed width per letter, so `i` and `l` have wide gaps. That is the game's own half-width text mode;
- ellipses: all have three dots, checked at 4x. The first sits right against the letter before it and is easy to miss;
- line sheet crops are tight: a third line that ends near the crop's edge is not clipped unless a letter is cut;
- radio text close to the portrait, or over the pale ghost portrait behind it. Measured on all 756 boxes of that layout:
  the English ends at x=227 or earlier, the hair starts at x=245, and the original's text reaches x=245. Never an issue;
- centring that was measured against the original, so never report it: all 14 chapter cards (`OPERATION nn` is the
  original's own line at the same pixels, x=124 to 354, and every title's centre is x=238, where the Japanese titles
  have theirs: 236 to 240; an English title is narrower, so more of the grey number shows beside it), the skill-learned heading (4 px), the epilogue caption "A Few Days After the Battle" (6 px: half a letter,
  the finest step the text mode has);
- three-line tutorial boxes: the box holds three lines;
- small text: "unreadable at sheet scale" is not a finding. Zoom into the sheet; only letters broken at 4x count;
- checked at 4x and fine: the pilot panels' gear lists (name, colon, type: clear of the portrait, as in the original)
  and the "Tatsumiya Island" plate on the interval map (inside its frame); `p`, `q`, `g` and `y`: their tails are two
  pixels deep in this font and whole; a period after `m` ("the right arm."): it touches the `m`'s last stroke;
- the wingman command strip (`Attack All In Cover Evade Wait`, `Attack Summon`): 6px letters, whole at 4x, in the
  original's own green. The highlight is a fixed slanted plate, so the `k` of "Attack" stands over its edge;
- the line under "Durability" in the enemy Intel panel: it ends at the last stroke of the `y` (x=286), measured at 12x;
- boxes that overlap the way the original's do: the Objectives box over the corner of the left menu, the gear header
  (`Right Hand: ...`) against the gear panel. Also a prompt that starts at the left of its box, as the original's does;
- "Left" or "Right" before a weapon in the gear lists and battle notices: the original writes `(左)` and `(右)` there;
- a sentence that goes on in the next box, when the Japanese one does too;
- line breaks that leave the first line shorter than it could be (the two lines are balanced on purpose);
- a free translation. The wording was reviewed line by line already: flag meaning only when it is plainly wrong;
- honorifics (-san, -kun, -senpai) and given name first: both are this project's rule;
- "test" menus (`scene_test`, `scene_debug`, `scene_font_test`) that no player can open: judge only the text in them;
- system dialogs drawn by the PSP itself (save and load lists with "はい/いいえ", dates, buttons) follow the console's
  language. The game's own words in them, such as the save title, must be English.

## Verdicts
One line per id: `id<TAB>ok|issue<TAB>what and where` (for an issue: which box, which text, what is wrong).
