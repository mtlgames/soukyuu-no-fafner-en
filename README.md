# Soukyuu no Fafner: Dead Aggressor English translation

Unofficial English fan translation of **Soukyuu no Fafner: Dead Aggressor** (蒼穹のファフナー, PSP, Bandai,
ULJS-00006): the source text and tools that build the patch.

**Work in progress:** no patch has been released yet. This repository holds no game data you can play; you need your
own dump of the Japanese game.

**Found a bug?** [Report it](../../issues/new/choose): untranslated text, typos, overflow, crashes. Attaching a savestate
helps most.

## Translation status

| Part | Status |
|---|---|
| Dialogue and story | Not started |
| Menus and system messages | Not started |
| Title screen, graphics with text | Not started |
| Credits | Not started |

Progress: `docs/status.md`.

## What's here

| Path | What it is |
|---|---|
| `build.py` | Builds the patched image from your dump. |
| `script/`, `tbl/` | Japanese source and translation fields, plus the source encoding tables. |
| `glossary.md` | Binding names, terms and style rules. |
| `tools/` | Python tools the build and the checks use. |
| `tests/` | pytest suite. |
| `docs/re/` | Reverse-engineering notes. |
| `docs/decisions.md`, `docs/status.md`, `docs/status.json` | Rulings with their reasons; current progress and open bugs; each phase's check and whether it passed. |
| `docs/fonts.md` | Fonts used and their licences. |
| `AGENTS.md` | Instructions for coding agents (`CLAUDE.md` points to it). |
| `.codex/agents/`, `.opencode/agents/` | Subagent types (translator, reviewer, visual QA, playtester, graphics) for Codex and opencode; Claude Code gets them from the plugin. |

## Build your own patched ROM

Needs Python 3.12+ with pyeboot and pytest, and your own dump of the Japanese game.

```sh
git clone https://github.com/mtlgames/soukyuu-no-fafner-en
cd soukyuu-no-fafner-en
python -m pip install pyeboot==0.3.0 pytest
# copy your dump to: rom/Soukyuu no Fafner.iso
#   (421134336 bytes, SHA-1 546d3b14fc76ef8535483919b5f353bb355fe732; the build refuses any other dump, see rom.sha1)
python -X utf8 build.py                                # -> build/fafner_en.iso
python -X utf8 tools/check.py                          # tests
```

## Support

If you enjoy this translation, you can support my work on Ko-fi:

[![Support me on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/minhnhattonthat)

## Licence

Tools and English translation: MIT. The original Japanese text is Bandai's and is included only so the translation can
be checked against it. Soukyuu no Fafner: Dead Aggressor is (c) XEBEC, Tatsumiyajima Yakuba and Bandai; this project is
not affiliated with them. Do not share patched ROMs.

The translation was made with extensive AI assistance (Claude by Anthropic). Corrections are very welcome.
