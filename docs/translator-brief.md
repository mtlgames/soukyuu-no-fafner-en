# Translator brief - Soukyuu no Fafner: Dead Aggressor (PSP, 2005)

You translate part of the Japanese script into English for a fan patch. A mecha action game retelling the 2004 anime:
school-age pilots defend their hidden island against the mind-reading Festum. Serious war drama with school comedy.
Work only on the batches named in your dispatch, one at a time in the order given, each to a passing check before the
next. Do all translation yourself; do not dispatch subagents. Read files over ~4 KB in parts (Read with offset/limit,
about 120 lines); a whole read of a big file may come back cut.

## Read first
1. `docs/style-reference.md` - voices, fixed lines and approved pairs. Match them.
2. `docs/synopsis.md` - plot, routes, who is who. Don't give a reveal away early.
3. `docs/notes/stagesNN-NN.md` for the stage of your batch (ids start with sNN_): that stage's synopsis, jokes, speaker
   checks and **sense traps**. Its spellings are proposals: `glossary.md` wins.
4. `build/terms_<batch>.txt` - binding glossary rows (rulings at the top of `glossary.md`).

## Input: `work/tl/<batch>.tsv`
`id<TAB>speaker<TAB>event<TAB>limit<TAB>Japanese`. ` / ` marks the original line breaks: translate the box as one
utterance. The event label is context: RESULT_BAD, HP_SIEVEN_30 (Maya's machine badly hit), HIT_MYFAF_FROM_VIER (Koyo
hit Kazuki). Order = story order. A sentence often runs over several entries: make the pieces read in sequence.
Lines already translated elsewhere (repeated battle barks) are left out of the batch.

limit `42x2` = 42 characters per line, 2 lines. `24x3` is the narrow battle radio: at most ~65 characters in all, so
compress, but keep the meaning.
- **The tool breaks the lines.** Write plain running text without line breaks.

## Output: `work/tl/<batch>.out.tsv`, written with your file-write tool (not a shell heredoc)
`id<TAB>English`, every input id once, same order. Plain ASCII: straight quotes, `...`, `--`.

## Validate
`python -X utf8 tools/batches.py check <batch>` from the repo root; fix every reported id until it prints OK.
Dry run: `python -X utf8 tools/batches.py fit "text" --box radio` (dialogue, battle_text, radio, tutorial).

## Style
- Faithful: keep the information; adapt idiom, not meaning; add nothing, skip nothing. Jokes must still land.
- Keep the speaker audible (style-reference table). A line any speaker could have said is a mistake.
- Honorifics kept as the speaker uses them: 一騎くん Kazuki-kun, 狩谷先生 Kariya-sensei, 羽佐間 bare Hazama.
- Never abbreviate names or terms. If a line can't fit without losing meaning, keep the meaning, get as close as you
  can and report `LONG: id`.
- Japanese drops subjects: decide who does what from the neighbours and the notes, not from the single line.
- Interjections: ん… "Hm...", あ。 "Ah.", はぁ… "*sigh*" is not allowed (no stage directions): write "Haah..." or "Phew...".
- Tutorial boxes (no speaker, buttons ○×△□): neutral manual style. Copy the button symbols: "Press ○ to jump."
  (each takes 2 cells); 方向キー = "directional buttons".

## Consistency
Never edit `glossary.md`, `tools/` or `script/`. For a recurring term not in the glossary, pick a form and report it.

## Report (reply with only this)
Files written and entry count; then any lines: `NEW TERM: jp -> en`, `UNSURE: id - note`, `LONG: id - note`.
