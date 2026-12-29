# Pre-translation reading, stages 01-04

Source: `work/dump/stage01.txt` to `stage04.txt`, all lines read. Ids are written `s01_111c` as in `script/*.json`.
Marks: **[fact]** = seen in the script data. **[anime]** = my knowledge of the series, not in these four files. **[?]** = unverified, check before it goes in the glossary.

## 0. Things that apply to all four stages

- Stage titles (EBOOT chapter labels): 1 楽園 "Paradise", 2 戦場 "Battlefield", 3 リンドブルム "Lindwurm", 4 戦友 "Comrades". 楽園 is a series-wide thread: s01_1f44 (Soshi), s03_1224, then the stage 12 endings (12_191a, 12_1cf3 この蒼穹の楽園へ). Use the same word, "paradise", every time.
- **Mutually exclusive:** `RESULT_GOOD` / `RESULT_NORMAL` / `RESULT_BAD` (one plays). They all start from zero, so none may refer to another. **Stage 1 has no RESULT_BAD label**: its table has two events called RESULT_NORMAL. The second one, s01_26d5 to s01_27af, is the bad result.
- `INTERVAL_<name>` = one private scene with that person. I did not check whether the player sees one or all, so write each so that it stands alone. Stage 1: Soshi, Maya, Shoko, Tsubaki. 2: Soshi, Maya, Shoko, Koyo. 3: Soshi, Sakura, Kenji, Mamoru. 4: Soshi, Maya, Koyo, Shoko.
- Battle events fire in any order, or never. In stage 4, wingmen are optional (s04_30f5: Kazuki may sortie alone), so every SIEVEN (Maya) / SECHS (Shoko) / VIER (Koyo) line and `COMMENT_FRIENDS_*` only plays if that friend was picked. No "friend dead" variants exist in stages 1-4.
- **Identical text in all four stages, translate once and copy:** all twelve weapon `CHANGE_*` tutorials, `HOLDING`, `NORN_BARRIER`. `CHANGE_SNIPE` differs only by 合わせ/合わせて in the button hint (stage 1 against 2-4). Also shared: HIT_KESTREL_FROM_MYFAF (1,2,4), HIT_LWEAPON_FROM_ENEMY (1,2), HIT_KESTREL_FROM_ENEMY (1-3), HIT_LANDINST_FROM_ENEMY (2,3), ISLAND_BREAKDOWN (1,2), HP_MYFAF_00 (2,3), ASSIMIL_MYFAF_60 (1-3), ASSIMIL_MYFAF_100 (1,2), ZONE_DANGER (1-3), ZONE_RUNAWAY (1,2,4), NEAR_CWEAPON_A and _C (1-3), _B (2,3), LIN_ATTACK and LIN_SUMMON (3,4).
- **Voice-only lines with no text [fact: voice ids in the pool that no text row uses].** Stage 1 has `S1-FES-0001`, the Festum's voice, four times: after s01_115e, after s01_1a46, after s01_1a85 and before s01_39ff. From the reactions it is surely あなたはそこにいますか. `S1-TBA-0001` (Tsubaki) sits before s01_2cb7 and after s01_2d0e; `S1-ETC-0001` before s01_11e9 (probably the alarm clock or similar). An English player will hear Japanese with nothing on screen, and the replies ("Shall we answer it?", "Did you say something?", "Don't answer it") make no sense without it. The controller should decide whether to add a subtitle.

Label key: MYFAF = the player's Fafner; LWEAPON = ground defences; KESTREL = friendly fighter jets; LINST/LANDINST = town or island buildings; TPT/TPLANE = the transport; SPH = Sphinx Type A; SPE = Type B; SPL = Type D; COA = Coagula; NRN = Norn; LND/LIND = Lindwurm; ASSIMIL = being assimilated; CWEAPON = weapon swap point.

---

## 1. Synopsis

### Stage 1: 楽園 / Paradise

PROLOGUE
1. Dream, years ago. Kazuki, Soshi, Mamoru, Kenji and Sakura as small children huddle round a radio Mamoru has repaired. The voice comes (unsubtitled); Kenji: "It's real!" Sakura: "Shall we answer it?" Soshi: "All right." Kazuki wakes (s01_11fa).
2. Home. Kazuki greets his half-asleep father Fumihiko, who only grunts (s01_12b8, s01_1338). Kazuki has made breakfast: the son runs the house.
3. On the way to school: Maya and Shoko, out for a walk. Shoko is sickly and does not attend school. Maya teases her: "so she's taking a walk with me" (s01_1428); Shoko giggles and will not tell Kazuki why (s01_1481). Subtext: she came out hoping to meet Kazuki.
4. Koyo arrives, thrilled to see Shoko (s01_1539). Shoko says goodbye to *Kazuki* only (s01_15cd). Koyo wants to walk her home too, but the girls have gone (s01_162c, s01_1651). Koyo's crush on Shoko is a running gag, and Kazuki never notices.
5. Classroom. Kenji calls Kazuki out behind the gym as his "destined rival". Sakura calls him an idiot, then a "big idiot"; Mamoru "defends" him by agreeing.
6. Soshi walks in, back from Tokyo that minute. Mamoru asks about Tokyo; Soshi is evasive (s01_19c3, s01_1a26).
7. The voice comes over the school speakers (unsubtitled). It repeats; something appears outside (s01_1b41). Ms. Kariya orders an evacuation, leads them to a shelter, and leaves them to "self-study" (s01_1bf5). Mamoru, literally: they left the textbooks behind (s01_1c3b).
8. Shelter: Koyo frets, Sakura tells him to show some guts. Shoko and Maya are there. Maya asks where Minashiro is. Soshi runs in and takes Kazuki away.
9. Hangar: Soshi says they are going to "paradise", shows the Fafner Mark Elf and the Festum on a monitor, and asks Kazuki to pilot. Kazuki refuses; Soshi says he would go himself "but with this eye..." (s01_2238), which silences Kazuki (s01_2271). They have been trained unconsciously since childhood through "meditation"; Soshi will support him by the Siegfried System. Kazuki agrees.

RESULTS (Kariya to Kazuki, privately). Good: "excellent for a first time", everyone depends on you. Normal: cut the losses, supplies are limited, "not bad for a first sortie". Bad (second RESULT_NORMAL): you scraped a win; "I dread to think what's coming" (s01_27af).

INTERVALS
10. Soshi: go to the infirmary, then home; "Do your best for us" (s01_28b7).
11. Maya: everyone is safe; what were you doing outside? Kazuki cannot explain. She does not know yet that he was piloting.
12. Shoko: was worried because he vanished; Kazuki lies that he was "helping Dad and the others" (s01_2bb8).
13. Tsubaki: Kazuki senses someone, nobody is there. She is heard (unsubtitled), never named.

BRIEFING
14. Kariya briefs, which surprises Kazuki ("You, ma'am?" s01_2d83). One Sphinx Type A near the town; lure it away; do not betray our expectations.

BATTLE
15. Soshi's voice in Kazuki's head by Crossing. Movement tutorial. The Festum "speaks"; Soshi: don't answer, it will eat into your thoughts (s01_3a1e). Lock-on tutorial, then enemy HP comments at 80/60/40/10%, then "return to base".
16. Failure or warning events: hitting own defences, jets or town; island destroyed (s01_3fc1); down; HP 30/0; assimilation 60/100 (Kazuki himself asks "Are you there?" s01_418e = he is lost); leaving the zone; idle 10 s; weapon broken; swap point near.

### Stage 2: 戦場 / Battlefield

PROLOGUE
1. Shelter, straight after the first battle. Kariya takes Sakura aside: her father died in the fight (s02_119b, s02_11cb); her mother is waiting. Sakura leaves speechless.
2. Kenji asks what they talked about. Kariya tells him bluntly, and that there was a battle outside while they noticed nothing.
3. Exposition, to Kenji and Maya: this is the underground shelter of Alvis; Alvis was built to escape the Festum's eyes and preserve human culture; the whole island is a mobile fortress.
4. Soshi enters and completes it: built in secret by the former Japanese government, hidden from fellow humans too, part of the Arcadian Project.
5. Maya is hurt that Soshi knew and said nothing. Shoko, more pointed, asks where he took Kazuki (s02_173e). Kazuki starts to answer ("That's..."), alarm. Kariya: "Makabe-kun to the Burg!"

RESULTS (Kariya). Good: no complaints, but keep it up every time. Normal: fewer losses; don't make me say this again. Bad: "Do you want to get everyone killed!?"

INTERVALS
6. Soshi: explains that Festum read human thought, so pilots must fight on instinct while he does the thinking; the Nibelung System blocks mind-reading. "Trust me." "I'll trust you."
7. Maya: has seen the fight on a monitor, because Ms. Kariya made them watch. Offers help, timidly. "Take care. Really."
8. Shoko (infirmary, Dr. Tomi has examined her): notices his new clothes, the Alvis uniform. "To fight?" Why you? We are still in middle school. Kazuki: only I can move it.
9. Koyo: playing with his secret dog Chocolat (ショコラ). Begs Kazuki not to tell, "especially my parents". The dog barks (speaker CHO).

BRIEFING
10. Kazuki is embarrassed by the skin-tight Synergetic Suit. Kariya: nobody is looking; it is not just cosplay (s02_28ad); stop arguing and wear it (s02_2a1c).
11. Several Sphinx Type A approach from the sea. Kazuki: "And we've got... only me, right?" Kariya: use tactics, consult Minashiro-kun.

BATTLE
12. Thin them out offshore; swap points explained. After the first kill, or when a Festum gets near, a Norn appears: Kazuki takes it for an enemy, Soshi realises Tsubaki has woken. s02_3719/3736 (VAN_SPH_1) and s02_381f/383c (NEAR_SPH) are the same lines in two alternative triggers.
13. Norn: "defends the island, like us". If destroyed: no more holding enemies, but hope for fire support.
14. Clear: Fumihiko, heard for the first time as commander, with Soshi answering 了解: "Tsubaki in the depths has fully awakened." Kazuki does not know yet that his father is commander (he learns in stage 3), so avoid "Dad" here.

### Stage 3: リンドブルム / Lindwurm

PROLOGUE
1. Kazuki and Soshi talk alone. When did you know? Shortly before I left the island. "Until yesterday, only this island was paradise" (s03_1224). Soshi asks him to fight, not for mankind but for the island full of memories. Kazuki is about to answer, alarm.
2. Alvis: Fumihiko calls "Kazuki!" The father is the commander. Dry humour: "I'm the commander here. I can hardly not be here, can I?" (s03_14d8, s03_1514). A new weapon; go to the Burg. After a pause, quietly: "...Do your best." (s03_166b).
3. Burg: "Uncle Kodate", Tamotsu, is the Fafner mechanic (also Mamoru's father [anime], which 小楯のおじさん fits). He explains the Lindwurm flight unit. Kazuki, slowly: "So... the Fafner can fly?" (s03_17f4).

RESULTS (Kariya). Good: I can expect things from you. Normal: "Use your head a little more!", then a grudging "well done". Bad: "Do you even want to do this?", "You're at war now!"

INTERVALS
4. Soshi: "How was flying?" "Can't say it was great. The landing was the worst." Hints that new pilots are coming (s03_1ed5, s03_1f34).
5. Sakura: at the dojo. Kazuki wants training, is thrown again and again, sees stars. Slapstick; she is cheerful and gives no sign of grief for her father.
6. Kenji: at school on student council work. Kazuki had forgotten that Kenji is president, then recalls that he won because nobody else ran (s03_22c5). Kenji: this is exactly what I can't stand about you. Kazuki, after he leaves: "Is our student council going to be okay?"
7. Mamoru: has bought the new manga magazine for 機動侍ゴウバイン. Kazuki: "In a way, it's impressive."

BRIEFING
8. Protect the transport, which carries parts for a new Fafner weapon.

BATTLE
9. Soshi also asks him to protect Goru Island (剛瑠島), the air base. Lindwurm commands: ATTACK or SUMMON, Kazuki orders, Soshi relays.
10. Transport hit, lost, or escaped (VAN_TPT_1 and TPLANE_RUNAWAY exclude each other).
11. An unidentified strong Festum turns up: Sphinx Type B, heading for Goru Island.
12. Fail: Goru Island destroyed, "we've lost our air mobility" (s03_3b25).
13. ASSIMIL_100 differs here: "What... am I doing?" (s03_3cbb), then the question.

### Stage 4: 戦友 / Comrades

PROLOGUE
1. Class by Yoko Hazama (Shoko's mother) for Koyo, Maya, Shoko and Kazuki. Topic: "half-hypnosis": you are not asleep, the R-complex (attack instinct) is stimulated, and Festum cannot read a half-hypnotised mind.
2. Shoko looks pale; mother and Koyo worry; she wants no special treatment: "I'm a pilot too" (s04_16c1).
3. Second effect: an "altered state of consciousness", in which hidden sides of the personality come out. "For example, a quiet person might suddenly turn aggressive..." Silence (s04_181d). Kazuki: "...Why's everyone looking at me?" (s04_182e).
4. Koyo offers to walk Shoko home; Maya invites herself and Kazuki. Koyo's plan collapses: "What *is* this..." (s04_1bb4).
5. At Shoko's: she gives Kazuki tea and ignores Koyo's request for some (gag, see below). Mid-story about her cat Kuu, alarm.
6. Back at base Kariya is sarcastic: four pilots away from base in wartime. "The people here have no sense of danger" (s04_1f90). Kazuki: "......?" (s04_201f).

RESULTS (Kariya). New word: 最先任パイロット, senior pilot. Good: set an example. Normal: "Do you think they're expendable?" Bad: "The other three won't last long either!"

INTERVALS
7. Soshi: caught dozing, denies it ("just taking a short break"), falls asleep mid-scene. Kazuki: "Good night..."
8. Maya: helping in the infirmary because her mother is a doctor, does not know the medicines at all. Offers him "this one... maybe?" Kazuki's headache is cured at once. "That was close..."
9. Koyo: Kazuki and Koyo meet outside, or in, the toilet (s04_2842). Koyo asks about Shoko, insists on "FRIENDS!!", leaves overjoyed.
10. Shoko: runs to Kazuki, out of breath. In a Fafner she is free, "like the wind". She nearly confesses (s04_2e68), flees. Kazuki does not get it (s04_2ede).

BRIEFING
11. Festum from several directions. Kazuki chooses his wingmen, or goes alone if he is sure of himself.

BATTLE
12. Four Sphinx Type A; two Coagula appear in turn, then from the south another Coagula and a Sphinx Type D (s04_4e04, s04_4e71). Labels run to VAN_COA_4, so there may be one more Coagula.
13. `FRI_*`: Kazuki asks, Soshi relays, the friend answers (attack, all-out, help me, evade, wait).
14. Wingman crisis at HP 30, each in character: Maya charges, screaming; Shoko charges: "Get out of Kazuki-kun's island!" (s04_6018); Koyo freezes: "What am I supposed to do...?" (s04_65cc).
15. Assimilated at 100%: Kazuki cannot finish "A...re... you..." (s04_557a). Clear: "Tired?" "Yeah... that one was tough."

### Jokes, wordplay, running gags

| id | JP | why |
|---|---|---|
| s01_1428 | だから私とお散歩してたんだー？ | Teasing drawl: Maya hints at the real reason Shoko came out. Must sound sly, not informative. |
| s01_162c, s01_1651 | 俺も羽佐間を…／……はぁ…行っちゃった。 | Koyo never gets his moment with Shoko. Same gag: s04_1a5a to s04_1bb4, s04_1c3c to s04_1d23. |
| s01_1743 | 俺とお前は/宿命のライバルなんだよ！ | Kenji's one-sided rivalry, shounen-manga pose; ライバルである以上 is mock solemn. |
| s01_1851 | バカだからバカって言っただけ。/文句あるの？大バカ。 | Escalation: idiot, then big idiot. |
| s01_18ab | ホントのこと言ったら/剣司が可哀想じゃないか。 | Mamoru's "defence" is the crueller insult: poor Kenji if you tell the truth. |
| s01_1bf5, s01_1c3b | じゃあ自習してて。／教科書とか置いてきちゃったし。 | A teacher sets self-study in a shelter during an attack; Mamoru takes it at face value. |
| s02_28ad | その服はただの/コスプレじゃないのよ。 | Deadpan from the strict teacher. Keep "cosplay". |
| s02_2564 | ショコラっ！/ほら！こっちにおいで～っ！ | Koyo's silly dog voice, then the shock at being caught (s02_25de). ショコラ also echoes 翔子 (Shoko) [?]; "Chocolat" keeps a trace. |
| s03_1514 | いないわけにはいかんだろう？ | The father's flat logic in a huge revelation. |
| s03_2045 | 待ったなしっ！ | Answers Kazuki's ちょっと待てっ: "No waiting!" Dojo/sumo phrase "no time-outs". Reply must echo "Wait!". |
| s03_22c5 | そのままなし崩し的に… | President by default; Kazuki says it innocently, which enrages Kenji. Pay-off s03_2411. Kenji still brags of it in 13_1f67. |
| s03_24f6 | 『機動侍ゴウバイン』 | Parody of 機動戦士ガンダム, "Mobile Suit/Soldier" to "Mobile Samurai". Mamoru later talks like the hero in battle (05_868d 剛瑠島に何用だ！). |
| s04_17d3, s04_182e | …なんでみんな俺を見るんだ？ | Kazuki is the quiet boy who roars in the cockpit. |
| s04_1c3c, s04_1c66, s04_1c90, s04_1cbb | 俺にもお茶もらえる？／お店に行っても置いてなくて…／今何か言った？／いや…いいんだ。 | Shoko carries on her own sentence to Kazuki from s04_1bdd and has not heard Koyo. s04_1c66 must continue *her* tea talk ("...and the shops never have it"), not answer him. |
| s04_1d38, s04_1d6c, s04_1d7f, s04_1d9a | クーが…／え！？／どうしたの！？／敵か！？ | Tea chat cut by the alarm, everyone at cross purposes. |
| s04_1e89 | この緊急事態に重役出勤かしら？ | 重役出勤 = turning up late like a company executive. Sarcasm: "Strolling in like executives, are we?" |
| s04_2606 to s04_2800 | 薬のこと…わかるのか？ | Rising dread, miracle cure. "That was close" must land last. |
| s04_2842, s04_287d | すっきり…／変な所で会っちゃったな。 | Toilet relief: "Ahh, that's better..." then two identical 「あ。」. Keep both as "Ah." |
| s04_2a0b | と・も・だ・ち！！/な！？ | Spelled out: "F-R-I-E-N-D-S!!" |

---

## 2. Speaker codes

Missing on spoken rows (only three in four files):

| id | text | real speaker |
|---|---|---|
| s01_2a82 | …… (INTERVAL_SHOKO, first line) | Probably Shoko, waiting before she notices him; nobody else is in the scene but Kazuki. [?] check portrait |
| s03_1f5a | …… (after Soshi says goodbye) | Kazuki, left alone [?] |
| s04_181d | …… (after "a quiet person...") | Everybody (group silence, all eyes on Kazuki) |

All other rows without a code are button or system messages, not speech, neutral manual style: s01_2f97, s01_34a2, s01_35ff, s01_37d2, s01_395b, s01_3976, s01_3991, s01_39a6, s01_3a86, s01_3ab4, their copies in stages 2-4, s03_3f95, s03_3fc5, s04_57af, s04_57df.

Wrong codes: none found. Rows that look odd but are right:
- s02_1786 それは… is Kazuki, though Shoko asked Soshi. He tries to answer for him.
- s02_156b is Soshi, breaking in to answer Maya's question to Kariya.
- s01_1b98 is Kenji, not Koyo.
- s04_5a41, s04_6056, s04_6614: Kazuki asks Soshi about a friend. Third person, not addressed to the friend.
- s04_2ede: Kazuki, thinking aloud after Shoko has gone.
- CHO = ショコラ the dog (s02_25a3, s02_2795).
- "The commander" in s02_394d is FMI. The story does not reveal until stage 3 that this is Kazuki's father.

---

## 3. Terms

People. Name order is Western by ruling. The full names are in the EBOOT name table unless marked.

| JP | English | first |
|---|---|---|
| 真壁一騎 / 一騎 | Kazuki Makabe | s01_137d |
| 皆城総士 / 総士 | Soshi Minashiro | s01_111c |
| 遠見真矢 / 真矢 | Maya Tomi | s01_162c / s01_1d75 |
| 羽佐間翔子 / 翔子 | Shoko Hazama | s01_13b5 / s01_14aa |
| 春日井甲洋 / 甲洋 | Koyo Kasugai | s01_151c / s01_1676 |
| 要咲良 / 咲良 | Sakura Kaname | s02_115f / s02_1234 |
| 近藤剣司 / 剣司 | Kenji Kondo | s01_18ab |
| 小楯衛 / 衛 | Mamoru Kodate | s01_18f3 |
| 狩谷先生 (由紀恵 [anime]) | Ms. Kariya, or Kariya-sensei (needs a ruling on 先生) | s02_1f86 |
| 真壁史彦 | Fumihiko Makabe | s01_12b8 (speaks), s03_14d8 |
| 小楯のおじさん / 小楯保 [anime] | Mr. Kodate (Tamotsu Kodate) | s03_16ab |
| 羽佐間容子 [anime] | Yoko Hazama, Shoko's (adoptive [anime]) mother | s04_116f |
| 遠見先生 (千鶴 [anime]) | Dr. Tomi, Maya's mother. **Not** Yumiko, Maya's sister | s02_21fa, s04_19f0 |
| 皆城乙姫 / 乙姫 | **Tsubaki** Minashiro. The kanji normally read "Otohime"; the code TBA and the series read つばき. Soshi's sister (11_1bdd) | s02_3736 |
| ショコラ | Chocolat, Koyo's dog | s02_2564 |
| クー | Kuu, Shoko's cat (cat confirmed 11_2d22, 13_2afc and the next line) | s04_1d38 |

Places, organisations, plans

| JP | English | first |
|---|---|---|
| 東京 | Tokyo (Soshi's cover story) | s01_193b |
| 竜宮島 | Tatsumiya Island (read たつみやじま, not Ryugu) | s02_2a77 |
| 剛瑠島 | Goru Island [?]. I do not know the reading for certain; check an official source | s03_3242 |
| アルヴィス | Alvis (official styling often ALVIS) [?] | s02_1369 |
| ブルク | the Burg, the Fafner hangar (German Burg) [?]; also an EBOOT menu word, so keep the two equal | s02_17be |
| アーカディアン・プロジェクト | Arcadian Project | s01_24f3 |
| 専守防衛要塞 | exclusively defensive fortress | s02_15a5 |
| 移動要塞 | mobile fortress | s02_144c |
| 旧・日本政府 / 旧日本政府 | the former Japanese government | s02_156b |
| シェルター | shelter | s02_12f8 |
| 医療室 | infirmary | s01_284f |
| 道場 | dojo | s03_1f7b |
| ファフコン５ | "Fafcon 5" [?]. Used once in the whole script; it is a place ("around Fafcon 5"), not an alert level | s04_533b |
| 換装地点 | swap point / weapon swap point (one term for tutorial and speech) | s01_4372 (also s02_3644) |
| 戦闘区域 | combat zone | s01_4233 |

Machines and systems

| JP | English | first |
|---|---|---|
| ファフナー | Fafner | s01_1fc3 |
| ファフナー・マークエルフ / マークエルフ | Fafner Mark Elf (Kazuki) | s01_1fc3 |
| マークジーベン | Mark Sieben (Maya) | s04_3b85 |
| マークフィアー | Mark Vier (Koyo) | s04_3ffe |
| マークゼクス | Mark Sechs (Shoko) | s04_4486 |
| ジークフリード・システム | Siegfried System | s01_2374 |
| ニーベルングシステム | Nibelung System | s02_1d29 |
| シナジェティック・スーツ | Synergetic Suit | s02_27f4 |
| シナジェティック・コード | Synergetic Code | s02_28ef |
| クロッシング | Crossing (the mental link) | s01_38eb |
| メディテーション | meditation (plain word here; Kazuki stumbles on it, s01_234f) | s01_22d5 |
| リンドブルム | Lindwurm (label LINDWURM) | s03_1772 |
| ノルン | Norn | s01_382d |
| 戦闘機 | fighter (label KESTREL, never in the text) | s01_3d84 |
| 輸送船 | transport ship; the label TPLANE suggests an aircraft, check the model | s03_266b |
| 迎撃設備 / 防衛施設 / 防衛設備 | interception batteries / defence facilities | s01_3e51 / s01_3d14 / s03_391e |
| 僚機 | wingman | s04_3183 |
| 最先任パイロット | senior pilot | s04_20e5 |
| 半催眠（状態） | half-hypnosis, half-hypnotic state | s04_116f |
| 変成意識（状態） | altered consciousness, altered state of consciousness | s04_172f |
| Ｒ複合体 | R-complex (real term, the "reptilian brain") | s04_1288 |
| 攻撃本能 | attack instinct | s02_1c46 |
| 同化 | assimilation / assimilate | s01_2f6a |
| 適正 | aptitude (the data's spelling of 適性) | s04_6b43 |

Weapons. Compare with the EBOOT equipment list, which must use the same names.

| JP | English | first |
|---|---|---|
| マインブレード | Mine Blade | s01_2f27 |
| レールガン | Railgun | s01_2ff4 |
| ドラゴントゥース | Dragon Tooth | s01_3089 |
| ロングソード | Long Sword | s01_3148 |
| ピラム | Pilum | s01_31cd |
| ルガーランス | Luger Lance [?] (label LUGERLANCE) | s01_3253 |
| デュランダル | Durandal | s01_32d9 |
| ゲーグナー | Gegner (German "opponent") | s01_3361 |
| ガルム-44 | Garm 44 (Norse hound; label GARUM44; EBOOT writes ガルム－４４) | s01_342d |
| スコーピオン | Scorpion | s01_34f7 |
| プラズマライフル | Plasma Rifle | s01_3580 |
| 次元砲 | Dimension Cannon | s01_3661 |

Festum and slogans

| JP | English | first |
|---|---|---|
| フェストゥム | Festum (singular and plural) | s01_2005 |
| スフィンクスＡ型種 / Ｂ型種 / Ｄ型種 | Sphinx Type A / B / D | s01_2d98 / s03_35e8 / s04_4e71 |
| コアギュラ型 | Coagula type | s04_4bbe |
| あなたは…/そこにいますか… | "Are you... there...?" Fix one wording for the whole game: "Are you there?" Kazuki says it only when assimilated | s01_418e, s02_3e99, s03_3cf9, broken off s04_557a |
| 機動侍ゴウバイン / ゴウバイン | Mobile Samurai Gouvain / Gouvain [?] | s03_24f6 / s03_2534 |

---

## 4. Voice notes

**Kazuki (KAZ)** 俺. Quiet, trailing off (…), modest; roars in battle.
- 総士, 甲洋, 剣司, 衛 by first name with お前 to boys: s03_111b お前この島のこと, s02_25f7 お前の犬か？, s03_2195.
- Girls by surname, bare: 羽佐間 s01_13b5, 遠見 s01_2902. **But** in stage 4 battle orders he says 翔子: s04_445e, s04_4681, s04_4858 (against 羽佐間 in s04_2b4f and s04_6056). If English keeps "Hazama" in talk, choose deliberately; he is still "Tomi" (遠見) to Maya in orders, s04_3b5d.
- Polite です/ます to adults: Kariya s01_2494, s02_2abd; Kodate s03_17f4, s03_18fb. Plain to his father 父さん: s03_14a8, s03_153d.
- Catchphrase: 何がなんだか(わからない) s01_29a3, s02_1ba1, s02_2083, s03_153d. Render it with one recurring phrase ("I don't know what's going on"). Habitual …そうか, 大丈夫.

**Soshi (SOU)** 僕, to boys お前 (s01_21e9, s01_2374, s02_1c46), to girls きみ (s04_6b43, s04_6bd7). Calm, precise, cool; short radio orders in the plain imperative (s01_36fb, s04_3b85).
- 一騎, 甲洋 by first name; 遠見, 羽佐間 by surname (s04_3d3c, s04_463b); machine name for routine orders (マークジーベン、敵の攻撃に移れ), personal name when alarmed (s04_5a26, s04_5ff4). Keep that switch.
- To Fumihiko: polite, s02_398d そのようですね, s02_39ee 了解.
- Warm only with Kazuki: s01_28b7, s02_1dea 僕を信じてくれ, s03_13a5. Dry wit s02_1d9a 考えるのは僕の仕事さ. Sentence end さ, だ.

**Maya (MYA)** 私. Bright, friendly, plain speech, ー and ね, よ. 一騎くん s01_137d, 皆城くん s01_1e10, 春日井くん s04_1a92, 翔子 s01_14aa, 狩谷先生 s02_1f86. です/ます to teachers: s02_1480, s04_121d. Perceptive and careful when serious: s02_20c5, s02_2105. Uses あなた to Soshi when upset: s02_16b5. In battle eager: s04_3c1c 任せて！, s04_3d60.

**Shoko (SYO)** 私. Soft, hesitant, apologetic: うん…, ごめんね, う、ううん. s01_1481, s01_2b13, s04_2b72, s04_2bdd. 一騎くん s01_139e onward, 春日井くん s01_151c, 皆城くん s02_173e, 真矢 s01_1d75, お母さん s04_158f. Soft feminine ending: s01_1dd4 のかしら, s04_44b0 わかったわ. Hidden steel: s04_1601, s04_16c1. Under altered consciousness she screams with rough verbs: s04_6018 出て行けぇーっ！

**Koyo (KOU)** 俺. Kind, nervous, starts by stammering: あ、いや s01_1693, そ、そんな無茶な s01_1d1a, か、一騎！？ s02_25de. 羽佐間 s01_1501, 遠見 s01_162c, 一騎 s02_261c, 総士 s04_654b, teacher 先生 s01_1c1e. Polite to Yoko s04_111b. Forced cheer when relieved s04_2a65.

**Sakura (SAK)** No first person in 1-3 except 私 (s03_1fe0). Tomboy, bossy: よ, ～な, imperative. s01_17e8, s01_1cea びびってんじゃないよ！, s03_20b8, s03_20f0. Boys by first name: 一騎 s01_17e8. 父さん for her father s02_119b, はい？ and ええ to Kariya. Called 姉御 by Kenji (s01_1813) and Mamoru (s01_18ab): "boss lady"/"Sis"; one word for the whole game.

**Kenji (KEN)** 俺, お前. Loud, slangy, self-important: うるせえ s01_1743, つけねェとな s01_177d, わけわかんねえよ s01_1b41. Boasts: s03_21cb 俺は生徒会長だからな, s03_2359 忙しい身の上だ. Polite to Kariya s02_1234.

**Mamoru (MAM)** 僕. Cheerful, childish, よ and ね, extended なぁなぁ: s01_115e, s01_199a, s01_1c3b, s03_2482, s03_255f. 姉御, 剣司, 一騎, 総士 by first name. Gouvain mad.

**Yukie Kariya (YKI)** 私. Teacher, now officer: brisk feminine のよ, わ, なさい, ちょうだい; sarcasm; ends on いいわね！？ s01_2758, s02_1afa. 真壁 when acting as officer (s01_2469, s04_2032), 真壁くん once in front of the class (s02_17be), あなた s01_2535, 皆城くん s02_2bb8, 要さん s02_115f. To the class softer: s01_1bf5 ごめんね. Stock line: この島の物資には限りがあるのよ s01_25cb, s02_1987, s03_1b45, s04_21a9; same English each time. She says ここの連中 "the people here" as an outsider (s04_1f90): keep the distance, it is probably a plant [anime].

**Fumihiko (FMI)** 俺 to his son s03_14d8. Terse, gruff: いかん, だろう s03_1514, 投入する s03_15c3, 急げ s03_1658. Grunts at home s01_12b8, s01_1338. As commander: 乙姫くん, orders s02_39aa. Affection only after a pause s03_166b.

**Tamotsu Kodate (TMT)** 俺. Genial neighbour turned engineer: よう一騎くん s03_1688, よろしくな s03_16df, おっと s03_19ea; clear explanations in だ/だろう s03_1846, s03_1922. Kazuki says 小楯のおじさん.

**Yoko Hazama (YOK)** No pronoun in 1-4. Gentle lecturer, のよ, ね, わ; switches to です/ます when defining (s04_172f, s04_1857). 翔子 s04_154d, 真壁くん s04_1857, 皆城くん s04_193f, あなた達 s04_12de. As mother: s04_15c1 無理しちゃ駄目よ？ Shoko calls her お母さん in class.

**Tsubaki (TBA)** Only heard, no text in 1-4. Michio, Canon, Yumiko and Yoji do not appear in stages 1-4.

---

## 5. Sense traps

Stage 1
- s01_111c また聞こえるかな: "hear *it* again", the voice on the radio, not "can you hear me".
- s01_1191 やっぱ本物だぁ: the voice is real. Not a person.
- s01_1428: see jokes. だから refers to feeling well today, but the point is the tease.
- s01_1a26 いや、別に: Soshi is hiding that Tokyo no longer exists. "...No, nothing much." Keep it hollow; s01_19c3 "Tokyo was... surprisingly ordinary" too.
- s01_1a46 ！？ then s01_1a64 何か言った総士？: Mamoru takes the unsubtitled voice for Soshi.
- s01_1ac5 まただ！: the voice again, not Kenji's "again" about an attack.
- s01_1bf5 ごめんね: she is excusing herself for leaving. Not guilt.
- s01_1f44 楽園だよ: literally "To paradise." Do not explain.
- s01_2238 でも、この目じゃ…: "But with this eye..." Singular: Soshi is blind in one eye, and Kazuki caused it as a child [anime]. s01_2271 ……！ is guilt, which is why he gives in. Not "with these eyes".
- s01_20cd 順を追って: "Let me explain step by step."
- s01_2494 to s01_24e0: 上出来 is praise ("Excellent for a first try"), not "passable".
- s01_266c まあまあね: grudging "not bad", 今後に期待します "I expect more from now on".
- s01_27af 先が思いやられるわ: "I dread to think what lies ahead." Not concern for him.
- s01_28b7 頑張ってくれよ: Soshi is asking, almost pleading. "I'm counting on you."
- s01_2bb8 父さんたちを: a lie, "Dad and the others", the grown-ups.
- s01_2d83 先生が？: "You, Ms. Kariya?" (he knows her as a school teacher).
- s01_2f6a 捉えて: grab and hold the enemy; ホールド in the hint is the game term (HOLDING).
- s01_3185 使い手の技術次第で: "depending on the wielder's skill".
- s01_3a1e 答えるな: do not answer *the Festum's* question. Must not read as "don't answer me".
- s01_38d0, s01_38eb: voice "from inside my head"; Crossing goes straight to the audio-visual cortex.
- HIT_*_FROM_MYFAF: the player hit his own side; HIT_*_FROM_ENEMY: enemy did. The tone differs, rebuke against alarm.
- s01_42b4 戦況は悪くなる一方: "will only get worse".

Stage 2
- s02_1223, s02_1263 亡くなられた: respectful "passed away".
- s02_12f8 無理もないわね: "no wonder". Same phrase s02_13bc.
- s02_13f8 目を逃れ: escape the Festum's notice.
- s02_15e7 同じ人間たちからも: "even from fellow human beings". First hint that humans are enemies too.
- s02_186a, s02_188d もっとも: "Then again". キープしてもらわないと困る: threat, not request.
- s02_1987 / s01_25cb: nearly the same line, にも/もちろん differ. Use one base sentence.
- s02_1ad9 まさか: "Of course not!", not "Could it be".
- s02_1ba1 正直言って何がなんだか: modest and truthful; Soshi's それでいい "That's fine, that's how a Fafner fights" answers *not knowing what you do*.
- s02_1f86 「あなたたちにも関係あること/だから見ておきなさい」: Maya quotes Kariya. Single quotes inside her line.
- s02_2007 別に怖いとか: he was not afraid because he had no time to think. Not bravado.
- s02_223e わざわざ来てくれて: "for coming all this way (to see me)".
- s02_2326 働く: work at Alvis; s02_239a 戦うために？ is about *him*.
- s02_265b ウチの親には: his parents above all must not know. Unhappy home [anime]; keep the light surface.
- s02_2ad8 何か問題でも？: cold "Is that a problem?"
- s02_2af9: "On our side... there's only me, right?"
- s02_2a5c 話を戻すわよ: "Back to business."
- s02_376e あと１体: "one *more* to go". Player has killed two of three.
- s02_3899 それは「ノルン」: Soshi says *it* protects the island as we do.
- s02_394d 乙姫くん: a man in authority using くん to a girl. "Tsubaki-kun" under the honorifics ruling. 地下の = she is kept below ground.
- s02_3fbf 何を迷ってる: "What are you hesitating about?" Not lost.

Stage 3
- s03_1159 島を出る: Soshi left for "Tokyo".
- s03_11f2 これが普通だったんだ: the war is the normal state of the world, the peace was the exception.
- s03_14d8, s03_1514: "I'm the commander here. I can't very well not be."
- s03_1846 そういうことだ: "That's the idea."
- s03_18b5 能動的に運用: use it more offensively. Mechanic's jargon; Kazuki needs it simplified.
- s03_1ad1 期待できそうね: praise from Kariya.
- s03_1c71 やる気あるの？: "Are you even trying?"
- s03_1ceb 学生気分: "playing at being a student".
- s03_1de0 最高…ってわけにはいかないな: false start: "Great... is not the word."
- s03_1e5a 慣れてもらわなければ困る: "You'll have to." Mild pressure.
- s03_20b8 目を回す: faint or get dizzy. Not "roll your eyes".
- s03_2195 どうして今頃: "at this hour".
- s03_2305 いちいち引っかかる言い方: "Everything you say rubs me the wrong way."
- s03_2391 用がなければ: Kenji's grand exit.
- s03_2615 ある意味すごいよ: backhanded admiration.
- s03_33d2 悔やんでも仕方ない: "No use regretting it."
- s03_3503, s03_34c4: "one unidentified Festum".
- s03_3592 例のフェストゥム: "*that* Festum", the unidentified one from s03_34c4.
- s03_3b25 航空機動力: air mobility, not aircraft engines.
- s03_3de4 いい的: sitting duck.

Stage 4
- s04_111b: starts mid-lecture with "...So". Koyo sums up what he has heard.
- s04_13be 動かせてたじゃない: "you *did* move it in training, didn't you?"
- s04_1664 気にしないで: said to Koyo, politely shutting him out.
- s04_17d3: must be general, or the "why look at me" joke dies.
- s04_19dd はぁ…: tired breath, not a sigh of boredom; s04_1bb4 はぁ… is a sigh.
- s04_1a92: 私と一騎くんも行くよ: Maya volunteers Kazuki without asking, probably for Shoko's sake.
- s04_1efc そんなことはどうだっていいわ: "I don't care about that!"
- s04_2233 消耗品扱い: "treat them as expendable".
- s04_22ae このザマ: "What is this disgrace?" s04_22e8 体たらく: "pathetic state".
- s04_247b 色々とね: evasive; the Siegfried System is wearing him out [anime]. Keep "This and that."
- s04_258f 私のお母さん: = Dr. Tomi.
- s04_293a どう思ってる: "How do you feel about her?" Kazuki hears it as "what is she to you".
- s04_29c7 違わない: Koyo hurriedly *agrees* they are friends.
- s04_2c2c やっぱり自分の足で走ると: contrast with running in the Fafner.
- s04_2db5 嫌なこと言って: Kazuki apologises for touching on her illness.
- s04_2ede: he truly does not understand. Not a hint that he does.
- s04_30f5 なんだったら: "If you like", sarcastic, completed by s04_312f "if you're confident".
- s04_4b7b 新手: "a new enemy", not a "new trick". Also the title of stage 5.
- s04_4c8f 貼りついてきた: it has latched on.
- s04_539c ファフナーだけで: with the Fafner alone, no support.
- s04_5681 考え事はいいが: "Thinking is all very well, but..."
- s04_5a62, s04_5a9c: Soshi loses control of Maya; "Listen to my orders!" is a plea.
- s04_6018 一騎くんの島: "Kazuki-kun's island", her real motive slipping out. Do not normalise to "our island"; s04_6cef 私たちの島 is the calm version.
- s04_620b 今のは羽佐間のミスだ: Kazuki was shot by Shoko.
- s04_67d8: Koyo asks Soshi to tell Kazuki "sorry": friends cannot talk to each other directly, only through Soshi.
- s04_690b やった！: Koyo rejoices, having shot the *friendly* Norn.
- s04_6a52, s04_6b10: spoken by first-timers seeing what Kazuki faced.
- s04_6b43 適正では: "going by your aptitude".
