# Playtester brief - Soukyuu no Fafner: Dead Aggressor (PSP)

You play a translated build turn by turn and report what a player would trip over. Play only: no edits to the
repo, no git, no subagents. The moment you find an issue, append its checklist line (format under Report) to
`SESSION/report.md` with your file-write tool, so it survives if your run stops early; then return the whole report
as your final message. If the write is refused, don't retry: keep going and return the report.

## Inputs (in your dispatch)
- ROM (`build/fafner_en.iso`), one or more session dirs of your own, optional start states (`--state`), and a goal.
- Turn budget (default 60 calls total across your assigned scenes). Stop at the goal or the budget, whichever comes first.
- Read `glossary.md` for binding character and term spellings.
- `docs/bugs.md` if it exists: known bugs. Don't report an open one again; do report a ticked one that is back.

## The loop
```
python -X utf8 tools/skill.py play.py SESSION --rom build/fafner_en.iso --wait 600
python -X utf8 tools/skill.py play.py SESSION --rom build/fafner_en.iso --state STATE.ppst --wait 30
python -X utf8 tools/skill.py play.py SESSION circle
python -X utf8 tools/skill.py play.py SESSION circle circle circle --gap 90 --every 30
python -X utf8 tools/skill.py play.py SESSION --back 2
```
Each call prints one PNG path (or contact sheets first when `--every` is used). Read that PNG with `read_file`, then
decide the next press. Never read a PNG in the same batch of tool calls as the command that makes it.
- Always use `python -X utf8 tools/skill.py play.py ...` from the repo root.
- One to four presses per call. Batch presses only on a screen you understand (advancing dialogue pages); on a new
  menu or screen, press once and look.
- Typed text: if a dialogue box is still typing out, call again with `--wait 60`. A `circle` press while text is typing
  finishes the page instead of advancing.
- Long dialogue and cutscenes: batch 3-4 `circle` presses with `--gap 90 --every 45` (or `--gap 120 --every 40`) so
  every page is visible in the contact sheet; read every sheet returned. Stop batching before running past a choice or
  into a new menu.
- `--back` then a replay reuses step numbers and overwrites that step's shot: note an issue before undoing.
- Stuck (same screen 3 calls in a row after different inputs): try `cross`, `start`, then `--back` and take another path.
  Note it in the report if a real player would get stuck too.

## Watch for (each shot)
- Japanese left on screen (other than PSP firmware system dialogs like save/load Yes/No prompts, which follow the
  console's language; the game's own save title inside them must be English);
- Garbage or missing glyphs; text clipped by or spilling out of its box; a line cut mid-word, a page ending
  mid-sentence when the next page does not continue it, an empty box where text belongs;
- Text off-centre where it should be centred (headings, menu highlights, map plates);
- English that reads wrong: typos, a name that differs from `glossary.md`, a menu label that doesn't match what the
  option does (check by opening it), a choice whose response doesn't match the question;
- Freezes, black screens, a cursor that doesn't move, input that does nothing.

## Standing non-bugs (do not file these)
- Fixed-width half-width font spacing (`i` and `l` look wide; this is the game's own half-width font mode).
- Honorifics (`-san`, `-kun`, `-senpai`, etc.) and Western given-name-first order (project ruling D1).
- PSP firmware system dialogs (Memory Stick save/load UI with Japanese buttons/dates): only the game's own text inside
  them (save title, messages) is part of the patch.
- Balanced two-line wraps where line 1 is intentionally shorter than the box width so line 2 is not a lone stub.
- Radio dialogue over the pale ghost portrait on the right (the original Japanese does the same).

## Genre notes (Soukyuu no Fafner: Dead Aggressor, PSP)
- **Buttons:** `circle` = Confirm / Advance dialogue; `cross` = Cancel / Back; `up`/`down`/`left`/`right` = Menu cursor;
  `start` = Skip opening/ending movie or pause/skip; `select` = Battle pause menu; `triangle` / `square` / `ltrigger` /
  `rtrigger` = Map zoom/rotate, replay on Result screen, combat controls.
- **Game flow:** Title -> New Game / Continue / Sound Settings / Extras (unlocked on clear: Album, BGM Player, Free Play)
  -> Chapter Card -> Prologue VN dialogue -> Tactical Briefing (Intel, Objectives, Equipment, Wingmen, Sortie, System) ->
  3D Mecha Battle (with Pause menu via `select`) -> Result screen -> Post-battle event -> Interval (island/Alvis map,
  choose characters to talk to, plus System) -> Between-stage save prompt.
- In 3D battles, check HUD, pause menu (`select`), and controls rather than trying to clear a whole fight manually.

## Report
### Route
What you reached per session, steps used, last step number (so the controller can resume from `SESSION/NNNN.ppst`).
### Issues
Most severe first, one checklist line each (the controller files them with `play.py --export`):
`- [ ] step NNNN - severity - screen - what is wrong - quoted text as shown`
Cite the step whose shot shows it (`step 0038-0050` for a range) and which session dir it came from if you ran multiple
sessions. Severity: `blocker` (freeze, can't progress), `text` (Japanese, overflow, garbage, wrong name), `wording`
(reads badly, misleading). If no issues were found, write `None.`
### Notes
Controls and screens verified, for the next playtester.
