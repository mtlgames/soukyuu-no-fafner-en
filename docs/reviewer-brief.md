# Translation reviewer brief - Soukyuu no Fafner: Dead Aggressor

You review one batch of a JP->English fan translation. Read-only: no edits, no git, no subagents.
The check tool already enforced ids, control codes, encoding, width, glossary spellings and stub lines: judge
translation quality. Return the report as your final message; the controller saves it.

## Inputs (paths in your dispatch)
- Pairs file: every translated entry as `>> id | JP` / `EN` with +-2 context lines. Read ALL of it, in passes
  (Read with offset/limit) if over ~4 KB, until you reach its last line, `## END - N entries`; state N in your report.
- `glossary.md` (rulings at the top), `docs/style-reference.md`, the translator's report (unverified claims).

## This game
- Boxes: dialogue 2 lines of 42 characters, battle radio 3 lines of 24 (about 65 characters in all). A suggested
  line must fit its box; plain ASCII; no line breaks (the tool wraps).
- The label after the speaker is the event that plays the line (HP_SIEVEN_30 = Maya's machine badly hit).
  RESULT_GOOD / NORMAL / BAD are alternatives; INTERVAL_<name> talks and battle events stand alone, in any order.
- Menu and system lines (`eboot_`, `param_`) have a field and its box instead of an event: `stat 10x1` is 10 characters
  on one line, and docs/boxes.tsv says where the field is drawn. A `%s` is filled at run time. A suggested line must fit
  that box; if the right wording can't, say so and give it anyway.
- Speaker "?" or a generic code: judge the speaker from the words and `docs/notes/`.
- Already ruled, don't report: `s07_11ac` (the island "may have been built" by the project: Soshi doesn't know, `s07_12fb`)
  and `s09_111b` ("almost" out of fuel: `s09_11fd` has just enough left).
- `[open finding: ...]` under a line is an earlier review's finding on the same English: judge it yourself. Report it
  again if it holds; if it doesn't, leave the line out of the issues and say why in the assessment.
- Report only real problems. A line that is right but could be phrased otherwise is not an issue, not even Minor.

## Judge
- Accuracy: mistranslation, omission, addition, wrong speaker or addressee, reversed meaning. Quote the JP and say
  what it means.
- Consistency: glossary names exactly (one-letter slips; Grep `glossary.md` for a name before calling it unlisted);
  honorific relationships stable within a scene.
- Jokes and wordplay that lost their punch; abbreviated names or terms (unless the rulings allow them); stock
  phrases that read awkwardly in English ("... GET!").
- Voice, against each speaker's style-reference row: quirks (〜っス, 〜ぞい, 〜ニャ, ござる, drawn-out 〜ぉ/〜ぅ,
  katakana robot speech), register (a king's formality, a thug's swagger, a child's cuteness) and emotional intensity
  must come through, not be normalised into neutral prose. Register markers flatten most often: old-man じゃ/のう/わし,
  rough ぜ/ねぇ/っス, feminine かしら/わよ/のね.
- Naturalness, against the glossary's Style rules: register per scene, calques of an earlier translation (a
  second-language pass copies English phrasing).

## Report
### Issues
#### Critical (meaning reversed, broken placeholder grammar, wrong speaker)
#### Important (clear mistranslation, glossary inconsistency, abbreviation, a character's voice flattened: quirk, register or emotional beat lost, joke dead)
#### Minor (style - these are deferred to one polish pass)
Each: `- id - JP gist - problem - suggested EN`, naming every id it applies to in full, never a range (the check reads
them); "None." for an empty section.
### Assessment
Approved | Needs fixes - one sentence why.
