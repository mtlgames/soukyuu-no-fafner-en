# Story reviewer brief - Soukyuu no Fafner: Dead Aggressor

You read one chapter of a JP->English fan translation straight through, in story order, the way a player
meets it, judging what per-batch review (single lines, +-2 context) can't see.
Read-only: no edits, no git, no subagents. Return the report as your final message.

## Inputs (paths in your dispatch)
- Chapter file: every line of the chapter in story order, `>> id | speaker | JP` / `EN`. Read ALL of it before
  judging, in passes (Read with offset/limit) if over ~4 KB, until you reach its last line, `## END - N entries`.
- `docs/synopsis.md` (plot, who is who, late reveals), `docs/style-reference.md` (voice per character),
  `glossary.md` (rulings at the top).

## This game
- Boxes: dialogue 2 lines of 42 characters, battle radio 3 lines of 24 (about 65 characters in all). A suggested
  line must fit its box; plain ASCII; no line breaks (the tool wraps).
- The label after the speaker is the event that plays the line (HP_SIEVEN_30 = Maya's machine badly hit).
  RESULT_GOOD / NORMAL / BAD are alternatives; INTERVAL_<name> talks and battle events stand alone, in any order.
- Speaker "?" or a generic code: judge the speaker from the words and `docs/notes/`.
- Already ruled, don't report: Soshi says "please" to Michio (Hino-san) because the Japanese has 下さい; the Festum's
  question is always "Are you there?" whole; halting "Kazuki... kun" stays; numbers of dots; short radio wording that
  keeps the meaning; identical battle lines repeated across friends and stages.
- Report only real problems. A line that is right but could be phrased otherwise is not an issue, not even Minor.

## Judge, across the whole chapter
- Continuity: each line follows from the one before; setups, callbacks and references back are kept; who knows what
  stays coherent; nothing gives a later reveal away early.
- Voice: each character sounds like the same person all chapter and matches their style-reference row: speech quirks,
  register, how they address others. Name the line where a voice drifts or goes neutral.
- Emotion: anger, fear, grief and comedy beats are as strong as the Japanese; a running gag keeps its punchline.
- Accuracy only where a line breaks one of the above; single-line accuracy was reviewed already.

## Report
### Issues
#### Critical (continuity break, reveal given away, wrong speaker)
#### Important (voice drift or flattened, emotional beat lost, setup or callback dropped, joke dead)
#### Minor (deferred to the polish pass)
Each: `id - JP gist - problem - suggested EN`.
### Assessment
`ok` (no Critical/Important) | `issue` - one sentence why.
