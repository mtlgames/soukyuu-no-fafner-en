# Part 3: stages 09, 10, 11

Read in full: `work/dump/stage09.txt`, `stage10.txt`, `stage11.txt`. Cross-checked against parts of 08, 12 and 13.
Ids are `sNN_xxxx`, as in `script/`. Line breaks are dropped from quotes.
"(inferred)" = deduced from the scenes or from gaps in the event code, not proven from branch opcodes.

## 0. Read first

**Route map (inferred; the later stages agree)**
- Stage 09 is common to both routes. Only its INTERVAL scenes split.
- Route A (Mark Sein): 09 -> 10 -> 11 -> 12. Route B (Mark Elf): 09 -> 13 -> 14. Stage 13 reuses the stage 11 prologue.
- `s09 INTERVAL` is **not one linear scene**:
  - Common: s09_1a6c to s09_1f1d (Festum in the base, Yoji frees Fumihiko and Shoko).
  - A only: s09_1f32 to s09_26c4 (transport sighted, hangar, Salvator Model, Yoji's farewell). Leads into the stage 10 prologue.
  - B only: s09_26ec to s09_3170 (the Festum has left, Yoji hands over to Michio and Canon, emergency call, departure).
  - Proof of the split: Yoji says goodbye twice (s09_263e and s09_2883), and only B says the Festum are gone (s09_26ec).
- `s09 INTERVAL_SOSHI` also holds two scenes: s09_31a4 to s09_3348 (A, still searching the base) and s09_3375 to s09_35d6 (B, flying home).
- Stage 09 friend talks: SAKURA, KENJI, KOYO happen during the search (A). MAYA, CANON, MICHIO, MAMORU happen on the flight home (B).

**Repeated text: translate once, reuse everywhere**
- FRI_* (orders to friends) and CHANGE_* (weapon help) are word-for-word identical in every stage here where the event exists. So are HOLDING and NORN_BARRIER.
- `INTERVAL_MAYA` is identical in 09 and 10.
- 11 and 13 share PROLOGUE, INTERVAL_TSUBAKI, INTERVAL_SHOKO, INTERVAL_SAKURA, INTERVAL_CANON, STAGE_CLEAR, WAIT_TEN_SECONDS, NEAR_CWEAPON_A and _B.
- The Yoko emergency call is the same text in s09_2f76 and s10_1d93.

**Event label key**
- HIT_X_FROM_MYFAF = Kazuki hits friend X. HIT_MYFAF_FROM_X = friend X hits Kazuki.
- DOWN_X = X knocked over. HP_X_50 / _30 = damage warnings; _30 triggers altered consciousness. GETOUT_X = X ejects.
- ACHT Kenji, FUNF Mamoru, DREI Sakura, SIEVEN Maya, SECHS Shoko, VIER Koyo, MTHERION Michio, BABALON Canon.
- FRI_* events hold two alternative exchanges of three lines each (Kazuki asks, Soshi orders, friend answers). One plays per order.
- COMMENT_FRIENDS_n events hold one exchange per friend. Only friends in the sortie speak. Never read them as a conversation between friends.
- Stage 09 has no Shoko battle lines, because she is a prisoner. She fights from stage 10 on.
- No line in these three stages says a friend is dead. Friends who fall always eject.

---

## 1. Synopsis

### Stage 09: assault on the New UN base

**Prologue** (aboard the transport: Soshi, Kazuki, Koyo, Kenji, Sakura, Maya, Mamoru)
1. Soshi tells everyone the transport lost its fuel over the ruins (stage 08). They cannot go back to Tatsumiyajima or refuel.
2. Koyo realises it was the earlier Festum attack. Kenji panics.
3. Plan: land on the flat ground directly above the New UN base, with just enough fuel left. The Fafners drop first and silence the ground defences.
4. Watches are set: it is 2130, the drop is at 0500, at dawn. The pilots are told to rest.
5. Cut to the drop under fire. Maya screams, Soshi calms her. Mamoru is terrified of jumping into flak.
6. Soshi to Mamoru: the enemy means to kill you either way, so beat them to survive. He then calls Kazuki to stand by.

**Briefing** (Soshi to Kazuki): disarm the whole base before the transport's forced landing, which happens on schedule whatever the result.

**Battle**
7. Soshi stresses the deadline (BATTLESTART). Kazuki tries to spare the enemy pilots of the Gnosis units (VAN_GNO_*), missing cockpits on purpose.
8. An escort ship leaves the dock (APPEAR_SHIP). Then the two units from the desert fight arrive (APPEAR_BAB_MTH): Canon and Michio, still **enemies** here.
9. Beaten, Canon reports and ejects (s09_707e). Michio leaves with a breezy apology (s09_70c7).
10. BASE_BREAKDOWN: defences are down, finish the Human Army units. STAGE_CLEAR: the New UN asks for a ceasefire.
11. TIMEUP (failure): the transport lands anyway and is hit. Soshi's last line breaks off at 「僕は…」 (s09_727d).

**Result talk** (Soshi, Kazuki): GOOD, NORMAL and BAD are exclusive. GOOD praises; NORMAL complains of losses; BAD is cold. GOOD and BAD both point to finding the two prisoners.

**Interval, common part** (inside the base)
12. A Festum speaks through a human shape: it has finished understanding this place. Soldiers flee.
13. Fumihiko, in a cell, shouts for news. Yoji Hino, an old friend, appears. Kazuki's team is outside, the commander has surrendered, then the Festum came.
14. Yoji frees Fumihiko, who asks him to free the girl next door (Shoko) too.

**Interval, route A**: they see the Alvis transport, but Yoji leads them to a hangar. He shows the unfinished Salvator Model. It needs a core with high power gain, which is Mark Elf's. He admits there is a collaborator inside Alvis; Fumihiko says "a spy". Yoji leaves the choice to Fumihiko and goes.

**Interval, route B**: the Festum have moved on. Yoji stays behind for his research and entrusts Michio and Canon to Fumihiko. Michio greets Shoko and jokes about unemployment. They reach the transport; Soshi is introduced. Yumiko is shocked to see Michio, then connects Yoko's call: a Festum swarm is attacking Tatsumiyajima. Fumihiko orders departure.

**Interval talks**
- SOSHI A: Soshi will tidy the combat data while Kazuki searches. SOSHI B: Kazuki doubts they can win; Soshi says they must; they swear to protect the island.
- SAKURA: she slaps Kazuki on the back, says his father is safe, and lets slip her own loss. KENJI: he tells Kazuki to go, he will guard the transport. KOYO: frantic about Shoko.
- MAYA: counting medicine, she breaks down; Kazuki holds her. CANON: she studies his Fafner and wonders why such a boy can pilot it. MICHIO: he asks about Yumiko.
- MAMORU: a rare serious moment that ends in Gouvain.

**Alternatives inside battle events**: APPEAR_BAB_MTH after s09_6e26 has one comment per friend (split inferred): MYA (6e4d to 6e8f), KOU (6ebe, no Soshi line), SAK (6eed, 6f1b), KEN (6f31), MAM (6f62, 6f87). COMMENT_FRIENDS_1: MYA, KOU, SAK, KEN, MAM.

**Jokes and gags**
- s09_28de 「さて、真壁のおっさん…じゃなくて真壁司令。」 Michio slips from "old man Makabe" to "Commander Makabe".
- s09_2ab7 「でも司令官が降伏したおかげで失業です。」 His whole army surrendered, and he calls it losing his job.
- s09_2e8b 「よぅ弓子。島から俺を迎えに来てくれたのか？感激だなァ！」 Teasing in the middle of a crisis. She snaps back in s09_2ed0.
- s09_3097 「こいつは…とんだ里帰りになりそうですね。」 Dry understatement: "some homecoming".
- s09_37d9 「ごほっ！」 The joke is physical: Sakura has just thumped his back.
- s09_3ab9 「ば、バカっ！早く行けってば！」 Kenji is embarrassed at being thanked.
- s09_4932 「…やっぱりそれか。」 Mamoru's moving speech turns out to be about Gouvain after all. Running gag.
- s09_7bd1 「…またか？」 Kazuki's weary reaction to Mamoru turning into his hero. Same line in s10_64b4.

### Stage 10: defending the base, Mark Sein's debut (route A)

**Prologue** (outside, then the hangar)
1. Kazuki and Koyo search and shout. Shoko runs up calling only Kazuki's name.
2. She says she knew he would come. Kazuki is lost for words. Koyo, hiding his hurt, steers him to his father.
3. Fumihiko thanks his son. Soshi reports Festum closing on the transport.
4. Fumihiko orders Kazuki to bring Mark Elf to the other hangar, and to bring Kodate (Mamoru's father, the mechanic).
5. Kodate sees the Salvator Model. No core, so it will not move. Fumihiko wants Mark Elf's core moved into it, in minutes.
6. They haggle from 30 to 25 to 15 minutes. Kazuki delivers Mark Elf and is sent to help launch the others.

**Briefing** (Soshi to Kazuki): the others hold the line while Kazuki waits in the cockpit. Soshi asks for the ID code; Kazuki names it Mark Sein.

**Battle**
7. BATTLESTART: Kazuki hates being stuck watching.
8. Launch is triggered by one of several exclusive events: NOFRIEND_READY_GO (no friends fielded), or HP_x_90 (friend x takes damage). All end in the same three lines, 「おい！まだ出られないのか！」 to 「よし！行くぞ！」.
9. MYFAFNIR_APPEARED: Kazuki is stunned by the power, and Soshi feels it too through Crossing.
10. Sphinx Types D and B and the Arrhenothelys type attack; new groups come from the east (APPEAR_E), then the west (APPEAR_W).
11. APPEAR_IDUN: a new Sphinx type appears directly over the base. Soshi suspects it was **inside** it. This is the Festum from the stage 09 interval. HP_SPI_* are its damage steps.
12. ASSIMIL_MYFAF_60 / _100: warning, then game over by assimilation. HP_MYFAF_00: destroyed.

**Result talk**: GOOD, NORMAL, BAD are exclusive. All three mention the new unit. BAD is harsh about the "senior pilot".

**Interval** (Fumihiko, Michio, Canon, then Soshi, Yoko by radio, Kazuki)
13. A peace treaty with the New UN will be signed today. Fumihiko asks Michio and Canon to join. Michio accepts lightly; Canon obeys orders.
14. Soshi brings the emergency call from Yoko: a swarm is attacking the island. All leave for Tatsumiyajima.

**Interval talks** (all in flight): SOSHI (roles reversed: Kazuki calms him), MAYA (same as 09), CANON (she is here because Michio is), MICHIO (how much Kazuki has grown), MAMORU (sick from too many simulations).

**Alternatives**: COMMENT_FRIENDS_1 (who is in that machine?), _2 (are the prisoners safe?) and _3 (the big Festum) have one exchange each for MYA, SYO, KOU, SAK, KEN, MAM.

**Jokes and gags**
- s10_1344 「女の子には優しくしてあげるもんだ。そうだろ？一騎。」 The gruff father, teasing, in front of Shoko.
- s10_1680 「おい…そりゃ「何分」とかいう単位で計るような作業じゃねえだろ…？」 The scale joke: this is not a job you measure in minutes. Fumihiko just repeats 「何分だ？」 (s10_16cf).
- s10_1758 「１５分で頼む。」 He beats 25 down to 15 without a blink.
- s10_20cc 「いや、いつもと立場が逆だな…と思って。」 Soshi laughs at himself, which is rare.
- s10_26f9 「それだけだ。お前も質問はそれだけか？」 Canon turns Kazuki's 「それだけの理由か？」 on him. Keep the repeated "that's all".
- s10_6393 「とうッ！脱出！」 Mamoru ejects with a superhero jump cry. s10_6478 「レッツ！ゴウバイン！！」 is his catchphrase.
- s10_7b71 「…ヒーローの座は譲れないッ！！」 Mamoru is jealous of Mark Sein.
- s10_7baf 「翔子とおじ…司令は無事に保護したの？」 Maya starts to say "Uncle", then corrects to "the Commander".
- s10_7f17 「…助けるって素直に言えないの？」 Maya sees through Soshi's cold "they will owe us" reasoning.

### Stage 11: retaking Tatsumiyajima (route A)

**Prologue** (transport cockpit: Michio, Kazuki, Fumihiko, Canon, Yumiko, Soshi)
1. The island is badly hit. They cannot land on it, so Fumihiko orders a water landing, and all pilots to the Burg.
2. Yumiko counts down, they hit the sea and run aground in the shallows. Hangar hatch opens.

**Briefing** (Soshi to Kazuki): the town is occupied and the surface is wrecked. The CDC and underground are still mostly intact. Destroy every Festum before they break in.

**Battle**
3. Kazuki gets there first in the fast Mark Sein; friends join one by one (ARRIVE_FRIEND, one line per friend).
4. The Pleiades type vanishes from sight and sensors (DISAPPEAR_PLE). Small Festum make suicide attacks (CRASH_ALCYONE).
5. It breeds more of them, but not while hidden (VAN_ALC_3). They wait for it to show itself. HP_PLE_* are its damage steps.
6. STAGE_CLEAR: two spent lines.
7. ASSIMIL_MYFAF_100: Kazuki is assimilated and speaks the Festum question (s11_6ef1). Game over.

**Result talk**: GOOD, NORMAL, BAD are exclusive. All credit him with saving the islanders, who hid underground. BAD lets him off this once.

**Interval talks** (on the island; there is no plain INTERVAL event)
- SOSHI: at the transport he thanks Kazuki, warmly and repeatedly. Kazuki is flustered.
- TSUBAKI: the girl from the capsule introduces herself as Soshi's sister, thanks him, warns that something will come again, and vanishes.
- MAYA: her family is safe; she runs off to help the wounded.
- KENJI: he begs to borrow Mark Sein to impress girls. MAMORU: the next Gouvain issue, and his father's secret.
- SHOKO: she collapses; later, in bed, she almost confesses. Fumihiko walks in.
- KOYO: his dog Chocolat is found at Shoko's house. SAKURA: she wishes her father had seen her fight and asks to be alone.
- MICHIO: he came back to see someone, and will not say who. CANON: why do you fight? Friend and soldier logic do not meet.

**Alternatives**: COMMENT_FRIENDS_1 (the wrecked island), _2 (it keeps breeding), _3 (the main body) have one exchange each for MYA, SYO, KOU, SAK, KEN, MAM, MIT, CAN.
- In _2, Michio's exchange **starts** with Soshi: s11_959a, then MIT s11_95c6, then SOU s11_95ff.
- In _3, Canon's exchange is Soshi's order s11_9912, or a shared one, then CAN s11_9940. Michio's s11_98db may take s11_9912 too (inferred).

**Jokes and gags**
- s11_1f26 「一騎、お前を俺のライバルと見込んで頼みがある。」 Solemn man-to-man build-up to a silly request.
- s11_20fd 「……ナンパの為なら断じてダメだ。」 Kazuki sees it coming. Kenji's girl-chasing gag continues from stage 08.
- s11_2255 「ちっくしょーッ！一騎のケチーッッ！！！」 A childish parting shot: stingy.
- s11_236b 「「次号のゴウバインは読めない」…と言いたいのか？」 The ruined island, and Mamoru mourns his manga. Kazuki finishes the sentence for him.
- s11_24b2 「次号は作者都合によりダメかも知れないが続きは必ず読める。」 A stock magazine notice ("no chapter this issue, for the author's reasons"), said by the author himself.
- s11_253a 「そりゃお前、ゴウバインは俺が描いて…」 Kodate nearly reveals he draws Gouvain, then coughs it away (s11_256c). Mamoru must stay clueless.
- s11_2abc to s11_2b31: Fumihiko walks in on a confession. All three go silent, Shoko giggles, Kazuki blames his odd father.
- s11_2d52 「…いいなぁそれ。俺も羽佐間と仲良くしたい…」 Koyo envies a dog and a cat, aloud. Kazuki does not notice.

---

## 2. Speakers

Blank speaker, dialogue boxes (silence only; keep the dots, the speaker matters only for the reading):

| id | Text | Real speaker | Why |
|---|---|---|---|
| s09_4000 | …… | CAN | She is staring at the Fafner; Kazuki then asks what is wrong |
| s10_1b3a | …… | KAZ | Silent under Soshi's reproach |
| s10_26af | …… | KAZ | Canon answers his stare with 「……何だ？」 (s10_26c1) |
| s10_5c27 | …… | KAZ | Assimilated, does not answer |
| s10_5c54 | …… | KAZ | Same |
| s11_1711 | …… | SOU | Alone at his work as Kazuki comes in |
| s11_1878 | ……… | SOU | Kazuki: 「急に俺をじっと見て…」 (s11_188c) |
| s11_1b58 | …… | TBA (probable) | She stands there silently; could also be Kazuki |

Blank speaker, on-screen button help (nobody speaks; use instruction style): s09_4bed, s09_4d20, s09_522b, s09_5388;
s10_2f40, s10_3073, s10_357e, s10_36db; s11_3af9, s11_3c2c, s11_4137, s11_4294.

Codes not in the brief:
- **BAK** (s09_1a6c, s09_1aa4): a Festum speaking through a human shape. Identity not stated. Do not name it.
- **SLA** (s09_1ad7, s09_1b24, s09_1bcf) and **NSB** (s09_1b4b): panicking New UN soldiers, A and B.

No speaker code looks wrong. Lines that look wrong but are right:
- s11_6ef1 is KAZ saying the Festum question: he has been assimilated.
- s09_26ec, s09_2739: YOJ after his farewell. This is the other branch, not an error.
- s10_2ca1, s11_302c, s11_3060: KAZ talking to himself after the friend has left.

---

## 3. Terms

Proposals only; `glossary.md` is still empty. "?" = check against an official English source before it is fixed.

### People
| JP | English | First id | Note |
|---|---|---|---|
| 一騎 / 真壁一騎 | Kazuki Makabe | s09_17a1 / s10_2813 | |
| 総士 | Soshi (Minashiro) | s09_33a5 | |
| 皆城乙姫 | Tsubaki Minashiro | s11_1bdd | 乙姫 is read Tsubaki here, not Otohime |
| 遠見 | (Maya) Tomi | s09_1580 | |
| 遠見弓子 / 弓子先生 | Yumiko Tomi / Yumiko-sensei | s09_4481 / s09_3ea9 | School nurse |
| 遠見先生 | Tomi-sensei | s11_2778 | The doctor, the Tomi sisters' mother. **Not** Yumiko |
| 翔子 / 羽佐間 | Shoko / Hazama | s09_29c3 (spoken s09_297a) / s09_2c6f | |
| 甲洋 | Koyo | s09_58ea | |
| 咲良 / 要 | Sakura / Kaname | s09_3862 / s09_5f54 | 要 is her surname, not "key" |
| 剣司 | Kenji | s09_39f0 | |
| 衛 | Mamoru | s09_16ee | |
| 小楯 | Kodate | s10_14d7 | Mamoru's father |
| 真壁司令 | Commander Makabe | s09_28de | |
| 日野洋治 / 洋治 | Yoji Hino | s09_1c5e | |
| 日野道生 / 道生 | Michio Hino | s09_2d15 / s09_297a | |
| カノン・メンフィス | Canon Memphis | s09_2da4 | |
| トリプルシックス | Triple Six | s09_2bd1 | Canon's name for Michio (his 666 callsign) |
| ショコラ | Chocolat ? | s11_2c16 | Koyo's dog; code CHO in stage 02 |
| クー | Coo ? | s11_2cf2 | Shoko's cat |
| ゴウバイン | Gouvain ? | s09_46ef | Manga hero, and the manga's title |

### Places and organisations
| JP | English | First id | Note |
|---|---|---|---|
| 竜宮島 | Tatsumiyajima | s09_1194 | Never "Ryugu" |
| アルヴィス | Alvis | s09_1f32 | The base and the organisation |
| 新国連 | New United Nations | s09_11fd | Same wording for 新国連軍 = New UN forces; ask about the short form |
| 新国連軍基地 | New United Nations base | s09_11fd | |
| 人類軍 | Human Army ? | s09_2a4c | The military arm |
| ＣＤＣ | CDC | s11_38c4 | |
| ブルク | Burg ? | s11_119b | Fafner launch bay. First used s02_17be; follow stage 02 |
| 格納庫 | hangar | s09_1fe3 | |
| 輸送機 | transport | s09_111b | An aircraft: never "ship" |
| 護衛艦 | escort ship | s09_6ce9 | |

### Fafners and systems
| JP | English | First id | Note |
|---|---|---|---|
| ファフナー | Fafner | s09_1346 | |
| ノートゥングモデル | Nothung Model | s09_2169 | Alvis's Fafners |
| ザルヴァートルモデル | Salvator Model | s09_2050 | |
| マークエルフ | Mark Elf | s09_22f1 | Kazuki. German numerals; not an "elf" |
| マークザイン / ザイン | Mark Sein / Sein | s10_1904 (named s10_2de2) / s10_5b27 | |
| マークドライ | Mark Drei | s09_5d9b | Sakura |
| マークフィアー | Mark Vier | s09_5912 | Koyo. Not "Fear" |
| マークフュンフ | Mark Fünf | s09_621e | Mamoru. "Funf" if the font has no ü |
| マークゼクス | Mark Sechs | s10_40ed | Shoko |
| マークジーベン | Mark Sieben | s09_5499 | Maya |
| マークアハト | Mark Acht | s09_66fc | Kenji |
| メガセリオン | Mega Therion | s11_89c5 | Michio; label MTHERION |
| ベイバロン | Babalon ? | s11_6465 | Canon; label BABALON. Not "Babylon" |
| コア | core | s09_2117 | Also the island's core, s11_8f73 |
| パワーゲイン | power gain | s09_232b | |
| クロッシング | Crossing | s10_2d95 | Soshi's mental link to the pilots |
| シナジェティック・コード | Synergetic Code | s09_4245 | |
| ブリュンヒルデ・システム | Brynhildr System | s11_1c23 | |
| 変成意識 | altered consciousness ? | s09_7864 | Personality change while piloting |
| 識別コード | identification code | s10_2d95 | |
| 換装地点 | weapon change point | s10_5d99 | |
| 決戦兵器 | decisive weapon | s09_25a0 | |

### Weapons
| JP | English | First id |
|---|---|---|
| マインブレード | Mine Blade | s09_4cb0 |
| レールガン | Railgun | s09_4d7d |
| ドラゴントゥース | Dragon Tooth | s09_4e12 |
| ロングソード | Long Sword | s09_4ed1 |
| ピラム | Pilum | s09_4f56 |
| ルガーランス | Luger Lance | s09_4fdc |
| デュランダル | Durandal | s09_5062 |
| ゲーグナー | Gegner | s09_50ea |
| ガルム-44 | Garm-44 | s09_51b6 |
| スコーピオン | Scorpion | s09_5280 |
| プラズマライフル | Plasma Rifle | s09_5309 |
| 次元砲 | Dimension Cannon | s09_53ea |
| ノルン | Norn | s09_4c4a |
| 誘導ミサイル | guided missile | s09_51b6 |
| ロックオン / ホールド | lock-on / hold | s09_4d20 |

### Festum
| JP | English | First id | Note |
|---|---|---|---|
| フェストゥム | Festum | s09_1167 | Same in the plural |
| 同化 | assimilation | s09_4b16 | |
| 理解 | understanding | s09_1a6c | Festum idiom, see section 5 |
| Ｄ型種 / Ｂ型種 | Type D / Type B | s10_5625 / s10_5678 | Sphinx sub-types (stages 03 and 04) |
| スフィンクス型 | Sphinx type | s10_80b8 | The boss; label IDUN. The text never says Idun |
| アルヘノテルス型 | Arrhenothelys type ? | s10_57ad | From Greek for "male-female"; label ALH. First seen in stage 07 |
| プレアデス型 | Pleiades type | s11_6963 | |
| (label only) ALCYONE | - | s11_6a21 | The text says 小型のフェストゥム, "small Festum" |
| 増殖 | multiply | s11_6b16 | |
| あなたはそこにいますか | Are you there? | s11_6ef1 | The Festum question. **Only** use in these stages. Must match the series wording everywhere |

### Politics and command
| JP | English | First id |
|---|---|---|
| 司令 | Commander | s09_28de |
| 停戦 | ceasefire | s09_7324 |
| 和平条約 | peace treaty | s10_1b75 |
| 降伏 | surrender | s09_1d69 |
| 宣戦布告 | declaration of war | s09_88d5 |
| 戦線離脱 | withdraw from the front | s09_76dd |
| 最先任パイロット | senior pilot | s10_1b00 |
| 強行着陸 | forced landing (planned) | s09_49af |

### Battle and technical words
| JP | English | First id |
|---|---|---|
| ファフナー隊 | Fafner team | s09_1346 |
| 防衛兵器 | defence weapons | s09_12db |
| 新型機 | new unit | s10_19e9 |
| 移植 | transplant (of the core) | s09_2510 |
| 外装 | outer armour | s10_16e5 |
| 耐久力 | durability | s09_776d |
| 脱出 | eject | s09_707e |
| 生命反応 | vital signs | s10_5f48 |
| 戦闘区域 | combat zone | s09_7494 |
| 殲滅 / 消滅 | wipe out / destroyed | s10_5928 / s10_5625 |
| 自爆攻撃 | suicide attack | s11_6a55 |
| 本体 | main body | s11_92af |
| ザコ | small fry | s11_95c6 |
| 地下施設 | underground facilities | s11_38c4 |
| カプセル | capsule (Tsubaki's) | s11_1b6a |
| シミュレーション | simulation | s10_2ada |

---

## 4. Voices

**Soshi (SOU)**: 僕. Plain and commanding with pilots; です/ます to Fumihiko and Michio. Boys and Canon by first name (一騎, 甲洋, 剣司, 衛, カノン); girls by surname (遠見, 要, 羽佐間). 日野さん, 弓子先生, 司令. Uses "Mark X" for tactical orders and names for HELP orders and worry. Signs off with 「以上だ。」. Warmer after stage 10.
- s09_1971 「以上だ。」
- s09_324b 「その間に僕はこの基地で得た戦闘データを整理しておく。」
- s10_1417 「司令！急いでください！」
- s11_5f6b 「日野さん、敵の攻撃に移って下さい。」
- s11_190a 「ありがとう。本当に感謝してるよ。」

**Kazuki (KAZ)**: 俺. Plain, few words, trails off, 「ああ。」 for yes. Polite to Michio (道生さん, です). 父さん, 遠見, 咲良, 甲洋, 剣司, 衛, 総士, カノン, おばさん, 弓子先生.
Shoko is 羽佐間 to her face, but 翔子 in battle and when frightened: s11_273c 「翔子！おいッ！」, then back to s11_2758 「羽佐間…大丈夫か？」. Keep that switch.
- s09_1819 「ああ。ありがとう。」
- s09_4340 「俺は乗らずに済めば…その方がいいんだけどな…」
- s10_1268 「え…その…」
- s11_344e 「この島を守りたいから…かな。」

**Maya (MYA)**: 私. Soft, girlish, friendly to all. 一騎くん, 皆城くん, 翔子, おじさん (Fumihiko), お姉ちゃん, お母さん. Fierce when altered.
- s09_3c70 「あ、一騎くん。あのね。島に帰ったら…」
- s09_5674 「一騎くん、今行くよ！」
- s10_78c3 「皆城くん。一騎くんが乗ってる機体って…」
- s10_6d62 「このォーッ！！やっつけてやるッ！」

**Shoko (SYO)**: 私. Gentle, hesitant, all about 一騎くん; repeats his name. 皆城くん, おじさん, 遠見先生. Polite to Michio. Savage when altered (おまえ).
- s10_1221 「私…私…信じてたよ！一騎くんが必ず助けに来てくれるって！」
- s10_7345 「私…頑張るッ！一騎くんが来るまで！！」
- s11_2978 「いつも来てくれたよね。一騎くん。」
- s11_819f 「おまえなんか！おまえなんかどっかへ行けぇッ！」

**Koyo (KOU)**: 俺. Kind, boyish, whiny when worried about Shoko, whom he calls 羽佐間. 一騎, 総士, おじさん. Freezes in confusion when altered.
- s09_3b4f 「羽佐間ぁ…どこにいるんだよぉ。」
- s10_1280 「一騎…あっちにおじさんもいるぜ。行ってあげなよ。」
- s10_7672 「ど…どうしよう？何がなんだか…」
- s11_2d9d 「え？え？え？なんでもないよ！！」

**Sakura (SAK)**: 私, あんた. Tough big-sister talk (〜な, 〜よ) mixed with feminine わ/わね. 一騎, 総士, 翔子, 父さん, フェストゥムども. Charges when altered.
- s09_146f 「まかせときな。こうなったら、思いっきり暴れてやるよ！」
- s09_37a1 「２人は無事だって！ほら一騎！しっかりしな！」
- s09_5fe6 「情けないわね、一騎！」
- s10_68fb 「みんなまとめて相手してやるよ！」
- s11_2fbb 「……ちょっとね。ひとりにしてくれない？頼むから…」

**Kenji (KEN)**: 俺, お前. Loud, cheeky, vain out of battle; stammering coward in it. Rough ねェ forms. おじさん, 羽佐間.
- s09_3a41 「いつまでもお前だけにいいカッコはさせられねェからな！」
- s09_6726 「わ、わかったよ…」
- s09_77a5 「だ、誰かぁっ！助けてくれよぉ！」
- s11_219e 「黙ってりゃわからねェって！な！頼むよ一騎！」

**Mamoru (MAM)**: two voices. Off duty: 僕, soft and timid, 父ちゃん. In the Fafner: 俺, a TV hero (ぜ, 〜するがいい, 貴様ら, 同胞). All his FRI_* lines are the hero voice.
- s09_46ac 「すごく大事なことをしてたんだよね？」
- s09_6483 「わかった！一騎、助太刀するぜ！」
- s09_7b6d 「フッ…来るがいい人類軍…」
- s10_6368 「ふふふふ…ゴウバインは不滅だ！」
- s11_25d7 「何だかわかんないけど…僕は父ちゃんを信じてるよ。」

**Canon (CAN)**: 私, お前. Clipped, military, no contractions, no softeners, not hostile. 了解した, 以上だ. Calls Michio トリプルシックス; 総士, 一騎.
- s09_4115 「私にはなぜお前のようなヤツがパイロットなのか…」
- s10_1c78 「命令ならば従うまでだ。」
- s11_35ea 「戦えと命令されたから戦った。」
- s11_895f 「すまない…私のミスだ。」

**Michio (MIT)**: 俺. Laid-back older brother, drawled ァ, jokes. Loose です to Fumihiko (真壁司令); 親父, 弓子, 一騎, 総士, 翔子. Hides feelings behind jokes.
- s09_2a8b 「まあ…いろいろとありましてね。」
- s09_70c7 「わりィな！やられた！あと頼むぜ！」
- s10_2863 「大きくなったなァ…！」
- s11_3222 「フフン…それは秘密だ。」

**Fumihiko (FMI)**: 私 to Yoji. Terse commander; short orders. お前 to Kazuki and Yoji, 君 to Michio, 道生くん, カノンくん, 小楯, 洋治. Dry warmth to his son. Says すまん easily.
- s09_1e95 「私と一緒に捕まった女の子がいる。」
- s09_3058 「すぐに島に戻る！それまで何とか持ちこたえてくれ！」
- s10_139b 「一騎。よく来てくれたな。ありがとう。」
- s11_2ad0 「い…いや。何でもない。」

**Yoji (YOJ)**: 私, once 俺 (s09_1dfd 「俺についてきてくれ。」, old-friend mode). Calm, wry scientist. 君たち for Alvis, お前たち and 真壁 for his friend, 一騎くん.
- s09_1c92 「あまり尋ねるな。私にもいろいろ事情がある。」
- s09_1e64 「ああ。昔のよしみってやつだ。行こう。」
- s09_2883 「それではここで別れよう。死ぬなよ、真壁。」

**Yumiko (YMI)**: crisp operator; polite to 司令, loses composure with 道生 (あなた). s09_2e46 「み…道生！？なんであなたがいるのよ！」, s09_2ed0 「…あなたの冗談に付き合うヒマはありません！緊急事態なの！」, s11_1252 「かっ…海面に着水！！」

**Yoko (YOK)**: formal ます reports, holding back fear. s09_2fba 「この数ではとても防ぎきれません！」, s09_3024 「地下が破壊されるのも…時間の問題です。」

**Tamotsu Kodate (TMT)**: 俺. Blunt craftsman, しやがる/ねえ. s10_15b0 「ヤツら…こんなものを作ってやがったのか…」, s10_1774 「ムチャ言いやがる…まあいい。やってみよう。」, s11_25ab 「と…とにかくだ！俺を信じろ！！」

**Tsubaki (TBA)**: 私. Short, calm, childlike and unearthly; 一騎 and 総士 without honorific. s11_1ae9 「まだだよ…」, s11_1cc7 「でもね。もう一度くるよ。」, s11_1d28 「すぐにわかるよ…」

---

## 5. Sense traps

### Stage 09
- s09_164f 「ひ、人事だと思って～！」 人事 is hitogoto: "easy for you to say!" Nothing to do with personnel.
- s09_12db (ends in なんだが…) The problem is the armed defences, trailing off. Sakura completes it.
- s09_1a6c 「我々は私によってこの場所を理解し終わった。」 Odd on purpose: "We have finished understanding this place, through me." Keep the we/I clash.
- s09_1c1e: Yoji means nobody will answer your shouting. Not "you are talking nonsense".
- s09_1d19 「うちの防衛施設を蹴散らしてくれたよ。」 Wry, not grateful: they flattened **our** defences.
- s09_20ac: "What do you expect **us** to do by showing us this?"
- s09_21e1: subject is the New UN: "you could not possibly have got core data".
- s09_244b 「強硬手段に出るべきではなかった。」 Regret: "we should not have used force".
- s09_255c: "Are you saying it is worth scrapping Mark Elf for?"
- s09_2818: the two guides are Michio and Canon. "In return, take them to Tatsumiyajima."
- s09_2c06 「迎えのところに」 "to our ride", the people who came for us.
- s09_33d1 onward (route B): "the enemy" is the swarm at the island, not the New UN.
- s09_37a1 「２人は無事だって！」 Emphatic "I'm telling you, they're fine!" Not hearsay.
- s09_3826 「父さんを死なせたりするのは…私だけで十分だよ…」 "Losing a father... it is enough that it happened to me." She did not kill him.
- s09_3a41: "I can't let you hog all the glory for ever."
- s09_3f95 「もうちょっと…このままで…いいよね？」 He pulled her into an embrace at s09_3e7d. "Can we stay like this a little longer?" Stage 12 refers back to it.
- s09_4152: "**that** is what I don't understand", answering his 「俺にはよくわからない」.
- s09_42cd 「せいぜい大切にすることだ。」 せいぜい is cool, slightly scornful: "Do take good care of it."
- s09_44c9 「先生！？」 Michio takes it as teacher or doctor; she is the school nurse. The surprise needs a word that covers it ("Sensei!?").
- s09_47c9: "though it may be too late now": he means the island may already be gone. s09_47f1 answers that.
- s09_6c87 「コクピットは外したんだ！早く逃げろ！」 "I missed the cockpit on purpose! Run!" Not "removed the cockpit".
- s09_6ff3 「どこかへ行ってくれ！」, s09_7015 「お前らに用はない！」: he wants them gone so that he need not kill them. More anguish than contempt.
- s09_727d 「僕は…」 Cut off. Do not complete it.
- s09_7a06, s09_76a9 and the like: friends call to 総士 because he runs the link, not to Kazuki.
- s09_7ae5 and s11_8b53 「俺としたことが」 "How careless of me", "not like me at all".
- s09_88fd 「嫌なら二人を返せばいい。」 Subject is the New UN: "If **they** don't like it, they can give the two back."

### Stage 10
- s10_1344: general rule plus a hint: "You're supposed to be kind to girls. Right, Kazuki?"
- s10_16e5: "if I do it roughly, ready to throw away Mark Elf's armour".
- s10_1a6b: the unit is new, **but** his unification with it should have been complete. A reproach.
- s10_1b75 本日を持って: "as of today".
- s10_1c26 「里帰りってのも悪くないですね。」 This is Michio's yes.
- s10_1f93: KAZ speaks for everyone: "Roger!!"
- s10_1fb8: Soshi is speaking to the cockpit (polite), not to Kazuki.
- s10_2101 「ま、たまにはこういうこともあるさ。」 Light: "happens now and then".
- s10_25a6 「命が惜しければ」 Practical advice from Canon, not a threat.
- s10_2677: トリプルシックス is a person (Michio), her superior.
- s10_2aa3: 「なんでもないよ」 but he is ill. s10_2bfe onward is sympathetic, no joke here.
- s10_550b 「僕も感じる。」 Literal: Soshi feels it through Crossing.
- s10_58e1 「まさか…この基地の内部に…」 Unfinished: "it can't have been inside...". Link to s09_1a6c.
- s10_6b0c 「手が滑った。」 "My hand slipped."
- s10_78f7 「新型機の威力を見せてもらおう。」 "Let's see what it can do." Eager, not sceptical.
- s10_7ee2 「恩を売って損はない。」 "No harm in having them in our debt." Not selling anything.
- s10_7e01: "all that was left was to go home, and now this..."
- s10_7f43: Shoko thinks of the people living **around the base**, not the island.
- s10_7f98: "destroy them all before they assimilate the base and everyone in it".

### Stage 11
- s11_1601: litotes: "The new unit should be capable of better than this."
- s11_1640 「大目に見よう。」 "I'll let it go this time."
- s11_1777: 島のほう / 基地のほう: Soshi is still in the grounded transport. "The base" here is **Alvis**, not the New UN base.
- s11_18c7 今回の旅: the whole rescue journey, not a holiday.
- s11_19a9 「持ち上げすぎだ！」 "You're laying it on too thick!" Not lifting.
- s11_1ae9 「まだだよ…」 Answers his "it's finally over": "Not yet..."
- s11_1cc7: "It will come once more." She leaves out what. Kazuki asks in s11_1ced.
- s11_1fda 貸してくれ: to pilot it, to show off.
- s11_24b2: he is the author, so 作者都合 is about himself.
- s11_28e5 「いつかなぁって…」 "I kept wondering when..."
- s11_29dd, s11_2a37: confession cut off before "love". Keep both sentences open.
- s11_2a59 「仕事が…」 Fumihiko needs him for work; unfinished.
- s11_2f13: "I wish Dad could have seen me fight."
- s11_31b7: Michio means Yumiko, but keep it gender-neutral: "someone I wanted to see".
- s11_327a 「今はやめとくわ。」 わ is casual male speech here, not feminine.
- s11_3679 「わからないのは無理もないな。」 "No wonder **you** don't understand." Kazuki, not herself.
- s11_3785 to s11_37c2: 軍人 (member of a military) against 兵士 (one who fights). Two words needed: "military" and "soldier".
- s11_65c2 and others: 了解 / わかった are plain acknowledgements; vary by speaker, not by line.
- s11_6c90 「倒したも同然だ！」 "as good as beaten", not yet dead.
- s11_6f72: Soshi is angry here: "Are you running away from the fight!?"
- s11_8f73 「コアが無事なら再生できる」 The **island's** core. The island can be restored, not the Festum.
- s11_9210 「表に見えるものばかりが…すべてではないさ。」 Double sense: the island hides Alvis beneath; also said to Canon as a hint about people.
- s11_7e3b: Soshi is hurt, not giving an order.
- s11_9940: Canon's reply to the order before it; there is no question from her first.

### Contradictions in the original (translate as written; the controller decides)
- **Yumiko is on the transport** (s09_2e46, s11_120a), yet Maya fears for her sister on the island (s09_3dc3, s10_2344), Kazuki says 弓子先生 is safe there (s09_3ea9), and asks after her at home (s11_1da6).
- **Michio meets Yumiko** at s09_2e8b (route B), then asks how she has been and says they have not met since he left (s09_4481, s09_45ba). He still looks for her at s11_31b7.
- **The New UN's status** varies: asks for a ceasefire (s09_7324), has surrendered (s09_1d69), signs a peace treaty (s10_1b75). Three different words; keep them apart.
- **Yoko** Hazama is Shoko's mother in the anime, yet never asks about her in the call (s09_2f76, s10_1d93).
