# Synopsis

Per-stage detail, jokes, speaker checks and sense traps: `docs/notes/stagesNN-NN.md` (proposed spellings there are
superseded by `glossary.md`). Read the notes for your stage before translating it.

## Who is who
- **Kazuki Makabe** (m, 14, the player): quiet, says little, pilots Mark Elf. Roars in the cockpit. Oblivious to girls.
- **Soshi Minashiro** (m): childhood friend, tactical commander in the Siegfried System, linked to every pilot's mind.
  Lost the sight of his left eye to Kazuki years ago; neither talks about it.
- **Maya Tomi** (f): bright, perceptive, sniper of Mark Sieben. Loves Kazuki, steps aside for Shoko.
- **Shoko Hazama** (f): frail, gentle, free only in Mark Sechs. Loves Kazuki.
- **Koyo Kasugai** (m): kind, hopelessly in love with Shoko, Mark Vier. Dog Chocolat.
- **Sakura Kaname** (f): tomboy, jujutsu dojo, Mark Drei. Her father dies in stage 1.
- **Kenji Kondo** (m): loud, girl-crazy student council president, coward in Mark Acht. Self-appointed rival.
- **Mamoru Kodate** (m): mild manga fan; with his helmet on he is the hero Goubain. Mark Funf. His father Tamotsu,
  the mechanic, secretly draws the Goubain manga (never let Mamoru learn it).
- **Fumihiko Makabe** (m): Kazuki's father, revealed as Alvis's commander in stage 3.
- **Yukie Kariya** (f): strict teacher and officer, stages 1-5. Secretly tied to the Neo UN: only hints.
- **Yoko Hazama** (f, Shoko's mother, scientist), **Yumiko Tomi** (f, Maya's sister, school nurse, operator),
  **Chizuru Tomi** (f, their mother, doctor: 遠見先生).
- **Tsubaki Minashiro** (f): Soshi's sister, core of the island, wakes in stage 2, first seen in stage 5, introduces
  herself in stages 11/13. Until then she is "someone".
- **Michio Hino** (m) and **Canon Memphis** (f): Neo UN pilots, enemies in stages 6 and 9, comrades afterwards.
  Michio grew up on the island and has a past with Yumiko. **Yoji Hino** (m): his father, designer of the Salvator Model.
- **Festum**: golden aliens that read minds, ask "Are you there?" and assimilate whoever answers.

## Routes
Stages 1-9 are common. Route A: 10, 11, 12 (Kazuki gets Mark Sein). Route B: 13, 14 (he keeps Mark Elf). Stage 13
replays 11, stage 14 replays 12 with the opposite end. No friend is ever dead in this game: Shoko and Koyo survive.
RESULT_GOOD / NORMAL / BAD exclude each other. INTERVAL_<name> talks are chosen by the player and stand alone.
Battle events fire in any order; friend lines play only if that friend sorties.

## 01 Paradise
scripts: stage01.json
Dream of the radio voice; an ordinary school morning; the Festum come, the island turns out to be a fortress, Soshi
brings Kazuki to the Fafner. First battle: one Sphinx Type A.

## 02 Battlefield
scripts: stage02.json
In the shelter: Sakura's father is dead; what Alvis is. Kazuki and Soshi: "I'll trust you." The Norns wake with Tsubaki.

## 03 Lindwurm
scripts: stage03.json
"Only this island was paradise." The commander is Kazuki's father. Tamotsu presents the flight unit Lindwurm.

## 04 Comrades
scripts: stage04.json
Yoko explains half-hypnosis and altered consciousness. Maya, Shoko and Koyo become pilots. Tea at Shoko's.

## 05 New Foes
scripts: stage05.json
Fumihiko and Shoko are taken captive at Neo UN talks; a Human Army fleet attacks. Bathhouse, helmet, first fight against
people. Sakura, Kenji and Mamoru become pilots.

## 06 Departure
scripts: stage06.json
The children fly out on the transport to free them. Desert ambush: Canon's red and Michio's blue units.

## 07 The Trap
scripts: stage07.json
A sister island, already assimilated: Grendel swarm around the airfield.

## 08 Ruins
scripts: stage08.json
Crash landing beside a gas tank. Kazuki stays behind so the plane can leave.

## 09 Assault
scripts: stage09.json
Raid on the Neo UN base, ceasefire, a Festum in human shape inside. Yoji frees the prisoners. INTERVAL and INTERVAL_SOSHI
hold two scenes each, route A first, then route B (see the notes): they never play one after the other.

## 10 Sein
scripts: stage10.json
Route A. Shoko runs to Kazuki. The core of Mark Elf goes into the Salvator Model: Kazuki names it Mark Sein.

## 11 The Return
scripts: stage11.json
Route A. The island is overrun; Pleiades Type. Tsubaki: "It will come once more." Talks at home.

## 12 The End
scripts: stage12.json
Route A finale. A Fafner assimilated by a Festum. Kazuki carries it out to sea: "I'm here." He returns; six endings.

## 13 Homeland
scripts: stage13.json
Route B, the stage 11 battle in Mark Elf, with other talks.

## 14 Soaring
scripts: stage14.json
Route B finale. Kazuki does not come back. Ends on Maya's cry.

## Menus and system
scripts: eboot.json param.json
Names, weapons, skills, menus, save messages, album captions.
