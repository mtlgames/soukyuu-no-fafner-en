# Soukyuu no Fafner: Dead Aggressor (PSP, ULJS-00006) English translation

Skill: translate-retro-game (Claude Code: plugin, enabled in .claude/settings.json; other agents: `python tools/skill.py` prints the directory holding its SKILL.md). Read it before ROM, text or QA work.

Run `git config core.hooksPath tools/hooks` once per clone.

## Commands (run from repo root)
- Build:    `python -X utf8 build.py` -> build/fafner_en.iso (checks the dump against `rom.sha1` first)
- Check:    `python -X utf8 tools/check.py` (all tests; the pre-commit hook runs this)
- Full gate: `python -X utf8 tools/insert_check.py` (phase 7: phase 6 check, tests, English build, disc diff)
- Smoke:    `python -X utf8 "$(python tools/skill.py)/scripts/emu.py" build/fafner_en.iso --out work/qa/smoke --route tools/routes/boot.txt --smoke`
- Warp:     `python -X utf8 tools/debug/warp.py regen tools/debug/scenes.tsv --rom build/fafner_en.iso --out work/states --jobs 3 --resume --sav-cases "work/saves/case_*" --verify-viewer` (single scene: `warp.py run <scene> --rom ... --out ... [--god]`; string viewer: `tools/debug/viewer.py`; save editor: `tools/debug/save.py`). Never ask the user to play to a scene.
- Text edit: `python -X utf8 tools/batches.py fix FILE.tsv` (`tools/spread.py` first copies a fix to repeated lines), then `tools/review.py batch NAME=todo` and `tools/review.py story` (codex re-reads each changed line and chapter), then `tools/translate_check.py`.
- Release:  `python -X utf8 tools/release.py --version 1.0` (phase 9; patch + verify + zip; never publish without the user)
- Clean:    `python -X utf8 "$(python tools/skill.py)/scripts/clean.py"` (published projects: lists rebuildable/downloadable files; `--yes` deletes)
- Unpack:   `python -X utf8 tools/iso9660.py x "rom/Soukyuu no Fafner.iso" work/iso`

## Paths
- Original ROM: `rom/Soukyuu no Fafner.iso` (gitignored; SHA-1 in `rom.sha1`, checked by `tools/check_rom.py`).
- Emulator: PPSSPPHeadless QA fork qa-4 (`fetch_emu.py ppsspp-headless`; one install per machine in `%LOCALAPPDATA%\translate-retro-game\ppsspp-headless\`); windowed PPSSPP v2.0.2 in `tools/ppsspp/` (github.com/hrydgard/ppsspp/releases, gitignored) for people. xdelta3 3.1.0 in `tools/xdelta3/`.
- Savestates: `work/states/`. Proof shots: `work/qa/shots/`; `docs/screenshots/` holds only the 4 project-page images.
- Text: `script/` (phase 4). Tables: `tbl/`. Glossary: `glossary.md`. RE notes index: `docs/re/README.md`. Fonts and their licences: `docs/fonts.md`. Tool quirks: `docs/skill-gotchas.md`.

## Rulings
- Edit source files (.py .lua .asm .tbl .json) only with the file-edit tool; scripts here read and analyse, never `.replace()` and write back.
- Subagents: dispatch the agent types (translator, reviewer, visual-qa, playtester, graphics) shipped by the plugin as `translate-retro-game:<type>` (Claude Code), `.codex/agents/` (Codex) or `.opencode/agents/` (opencode), never general-purpose: their short tool list cuts each agent's start-up context from ~43k to ~9k tokens.
- The user's decisions, with the options and reasons: `docs/decisions.md`. Read it before asking the user anything; add each new ruling there the same session.
- Player bug reports: GitHub issues (`gh issue list --label bug`). Copy the attached save into `work/states/`, reproduce in the emulator, fix, commit with `Fixes #N`, and update `docs/status.md`.
- Japanese-style buttons: circle = OK.

## Status
`docs/status.md`: done, next, open bugs. `docs/status.json`: each phase's check and whether it passed (rules inside); flip `passes` only after its check exits 0. Update both at the end of every session.
