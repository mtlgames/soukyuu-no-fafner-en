# Save data layout (ULJS-00006)

All integers are little-endian. Both save types use a 16-bit byte-sum checksum (`0x0007c40c`):
`sum(data[0:chk_off]) & 0xFFFF`. Verified against game-written `ULJS00006000/DATA.BIN` (28 bytes)
and `ULJS00006001/DATA.BIN` (172 bytes) captured with `tools/debug/save.py capture-base`.
For plaintext `DATA.BIN` files in PPSSPP QA runs, pass
`--emu-arg=--appendconfig=tools/debug/ppsspp-plain-save.ini` (`EncryptSave = False`).

## System save: `PSP/SAVEDATA/ULJS00006000/DATA.BIN` (0x1C / 28 bytes)
Packed by `0x0007c464`, merged by `0x0007c4f4`, loaded by `0x0007c598`.

| Offset | Size | Type | RAM vaddr (`+0x08804000`) | Meaning |
|---:|---:|---|---|---|
| 0x00 | 4 | u32 | `0x000c6090` | `game_cleared` (`1` unlocks Omake & Advance Mode) |
| 0x04 | 4 | u32 | `0x000c6014` | cleared stages bitmask (bits 0..13 -> Free Play stages 1..14) |
| 0x08 | 4 | u32 | `0x000c5ff8` | album/CG/ending unlock bitmask (`0x01000000` Ending A, `0x02000000` Ending B) |
| 0x0C | 4 | f32 | via `0x00077f90` | Voice volume |
| 0x10 | 4 | f32 | via `0x00072f68` | BGM volume |
| 0x14 | 4 | f32 | via `0x00074484` | SE volume |
| 0x18 | 2 | u16 | `0x000c601e` | unlocked weapons/units bitmask (merged with `0x000c601c`) |
| 0x1A | 2 | u16 | — | checksum = `sum(buf[0x00:0x1A]) & 0xFFFF` |

## Game save: `PSP/SAVEDATA/ULJS00006001..014/DATA.BIN` (0xAC / 172 bytes)
Packed by `0x0007c70c`, loaded by `0x0007c854`.

| Offset | Size | Type | RAM vaddr (`+0x08804000`) | Meaning |
|---:|---:|---|---|---|
| 0x00 | 4 | u32 | `0x000c6000` | `stage_index` (`0`..`13` -> `STAGE01.FES`..`STAGE14.FES`) |
| 0x04 | 40 | 10×u32 | `0x000c5fa8` | FES script numeric variables (`%0`..`%9` / character counters) |
| 0x2C | 16 | 16×u8 | `0x000c6080` | story/route flags (`+0`: advance/route gate, `+1`: Route A/B split at stage 9) |
| 0x3C | 56 | 14×u32 | `0x000c6048` | stage ranks for stages 0..13 (`0` bad, `1..2` normal, `3..4` good) |
| 0x74 | 8 | 2×u32 | `0x000c6028` | battle/loadout state |
| 0x7C | 28 | 7×u32 | `0x000c5bf8` | player/wingman unit loadout (`0x000c5bf8[0..6]`) |
| 0x98 | 4 | u32 | `0x000c6094` | `resume_phase` (`0` = Prologue, `1` = Briefing, `2` = Interval) |
| 0x9C | 4 | u32 (u16) | `0x000c6020` | cleared-weapons/flags (`lhu`) |
| 0xA0 | 2 | u16 | `0x000c601c` | unlocked weapons/units bitmask |
| 0xA2 | 2 | — | — | padding |
| 0xA4 | 4 | u32 | `0x000c6018` | cleared stages bitmask (current playthrough) |
| 0xA8 | 2 | u16 | — | checksum = `sum(buf[0x00:0xA8]) & 0xFFFF` |
| 0xAA | 2 | — | — | trailing padding (written as `0xAC` bytes) |
