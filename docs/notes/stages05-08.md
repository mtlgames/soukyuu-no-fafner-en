# Stages 5-8: pre-translation reading notes

Ids are written `s05_111b` = `work/dump/stage05.txt` line `111b` (same as `id` in `script/stage05.json`).
Names and terms below are PROPOSALS. `glossary.md` is empty, so nothing here is binding until the controller fills it in.
"Inferred" = deduced from label names and text; I did not check it in the event bytecode or on screen.

Arc: Stage 5 commander and Shoko captured, Human Army attacks the island -> Stage 6 rescue flight, desert ambush -> Stage 7 assimilated sister island -> Stage 8 crash landing in ruins. The rescue itself is stage 9.

---

## 0. Shared blocks and how variants work (all four stages)

- `CHANGE_*`, `FRI_*`, `NORN_BARRIER`, `HOLDING` are **byte-for-byte the same text in stages 5-8** (checked by script; `HOLDING` is absent from stage 7). Translate once, copy everywhere. Across all 14 stages the only one that differs from stage 5 is stage 1's `CHANGE_SNIPE`.
- `RESULT_GOOD / NORMAL / BAD`: mutually exclusive, one per clear.
- `INTERVAL_<NAME>`: optional talks at the player's choice; each must stand alone, never assume another was seen. `INTERVAL` without a name (stage 5 only) is the common scene.
- `FRI_<ORDER>_<NAME>` (ATTACK, DOBEST = all-out, HELP, ESCAPE, WAIT): each block holds **two alternative exchanges** (lines 1-3 and lines 4-6: Kazuki asks Soshi, Soshi orders the pilot, pilot answers). Lines 4-6 are not a continuation of 1-3. (inferred)
- `GETOUT_ / HP_x_50 / HP_x_30 / DOWN_ / HIT_x_FROM_MYFAF / HIT_MYFAF_FROM_x / HIT_LINST|LWEAPON_FROM_x / ASSIMIL_x_60`: only for wingmen in that sortie. ACHT = Kenji, FUNF = Mamoru, DREI = Sakura, SIEVEN = Maya, VIER = Koyo; MYFAF = Kazuki (Mark Elf). HP_30 = altered-consciousness breakdown.
- `COMMENT_FRIENDS_1/2/3`: one comment per wingman present, each with Soshi's reply directly under it. Not one conversation. When Soshi repeats a reply under two pilots (s07_5fb9 = s07_60a1; s08_658f = s08_65eb; s08_663e = s08_66af = s08_6727), those are variants: use identical English. 両機とも = "both of you" (two wingmen in the field).
- Failure endings: `HP_MYFAF_00`, `ISLAND_BREAKDOWN` (5), `VAN_TPT_1` (7, 8: transport destroyed, Soshi dead), `ZONE_RUNAWAY`, `ASSIMIL_MYFAF_100` (8).
- No event in 5-8 varies on a friend being alive or dead. Shoko survived stage 4 here, Koyo is present and healthy, all pilots are alive.

Battle radio style: 3 short lines, clipped. Pilot replies are personality tags (Kenji stammers and complains, Mamoru roars like a tokusatsu hero, Sakura scoffs, Maya bright, Koyo steady).

---

## 1. Synopsis

### Stage 5: Human Army attack on Goruto Island (剛瑠島), typhoon

**PROLOGUE**
1. Meeting room, Fumihiko, Yukie, Soshi. They have just watched a message from the New UN. Soshi: the tone has softened (態度を軟化), in effect it is a request for rescue (救援要請).
2. Soshi suspects a trap (罠). Yukie objects: he is reading too much into it, negotiate. Soshi, icily: she takes the New UN's side, "like one of their own people" (s05_140b). Yukie: "!!". He offers a non-apology (s05_145f). Dramatic irony: she really is suspicious; keep his barb a hint, not an accusation of proof.
3. Fumihiko has already decided: go to THEIR base and talk. "虎穴に入らずんば虎子を得ず" (s05_15cc). Soshi attaches one Fafner as escort.
4. Soshi asks Shoko to be the escort. She blurts "一騎くんのおじさん" then corrects to "真壁司令" (s05_1739). Mark Sechs has the flight unit; she is best suited. "君にしかマークゼクスは使いこなせない" wins her over.
5. Bathhouse at Mamoru's home, after training: Kenji, Kazuki, Mamoru. Kenji wants girls in the view; Mamoru: "this is the men's bath" (s05_1ab8). Kenji lists Seri (second-year, who turned him down), Dr. Yumiko, Kuramae from class: "so, basically anyone?" (s05_1c30).
6. Innuendo gag (below). Then Kenji turns on Kazuki: Tomi or Hazama? Kazuki is saved by the alarm (Yumiko on the PA).
7. Kenji and Mamoru run too: as of today they are official pilots. Kenji: this will boost my pick-up success rate.
8. CDC/briefing: Sakura is now a pilot as well. Mamoru wears his Goubain helmet and refuses to take it off.
9. Soshi: today's enemy is not Festum but humans. Explains the New UN; the island's position has been found; the commander went to talk, he and Shoko are out of contact. Kazuki angry that frail Shoko was sent; Sakura tells him to calm down.
10. A New UN armed fleet is coming, wanting the Fafners. Kazuki: why fight humans? Soshi: whoever attacks the island must be driven off; no talks without winning first.

**RESULT** (Yukie to Kazuki, calls him 真壁): GOOD praise, "you'd do fine even off the island", details from 皆城くん later (foreshadows the mission). NORMAL: too many losses, wasting supplies. BAD: "anything to say for yourself?"; she knows he was reluctant.

**INTERVAL (common)**: Soshi, Koyo, Kazuki, then Yukie. A pilot captured last night revealed where the two are: a Human Army base. Koyo frantic for Hazama; Soshi says the commander comes first. Kazuki calms Koyo: Dad is more dependable than he looks (running line, returns s07_2285). Giant transport leaves at dawn with the Fafners and the Siegfried System.
- `_SOSHI`: loading the plane, 27 minutes late; Soshi shouts polite orders at the crew (s05_373d, s05_37ec) and turns to Kazuki in plain speech.
- `_MAYA`: Maya on the rock face, Kazuki came by the hiking trail. She used to think people outside lived normally; now she is scared to leave.
- `_SAKURA`: jujutsu practice. She throws Mamoru, then Kazuki, again and again. Alone at the end: why fight enemies who are not Festum, not her father's killers?
- `_TSUBAKI`: Kazuki alone chases a glimpsed figure down an unknown long staircase to a person in a capsule. No name given. It is Tsubaki Minashiro (stage 1 has a matching scene; he recognises her in s11_1b6a / s13_19a8 "地下のカプセルにいた…"). Keep gender unstated: "someone", "a person".

**BRIEFING** (Yukie): Human Army uses Gnosis Models, weaker than Fafners; typhoon cover. Helmet gag (below). "Whether you use this idiot is up to you" to Kazuki: the player picks wingmen.

**Battle**: Escort ships and Gnosis Models head for Goruto. `VAN_SHIP_1-3` ships sunk one by one, `VAN_GNO_1` contacts identified, `VAN_GNO_2` Kazuki shaken at having shot down people; Soshi confirms the pilots bailed out; typhoon wind. `STAGE_CLEAR` "終わった…". `ISLAND_BREAKDOWN` = loss.
- `COMMENT_FRIENDS`: Koyo "why war between humans"; Sakura the same; Soshi's chilling "they are our enemy, same as the Festum" (s05_85bf, s05_862c; same line, two variants).

**Jokes**
- s05_1d5b すごく乱暴にするから…痛いし, s05_1db9 足腰立たなくなるまでやるんだもん。僕、体が持たないよ: sounds like sex, means jujutsu practice (reveal s05_1e3d). English must stay ambiguous: "She's so rough... it hurts...", "She keeps going till I can't even stand. My body can't take it!" Do not say "train/spar" before s05_1e3d.
- s05_1eb5 Kenji: "do you realise how that sounded?" Mamoru's "?" = no idea.
- s05_1c30 よーするに誰でもいいの？: deadpan.
- s05_249f Mamoru in hero voice and 俺 (normally 僕): このヘルメットは俺の心に燃える正義の証！ Repeated and cut off in s05_4291 このメットは俺の心に燃える…; use the same wording so the callback works.
- s05_42ba Yukie "I'll give you three seconds." s05_42dd/42e6/42f1 `・` `・・` `・・・` = the three seconds ticking. s05_4305 "はい…" total collapse. Keep the dots growing 1-2-3.
- Payoffs: s08_2045 she kept the helmet; s08_21bb.

### Stage 6: desert ambush, first Canon and Michio

**PROLOGUE**
1. Boarding the transport: Kazuki amazed; Soshi: never hidden, just never needed, "never thought we'd use it for this" (softer けどね).
2. Maya: humans fighting humans is wrong; apologises, since Kazuki is going to save his father (おじさん). Kazuki agrees with her.
3. Kazuki sent off to check his Fafner. Maya presses Soshi: why not give the New UN the Fafners, why not cooperate? "I can't tell you now." "ずるいよ。皆城くん。" He insists: we are only getting our friends back.
4. Alone, Maya: I still don't understand, 皆城くん (s06_17f9, said to herself).
5. In flight: Kazuki finds Maya at the window: nothing but desert and ruins. Hit from directly below; Human Army ambush.

**RESULT** (now Soshi, not Yukie): GOOD / NORMAL (no proper repairs while travelling) / BAD "これで勝ったといえるのか？".

**INTERVAL**
- `_SOSHI`: Kazuki lost the simulation three times; Soshi: coordinate with your wingmen (僚機). A gameplay hint.
- `_KENJI`: mispronunciation gag (below).
- `_MAMORU`: gloomy; Kazuki assumes worry for the island, really he is missing the newest manga magazine. Then heroic resolve. Kazuki: 長生きするよ、あいつは… (s06_2330).
- `_KOYO`: Koyo at the window thinking of Hazama; false alarm, "fighter" was a bird. Kazuki reassures.

**BRIEFING**: Soshi takes over; Yukie stayed behind. Land in the desert and remove the Gnosis Models. Sandstorms.

**Battle**: tornadoes; `VAN_GNO_2` enemy calls reinforcements; `VAN_GNO_3` a red unit arrives, Canon: "あれがノートゥングモデルか"; `HP_BABALON_50` Michio's blue unit joins; `HP_BABALON_00` Canon withdraws (赤いヤツ); `HP_MTHERION_00` Michio withdraws (青色の機体). `STAGE_CLEAR`: after Kazuki and Soshi, a cut to Michio and Canon talking: next time she will win; "すぐにな…".
- Kazuki's side does not know their names: only "red one / blue one / New UN reinforcements". Do not put Babalon/Megatherion or Canon/Michio in their mouths. Michio says カノン aloud only to her (s06_4ec1).

**Jokes**
- s06_1e26-1fc5 Kenji says シュミレーション for シミュレーション (a very common Japanese slip). Kazuki quotes only the wrong half: s06_1e6c「シュミ」レーション？, s06_1ed9「シミュ」レーションだろ？. Needs an English slip. Options: (a) "simyalation" vs "sim-u-lation"; (b) malapropism "stimulation" ("Fight me in stimulation!"), funnier, but adds innuendo. s06_1e26, 1e6c, 1e91, 1f15, 1fc5 wrong form, 1ed9 right form. s06_1c59 (`_SOSHI`) uses the correct word: keep it correct.
- s06_202d "Something's flying outside!" = classic escape trick; s06_20b4 "I'll call it a draw today!" shouted while running.
- s06_2225 the worry was about a manga magazine.
- s06_25c1 "sorry... it was a bird."

### Stage 7: assimilated sister island

**PROLOGUE**
1. Soshi and Koyo at a monitor: an island like Tatsumiya, built by the Arcadian Project. There are others; their number and places are not disclosed even to Soshi.
2. Soshi wants to land and look. Koyo: no time, Hazama is waiting! Soshi: hostages are safe until the New UN has all it wants (the Fafners). Odd: no camouflage mirror up.
3. Koyo is ordered to stand by in the Burg; sulks. Tells Kazuki, who trusts Soshi's judgement.
4. Attack. Koyo: "I told them not to!" Yumiko: Festum surround the airfield, Grendel type. Soshi: the island had been assimilated. No take-off yet; fight.

**RESULT** (Soshi): GOOD "can't find a fault"; NORMAL; BAD "nearly got everyone killed"; "don't apologise to me".

**INTERVAL**
- `_SOSHI`: rare weak moment. "Was I wrong?" Kazuki: I'd have done the same. Tone: quiet, close friends.
- `_MAYA`: will Tatsumiya end like that too? Kazuki: we will protect it. She cheers up: がんばろっ！！
- `_KOYO`: worry for Hazama; politely remembers Kazuki's father; "お姫様を助けに行こうか！" (s07_236e, joking, the princess = Shoko).

**BRIEFING** (Soshi): hold off Festum until take-off; Grendels are small, watch friendly fire.

**Battle**: `HIT_TPT_FROM_ENEMY`; `VAN_TPT_1` loss; `ASL_GRENDEL` Grendels cling to the machine; `APPEAR_ARU` the Arrhenothelys types that spawn them; `VAN_ARU_1-5` countdown (the sixth ends the stage, inferred from "あと一息"); `STAGE_CLEAR`.
- `COMMENT_FRIENDS_1`: Maya and Kenji ask if anyone lives here: chance of survivors nil. `_2`: Sakura asks for her solo kill count; Soshi: "nobody told you to compete" (s07_623f).

### Stage 8: crash landing by the gas tank

**PROLOGUE**
1. Fire from the ruins below. Present: Kazuki, Soshi, Sakura, Yumiko (at the controls or the sensors). Sphinx Type A. The plane is losing height. Sakura wants to sortie; Soshi: can't, emergency landing.
2. Yumiko finds open ground, then sees a gas tank right next to it. Too late; touchdown; won't stop.
3. Sakura: "Don't you wimp out! We WILL make it!", "I'm not dying before I avenge my father!!" Silence; stopped. Festum all around: 一難去ってまた一難 (s08_14df).

**RESULT** (Soshi): GOOD adds "the commander and Hazama are very close now".

**INTERVAL**
- `_SOSHI`: asks how the pilots are, a bit awkward about caring ("別に…"); sole commander of this operation.
- `_SAKURA`: maintaining her Fafner; hates Festum for her father; brusque "now see to your own machine" (s08_1be9).
- `_KENJI`: looks homesick; it is because he can't pick up girls above the clouds. "イケメン生徒会長！近藤剣司様".
- `_MAMORU`: Kazuki bumps into him; foil, cans, cardboard: he is rebuilding the Goubain helmet. Kazuki: Soshi will confiscate it.

**BRIEFING** (Soshi): repair time; fuel remains in the tank; explosion would take the plane.

**Battle order**: Sphinx A -> `VAN_ENE_2` Coagula types from above -> `TPT_WAIT` repairs done but Coagulas hold the sky -> `VAN_ENE_4` "bad news", Sphinx Type B -> `TPT_GO` plane leaves, Kazuki stays behind, "I'll come back for you!" -> `TPT_RUNAWAY` plane safe -> `VAN_SPE_1` -> `STAGE_CLEAR`. `TPT_WAIT` presumably plays only when Coagulas are still alive (inferred). `VAN_TPT_1` loss.
- `ASSIMIL_MYFAF_60` warning, `ASSIMIL_MYFAF_100` game over: Kazuki, taken over, speaks the Festum's line (s08_4e4f).
- `COMMENT_FRIENDS_3`: Maya on her own skill; Koyo restless for Hazama.

**Jokes**
- s08_1d33 ナンパがッ！ナンパができねえじゃねえかァ！ build-up of s08_1cdc "above the clouds with nothing...".
- s08_1f62 junk list -> s08_1fc5 Goubain helmet; s08_2001 あの変なメット; s08_2108 "you're... going to wear that?"; s08_21bb.
- s08_559f レッツ！ゴウバイィィン！: pun "Let's go" + ゴウバイン. "Let's! GOOOUBAAAIN!" keeps it if the name starts with "Go".
- s08_5759 復活！ゴウバイン！！: toy-advert announcer style, "Goubain! Resurrected!!"

---

## 2. Speaker codes

Checked every line's speaker against the voice id in `script/stage05-08.json`: no mismatch. By sense, no wrong speaker found.
Missing codes (system help texts starting with a button or 照準を/ロックオン are rightly speakerless):

| id | text | real speaker |
|---|---|---|
| s05_3898 | …… | Maya (on the rock face) |
| s05_42dd, 42e6, 42f1 | ・ ・・ ・・・ | nobody: the 3-second countdown (Yukie waiting) |
| s05_66ab | …… | Kazuki |
| s06_1372 | …… | Kazuki |
| s06_1830 | …… | Maya (at the plane window) |
| s06_235d, 237b | …… | Koyo |
| s07_17aa | ！ | Koyo and Kazuki both |
| s08_172e | …… | Kazuki |

---

## 3. Terms

Shaky English is marked (?). Event labels in the game data support the marked spellings.

### People
| JP | English | first use |
|---|---|---|
| 真壁司令 / 真壁 | Commander Makabe / Makabe (Fumihiko; Yukie also calls Kazuki 真壁) | s05_1739 / s05_2f49 |
| 総士, 皆城くん | Soshi, Minashiro-kun | s05_1495, s05_13de |
| 狩谷先生 | Kariya-sensei (Yukie Kariya) | s05_13ab |
| 羽佐間, 翔子 | Hazama, Shoko | s05_1878, s05_2965 |
| 一騎 | Kazuki | s05_1739 |
| 遠見 | Tomi (Maya) | s05_1fec |
| 弓子先生 | Yumiko-sensei (school nurse's office) | s05_1bd0 |
| 芹ちゃん | Seri-chan (Seri Tachikami) | s05_1b2f |
| 蔵前 | Kuramae (Karin Kuramae) | s05_1bff |
| 咲良 / 要 | Sakura / Kaname | s05_1d13 / s05_57cb |
| 剣司, 近藤剣司 | Kenji, Kenji Kondo | s05_1e3d, s08_1db7 |
| 衛, 小楯 | Mamoru, Kodate | s05_19a8, s05_4217 |
| 甲洋 | Koyo | s05_3337 |
| カノン | Canon | s06_4ec1 |
| ゴウバイン | Goubain (?) (hero of Mamoru's favourite manga, name of his helmet and persona; start with "Go" for s08_559f) | s05_23f8 |

### Places
| JP | English | first use |
|---|---|---|
| 竜宮島 | Tatsumiya Island | s05_2a5e |
| 剛瑠島 | Goruto? Goryu? Goru Island (?) **reading not given in these stages; look it up, do not guess.** Sister islet, first in s03_3242 | s05_654e |
| アルヴィス | ALVIS (in s07_121f and s07_1fe6 it means the island/fortress itself) | s05_210d |
| 登山道 | hiking trail | s05_38c6 |
| ブルク | Burg (?) (German; Fafner hangar) | s07_1638 |
| 新国連(軍)基地 / 人類軍の基地 | New UN base / Human Army base | s05_1521 / s05_32c8 |

### Organisations and systems
| JP | English | first use |
|---|---|---|
| 新国連 | New UN (alt. Neo UN) | s05_111b |
| 新国連軍 | New UN forces | s05_2a5e |
| 人類軍 | Human Army (military arm of the New UN; the script mixes 新国連軍 and 人類軍 freely for the same enemy) | s05_32c8 |
| ＣＤＣ | CDC | s05_2178 |
| 警戒警報 / 非常呼集 | alert / emergency muster | s05_2148 / s05_235d |
| アーカディアン・プロジェクト | Arcadian Project | s07_11ac |
| ジークフリード・システム | Siegfried System | s05_3606 |
| 偽装鏡面 | camouflage mirror (field) (?) | s07_1585 |
| 変成意識 | altered consciousness (pilot's personality shift when linked) | s05_70ae |
| 同化 | assimilation / assimilate | s05_438d |
| 適正レベル | aptitude level (適正 is a typo for 適性) | s08_67b6 |
| 換装地点 / コンテナ | re-arming point / container | s05_6e2a / s06_524b |
| 支援兵器 / 防衛兵器 | support weapon / defence weapon | s05_69dd / s05_7239 |
| 戦闘区域 | combat zone | s05_6cd5 |
| 要流柔術 | Kaname-style jujutsu | s05_1e3d |
| 飛行ユニット | flight unit | s05_17e6 |

### Machines
| JP | English | first use |
|---|---|---|
| ファフナー | Fafner | s05_1608 |
| マークエルフ | Mark Elf (Kazuki) | s06_5096 |
| マークドライ | Mark Drei (Sakura) | s05_5612 |
| マークフィアー | Mark Vier (Koyo) | s05_5189 |
| マークフュンフ | Mark Fünf (Mamoru); マークヒュンフ in s08_56eb is a typo, same unit. Check the font has "ü" | s05_5a95 |
| マークゼクス | Mark Sechs (Shoko) | s05_17e6 |
| マークジーベン | Mark Sieben (Maya) | s05_28a3 |
| マークアハト | Mark Acht (Kenji) | s05_5f73 |
| ノートゥングモデル | Nothung Model (what outsiders call ALVIS's Fafners) | s06_4c14 |
| グノーシスモデル | Gnosis Model | s05_40c6 |
| (label BABALON) | Babalon Model: Canon's red unit; not named in 5-8, ベイバロン from s11 | s06 label |
| (label MTHERION) | Megatherion Model: Michio's blue unit; メガセリオン from s11 | s06 label |
| ノルン | Norn (support drone, throws a barrier) | s05_44c1 |
| 輸送機 | transport (plane) | s05_35c8 |
| 武装艦隊 / 護衛艦 | armed fleet / escort ship | s05_2a5e / s05_654e |

### Festum types
| JP | English | first use |
|---|---|---|
| フェストゥム | Festum (no plural -s) | s05_12d7 |
| グレンデル型 | Grendel type (small, swarming) | s07_185d |
| アルヘノテルス型 | Arrhenothelys type (?) (Gnostic Greek arrhenothelys, "male-female"; label only says ARU) | s07_4783 |
| スフィンクスＡ型種 / Ｂ型種 | Sphinx Type A / Type B | s08_11b7 / s08_4a51 |
| コアギュラ型 | Coagula type (label COAGULA) | s08_469f |

### Weapons (labels in brackets)
| JP | English | first use |
|---|---|---|
| マインブレード | Mine Blade [MINEBLADE] | s05_4527 |
| レールガン | Railgun | s05_45f4 |
| ドラゴントゥース | Dragon Tooth [DRAGONTOOTH] | s05_4689 |
| ロングソード | Long Sword [SWORD] | s05_4748 |
| ピラム | Pilum | s05_47cd |
| ルガーランス | Luger Lance [LUGERLANCE] | s05_4853 |
| デュランダル | Durandal | s05_48d9 |
| ゲーグナー | Gegner | s05_4961 |
| ガルム-44 | Garm 44 [GARUM44] | s05_4a2d |
| スコーピオン | Scorpion | s05_4af7 |
| プラズマライフル | Plasma Rifle | s05_4b80 |
| 次元砲 | Dimension Cannon [DIMENSION] | s05_4c61 |

### Slogans and set phrases
| JP | English | first use |
|---|---|---|
| あなたは…/そこにいますか… | "Are you... there...?" Must match the full Festum line あなたはそこにいますか (s01_418e, s02_3e99, s03_3cf9). In 5-8 only once, spoken by Kazuki after assimilation | s08_4e4f |
| 俺の心に燃える正義の証 | "proof of the justice burning in my heart" | s05_249f |
| ゴウバインに任せておけ | "Leave it to Goubain!" | s05_23f8 |
| 以上だ | "That's all." / "Dismissed." (closes debriefings) | s06_1b68 |

---

## 4. Voice notes

**Soshi (皆城総士)** 僕; 君 to Shoko, Maya and the group; おまえ to Kazuki under stress or praise (s05_438d, s07_1994). Superiors: です/ます, cool and cutting (s05_145f). Pilots: plain, commanding ～しろ, ～だ, ～してくれ. Calls: 一騎, 甲洋, 剣司, 衛 by given name; 遠見, 羽佐間, 要 by surname; 狩谷先生, 弓子先生, 真壁司令. Softens only to Kazuki: s06_11d1 思わなかったけどね, s07_1cc5 なぁ一騎…, s07_1eaf 少し気が楽になったよ, s08_1a12 平気だよ. Tics: 以上だ (s06_1b68), 落ち着け, 今は言えない (s06_1618). In battle calls wingmen by unit name for orders, by personal name when alarmed (s05_7ed4 遠見が危ない; s06_5db8 遠見！！).

**Kazuki (真壁一騎)** 俺; お前 to Soshi (s08_1a2f); soft plain speech, ～だよ, ～なぁ. Dad = 父さん (s05_3510). To Yukie です/ます (s05_2f76). Few words, trails off (s05_2cd5 俺は嫌だ！どうしてこんな…). Calls 総士, 甲洋, 剣司, 衛, 咲良, 遠見, 羽佐間. Quietly drops the last line of comic talks (s06_20e3 逃げ足速いなぁ…あいつ; s06_2330; s08_21bb). Reassurer: s05_34ce, s07_211c.

**Maya (遠見真矢)** 私; gentle feminine-neutral, ～だよね？, ～なのかなぁ, no わ/のよ. Calls 一騎くん, 皆城くん, 翔子, おじさん (Kazuki's father, s06_1383). Speaks to Soshi in plain speech and challenges him: s06_163b ずるいよ。皆城くん, s06_15dc. Perks up with がんばろっ！！ (s07_2190). Altered state: reckless, ferocious (s07_59ec 消えろーッッ！！).

**Shoko (羽佐間翔子)** 私; hesitant, で、でも…, then determined: s05_1739, s05_17a2, s05_189d, s05_18f5 私、やります, s05_1941 私…がんばる. Only in the stage 5 prologue.

**Koyo (春日井甲洋)** 俺; friendly plain ～よ, ～だろ, ～な; お前 to Kazuki (s07_174f). Always says 羽佐間, never 翔子 (s05_328c, s05_3703, s06_245b, s07_21ee, s08_6818). Hot-headed about her, otherwise considerate (s07_2241 "of course I'm worried about your dad too"). Altered state: freezes, 俺…どうしたらいいんだ (s05_82ac).

**Sakura (要咲良)** 私, sometimes あたし (s05_85fb, s06_6777); tomboy boss: imperatives ～な, ～しな (s05_2931 落ち着きな, s08_1be9), mixed with ～わ/～わよ (s05_7a82 うるさいわね！わかってるわよ！). Calls 一騎, 総士, 衛, 翔子 without suffix; boys call her 姉御 (s05_1d13, s05_3bd0). Father's killers = the Festum (s05_3e50, s08_1435, s08_1b34). Altered state: charges, くたばれ (s06_5aee, s07_565f).

**Kenji (近藤剣司)** 俺; お前; rough, comic, ～だぜ, ～ねえ, long vowels (s05_195c ぷっはぁ～！, s08_1df7). Self-praise with 様 (s08_1db7 近藤剣司様). Girl-crazy. In the cockpit a coward: stammering わ、わかったよ… (s05_5f9d), もう帰りたい… (s06_67ee), altered state runs away (s05_7051). Calls 一騎, 衛, 総士, 姉御.

**Mamoru (小楯衛)** two voices. Normal: 僕, mild, naive, ～だよ, ～なぁ (s05_1a1d, s05_1ab8, s06_2177, s08_1fc5). Helmet or battle = Goubain: 俺, archaic tokusatsu hero, ～ぜ, 助太刀 (s05_5cfa), 一生の不覚 (s05_76db), 涙をのんで (s07_5152), 平和を乱す輩 (s06_5751), 何用だ (s05_868d). Switch happens mid-line in s06_227d-22b1 (僕は耐えるぞ → 真のヒーロー). Shout names in full.

**Yukie (狩谷由紀恵)** strict teacher: ～わ, ～わよ, ～しなさい; です/ます only to the commander (s05_136b). Calls 真壁, 小楯, 司令, 皆城くん. s05_2f49 上出来よ, s05_3184, s05_4278 外しなさい, s05_4318 このおバカ, s05_144e ！！.

**Fumihiko (真壁史彦)** 私, 我々; 君たち; calm, fatherly-official: ～だ, ～ではないか. Calls 総士くん. s05_1159, s05_1495, s05_14f2, s05_15cc, s05_16e1. The おじさん of Maya, Shoko and Koyo.

**Yumiko (遠見弓子)** PA voice fully formal (s05_210d-2178); in crisis terse reports, ～です (s08_1149, s08_11b7) with slips into ～わ (s08_129d) and a raw まずい！！ (s08_1300).

**Canon (カノン)** no pronoun yet; clipped, military, masculine-neutral ～だ, ～する, no emotion: s06_4c14, s06_4cfe 援護を要請する, s06_4d42 すまない。戦闘続行は不可能だ, s06_4f83 必ず勝つ. No contractions, no exclamation marks.

**Michio (日野道生)** easy-going soldier, rough and warm: s06_4cd9 やつら、なかなかやるな, s06_4dc4 もたねえ！脱出するぜ！, s06_4ec1 やれやれ、ひどくやられたもんだ, s06_4faa. Contractions, slang; gently teases Canon.

**Festum voice (through Kazuki)** s08_4e10 俺…何をしてるんだ？ still him; s08_4e4f no longer him: flat, polite.

Not present in 5-8: Yoji Hino, Yoko Hazama, Tamotsu Kodate, Tsubaki (only seen, never speaks).

---

## 5. Sense traps

### Stage 5
- s05_11c2 救援要請: THEY ask US for help. Not "a rescue offer".
- s05_1288 罠…か。: finishing Fumihiko's sentence, "...or a trap."
- s05_132b 勘ぐりすぎ: "reading far too much into it", stronger than 考えすぎ (s05_129d).
- s05_145f でしたら謝りますよ: cold "if I offended you, I apologise". Not sincere.
- s05_1495 私の腹は決まっている: "I've made up my mind", nothing about stomach or anger.
- s05_15cc 虎穴に入らずんば: "Nothing ventured, nothing gained."
- s05_1739 おじさん: Kazuki's father, not an uncle: "Kazuki-kun's dad... I mean, Commander Makabe".
- s05_17a2 乗ったばかり: "I've only just piloted a Fafner for the first time". The plot point: total beginner.
- s05_1a51 「ただ」なんだい？: quoting Kenji's trailing ただなぁ…: "'But' what?"
- s05_1b79 フラれた: she turned HIM down; subject Kenji.
- s05_1f62 スカシてんだよ: "acting all cool/aloof", not "deceiving".
- s05_2046 お前に気がある: both girls are into Kazuki.
- s05_20ed: cut off by the alarm. Do not let him answer.
- s05_22fe ナンパ: hitting on girls.
- s05_23c0 そこの二人だけじゃ、頼りないだろ？: "those two" = Kenji and Mamoru.
- s05_2517-2559: 人間 = human beings; the contrast with Festum matters.
- s05_25f6 フェストゥム及び人類からをも身を隠す: garbled JP; = "hide from both the Festum and the rest of mankind".
- s05_2690 嗅ぎつけられてしまった: "they've finally sniffed out our position".
- s05_29bd まだ…死んだとは限らない: "we don't know that they're dead".
- s05_2b24 立場の違い: "not everyone who fights the Festum stands on the same side".
- s05_2ef6-2f07: Kazuki has not agreed; Soshi just moves on.
- s05_2f99: "you'd be fine even outside the island" is a hint about the coming mission; Kazuki's はい？ = "Pardon?"
- s05_30a0 無駄遣い: wasting machines/supplies, not money.
- s05_316d いえ: "No, ma'am" (nothing to say).
- s05_34a5 今回はそれがよくわかったよ…: Soshi admits, tired, he could not fill the commander's shoes.
- s05_3510 ああ見えても: "he may not look it, but..."
- s05_38c6 一騎くんは登山道から？: "Did you come up by the trail?"
- s05_3bfa Kazuki comments aside, not to Sakura.
- s05_4154 "outside" is the weather around the island; 強襲 = assault.
- s05_4318 使うかどうか: use him as a wingman.
- s05_4785 使い手の技術次第で: "in skilled hands". Skill of the player.
- s05_4912 威力は期待するな: "don't expect much stopping power".
- s05_4f53 よろしく！: Maya, coming to help: "Counting on you!" Not "nice to meet you".
- s05_50c6 迎え撃つ: "meet them here", standing ground.
- s05_658e 制海権: the ENEMY's sea control is weakening: good news.
- s05_66d9 人間が乗った機体なんだよな？: dread, wants to be told no.
- s05_69dd 狙いづらいが: "I know it's hard to aim, but..."
- s05_6a89 / s05_6adb: labels and texts look swapped (LWEAPON label says "facilities", LINST label says "support weapon"; the FROM_MYFAF pair is the other way round). Probably an original slip; translate what each line says and report it.
- s05_6ff9 etc. 援護を頼む: Soshi asks KAZUKI to cover the named unit.
- s05_7ac1 一騎に…！: "I hit Kazuki...!"
- s05_7f87 当たっちゃった！？: her shot hit him, not "I ran into".
- s05_85bf …僕たちの敵だ: the dots mark his own reluctance.
- s05_8747 反応: sensor contact, not "reaction".
- s05_8813 相手ではないわ: 〜わ is a haughty male villain/hero ending, NOT feminine.

### Stage 6
- s06_11d1 こんなこと: a war with humans.
- s06_1383 おじさん: Kazuki's father.
- s06_1526: subject = the New UN; 早まった = rash.
- s06_163b ずるい: "That's not fair", with "you're dodging".
- s06_16b0 奪われた仲間: "the friends they took from us".
- s06_1725 もう、いい: hurt, ends the talk: "Fine. Forget it."
- s06_17f9: monologue although it ends in 皆城くん.
- s06_1b88: sarcastic rhetorical question.
- s06_1c8c やられた: "I got shot down three times".
- s06_2330 長生きするよ: "That guy's going to live a long life": wry, he hasn't a care. (Mamoru dies in the TV series: keep it light, the irony does its own work.)
- s06_2529 / 25c1: subject is the thing seen.
- s06_2683 この目でさ: "If only these eyes could find Hazama." Wistful.
- s06_2796 下から: from the ground, the plane is above.
- s06_4a41: the sandstorm hit HIM; not an enemy.
- s06_4b17 これで終わりか…: hope, then interrupted.
- s06_4ec1 やられた: Michio's side was beaten.
- s06_4e2b 俺が勝ったのか: disbelief. あいつ = pilot of the blue unit (or both).
- s06_5a5e 自分のことぐらい自分でやれる: Sakura: "I can look after myself!"
- s06_5c5a そこをどきな: "get out of the way!", after hitting him.
- s06_605b 他にも敵がいるのか: he does not realise it was Maya.
- s06_6521 恨み: "What did we ever do to them!?"
- s06_66aa / 6815: Mamoru as Goubain, 俺-style.

### Stage 7
- s07_11ac 作られた島: artificial island.
- s07_1275 知らされてはいない: "we aren't told": even Soshi.
- s07_1488: subject = the New UN; what they want = Fafners.
- s07_1804 だからやめろって言ったんだ: "I TOLD him not to!" aimed at the absent Soshi.
- s07_185d この形は…: she identifies the type from the shape.
- s07_189f 同化されていた: had already been assimilated (past perfect).
- s07_1994 お前たちの働き: all pilots.
- s07_1c93 whole talk: soft voice, not the commander's.
- s07_1eef 背負い込むなよ: "Don't carry it all by yourself."
- s07_2053 ああなっちゃう: "end up like that".
- s07_236e お姫様: joke, = Shoko.
- s07_4660 総士…そんな…ウソだ: "No... it can't be!", not "lie".
- s07_4710 機体を…蝕み続けるぞ: "they'll keep eating away at your machine". Subject Grendels; the pause is Soshi feeling the pain through the link.
- s07_4849 まずは１体: "That's one."
- s07_57e4 Sakura uses 私としたことが: "How could I, of all people..."
- s07_61bd 出てこないんだな？: "...then no more Grendels, right?"
- s07_623f 数を競えとは言っていない: "I didn't tell you to compete."

### Stage 8
- s08_1435 父さんの敵: here 敵 = かたき, "avenge my father", as s05_3e50 仇.
- s08_1405 ビビってんじゃないよ！: at Kazuki.
- s08_14df 一難去ってまた一難: "Out of the frying pan..."
- s08_1707 どうにか勝てた…というところか: grudging: "We scraped a win, I suppose."
- s08_1979 別に…: "No reason."
- s08_1acb こいつ: her Fafner, said with affection.
- s08_1be9 自分の機体を整備しな: "now go see to your own".
- s08_1cdc いつまでも: Kenji's sentence is finished only in s08_1d33.
- s08_2001 はじめての出撃: Mamoru's first sortie (stage 5).
- s08_2045 狩谷先生に取り上げられちゃった: she confiscated it.
- s08_22e2 おしまいだ: "we're finished".
- s08_44e4 当てれば: "if you hit it"; Kazuki's own shots as well.
- s08_4996 結局…ってことだろ？: "So we have to take them out anyway, right?"
- s08_4935 上空を抑えられてる: they control the airspace.
- s08_4b40 悪いが残って: Kazuki stays behind alone.
- s08_4e10 俺…何をしてるんだ？: losing himself; calm, not angry.
- s08_5897 悪いけど: "Sorry, but I'm bailing out!"
- s08_60fd 一騎の手を借りなくてもいける: Koyo proud, unlike his usual self.
- s08_639a 相手は人間だからな…: ironic comfort: humans take hostages, Festum don't. Same line under Mamoru (s08_6523).
- s08_64fb 同士達: hero diction, "comrades" (typo-ish for 同志).
- s08_667c / 663e 囮: "decoy": Kenji's そんなぁ… answers that.
- s08_6777 今更だけど: "it's late to be asking, but..."; どうしてこんなことできるんだろう = how am I ABLE to do this (pilot this well); Soshi answers with her aptitude level.
