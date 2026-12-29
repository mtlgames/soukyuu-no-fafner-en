# Skill gotchas

One line each: the reference file it belongs in, then the fact.

- setup.md: context-mode cuts Bash output above ~4 KB, so read references in chunks and redirect long `--help` output to a file.
- setup.md: the guard hook also blocks `emu.py --help | head`; redirect the help to a file.
- setup.md: the guard hook matches the publish command's name inside docs text written by a heredoc; use the Write tool.
