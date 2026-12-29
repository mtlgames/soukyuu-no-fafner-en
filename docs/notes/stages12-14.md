# Part 4: stages 12, 13, 14

IDs restart per stage: `s12_1c4d` = stage12.txt, id 1c4d. Text read in full. Branch facts marked [code] come from a static read of the FES jump ops, not from play.

## 0. How the three stages fit together

| Stage | Title (eboot) | Route | Evidence |
|---|---|---|---|
| 12 | 終焉 (The End) | A, final. Kazuki in Mark Sein | s12_a35f, s12_b1b8 `マークザイン` |
| 13 | 故郷 (Homeland) | B, twin of stage 11 (帰還, route A) | s13_82de `マークエルフのミスか` |
| 14 | 飛翔 (Soaring) | B, final. Kazuki in Mark Elf | s14_5658 `マークエルフの反応が…消えた`, s14_741f |

- Stage 13 = stage 11 replayed in Mark Elf. IDENTICAL text to stage 11: PROLOGUE, INTERVAL_TSUBAKI, INTERVAL_SHOKO, INTERVAL_SAKURA, INTERVAL_CANON, HOLDING, NORN_BARRIER, STAGE_CLEAR. Reuse the English. The other events are reworded: do not copy.
- Stage 14 = stage 12 reworded in Mark Elf (same enemy, same opening, opposite outcome). Near-identical pairs should stay near-identical in English, with the differences kept.
- All `CHANGE_*` (weapon hints) and `FRI_*` (orders to partner) events are IDENTICAL in 12, 13 and 14. Translate once.
- **Outcome differs.** Stage 12: Kazuki carries the enemy out to sea and COMES BACK, then one of six endings. Stage 14: he does not come back; no ending text in the script, the stage ends on Maya's scream.
- **Partner variants [code].** One partner sorties with Kazuki. Variable 0x8006 picks the line: 1 Maya, 2 Shoko, 3 Koyo, 4 Sakura, 5 Kenji, 6 Mamoru, 7 Michio, 8 Canon. In FES_RESOLVE, HP_NIC_50 and COMMENT_FRIENDS_1/2/3 the player hears only ONE partner's block. Repeated Soshi lines there are parallel copies, not repetition in play: keep them identical.
- `HIT_*`, `GETOUT_*`, `HP_*_50/30`, `DOWN_*` for a given Mark also play only when that partner is fielded.

Label key: MYFAF = Kazuki's unit; SIEVEN Maya; SECHS Shoko; VIER Koyo; DREI Sakura; ACHT Kenji; FUNF Mamoru; MTHERION Michio; BABALON Canon; NIC = the boss (Mark Nicht, never named in dialogue); PLE = Pleiades type; ALC = Alcyone type.

---

## STAGE 12 (route A finale)

### 12.1 Synopsis
**PROLOGUE** (Alvis CDC: Fumihiko, Soshi, Yumiko, Tsubaki; Kazuki at the end)
1. Fumihiko stands crews down for shifts of rest after the stage 11 battle; Soshi (polite, to him) calls it a narrow win (s12_11a6).
2. Tsubaki appears unannounced: "It isn't over yet" (s12_11eb). Fumihiko: `君は！？`. Soshi: `乙姫…岩戸から出てきたのか！？` She came to warn him: something strong is coming, a Festum.
3. Yumiko: gravity tremor, Festum, fast over the sea, straight for Tatsumiyajima; type matches no data. Fumihiko halts all work, battle stations.
4. Soshi asks if Kazuki is there; `ここにいる。敵か！？` Sortie again.

**BRIEFING** (Soshi to Kazuki): unknown type, at the island soon, no known tactic, analyse it in combat.

**BATTLE**
1. BATTLESTART: Kazuki: is that the enemy? Soshi: probably a Salvator Model assimilated by a Festum: same performance as ours plus Festum power. Kazuki: whatever it is, we fight.
2. FES_RESOLVE: its broken-off fragments turn into Festum. Attacking multiplies it, but there is no other way. Then one partner block:
   - Maya s12_8505: looks like a Fafner, but... / Shoko s12_858a / Koyo s12_860f: so it out-manoeuvres us / Sakura s12_86b0 / Kenji s12_8730: no way we can beat a Mark Sein / Mamoru s12_87c8: if Gouvain beats Kazuki's model he stands at the summit of justice / Michio s12_8836: fighting my old man's research / Canon s12_88ed: finishes Soshi's sentence.
3. HP_NIC_80/60/40/10: Soshi's damage reports.
4. HP_NIC_50: its arm becomes a sword; `あぶない一騎！よけろ！` (s12_8e7a no-partner copy, s12_8e9e Maya copy [code]). Partner blocks: Maya's plea to remember they fight to protect memories; the others react to "it's switching to close combat".
5. COMMENT_FRIENDS_3: the multiplying enemies are only fragments; kill the main body and the rest should vanish (`そう願いたい`).
6. HP_NIC_00: it stops moving. Kazuki: did we get it? Soshi: wait... it is about to fire Fenrir and take the island with it. Kazuki grabs it (`そんなこと！させられるかッ！！`) and flies off. Soshi: `命令だ！放せ！` Kazuki: `総士。俺は島を守る…` / `俺はここにいる…` Signal lost. Soshi: forgive me.
   - Variant A [code], Maya is the fielded partner (0x8006 = 1, 11 or 21): s12_95ef, s12_9626, no Yumiko.
   - Variant B, anyone else: Maya with Yumiko, s12_9640, s12_9670, s12_9692 (`真矢…しっかりして`), s12_96b4.
   - Common: Kazuki calls in, s12_970c: it was destroyed offshore, the island is safe. Soshi s12_9753.
   - Variant A continues s12_9788, s12_97c1, s12_97e1 (`戻ろう！` she is out there with him). Variant B s12_9818, s12_9844, s12_9864 (`早く戻ってきて` she waits on the island).
7. Damage events: Kazuki hit / downed / assimilated (at 100% he speaks the Festum's question to a horrified Soshi, s12_8c33 to s12_8c65). Partner hit by Kazuki, partner hits Kazuki, partner downed, 50%, 30% (alternate consciousness takes over), ejection. Out-of-area and idle scoldings.

**ENDING** (one of six [code], picked from affinity counters raised in the interval talks; captions are the separators)

1. **Soshi** s12_14d5 to s12_1cf3, caption 翌日. Kazuki and Soshi walk round the damaged island, stop where they once talked (s12_1771). Kazuki now understands `島を守りたい`: the island was the paradise Soshi said it was. They vow to protect it until the world becomes one. Soshi: proud to have lived with you on this island; however far apart, let's come home `この蒼穹の楽園へ` (title word).
2. **Maya** s12_1d33 to s12_2b64, caption 戦いから２週間後. Hitori Mountain: she climbs the rock face, he takes the trail. She asks him to free-climb with her, gets overexcited, lists the two times he saved her (this mountain; the transport plane when she cried), says she wants him with her always, then laughs it off (`なーんてね！` s12_27ee). He switches from `遠見` to `真矢` (s12_2823) and promises to fight for her. She starts to confess; cut.
3. **Shoko** s12_2b94 to s12_36df, caption 翌日. Maya runs up: Shoko has collapsed; Maya's mother and Dr Hazama took her home. Maya sends Kazuki ahead and says alone `翔子に優しくしてあげてね…` (she is stepping aside, s12_2e9b). At the bedside Shoko calls herself a burden; he says he can fight because of her, wants to live here with `羽佐間と…翔子と`. She finishes the confession she could not finish last time (s12_34cd, see INTERVAL_SHOKO): `私は…あなたが好きです。` He asks her not to say she doesn't care what happens to herself.
4. **Sakura** s12_36f2 to s12_4076, caption 戦いから２週間後. Sakura (judo) has been throwing Kenji and Mamoru every day after school; Kazuki jokes, gets drafted, and throws her. He praises her love of family; she bristles, then thanks him by training him into the floor. `大切な人たちのために！！`
5. **Canon** s12_40b0 to s12_4a3d, caption 戦いから数日後. Canon drops in, "nowhere else to go". She turned Kenji down; Maya and Shoko showed her round Alvis. Kazuki asks her to become a real comrade; "I was your enemy" / "not now". She will fight for herself and `新しい戦友たちのために`.
6. **Fumihiko** s12_4a6b to s12_533d, caption 戦いから数日後; default when no counter is high enough [code]. Kazuki makes breakfast and nags his father awake. Comedy, then Fumihiko apologises for dragging him into the war; Kazuki says he fights by his own will and won't waste his mother's death. `いただき…` is cut off by the alarm (Yumiko's announcement). Both run. Fumihiko alone: `頼りにしてるぞ！一騎…！`

There is no Koyo, Kenji, Mamoru or Michio ending.

For QA [code, not played]: Maya's ending needs her counter at exactly 7. At 4 to 6 without enough Soshi points the jump goes to SHOKO's ending, which looks like a bug in the original.

### 12.2 Jokes and running gags
- s12_4b4d `おれは司令だ…もう少し寝かせろ…` Pulling rank to stay in bed.
- s12_4c8a `俺は家庭に仕事を持ち込まない理想的な父親なんだ。` Excuse for not looking like a commander. Payoff s12_4cc9: real ideal fathers would be offended.
- s12_4d28 `座って食えよ！行儀悪いな！` Role reversal: son scolds father. s12_4d50 `似てきたぞ` = like his late mother; he won't say it (s12_4db8).
- s12_379e `はぁ…今日も足腰立たなくなるまで/投げられるのデスカ…` Mamoru's katakana `デスカ` = lifeless resignation.
- s12_3765 `姉御～` Kenji's yakuza-style name for Sakura ("Boss", "Sis"). s12_37e1: training leaves no time for `ナンパ`. The gag runs through the game.
- s12_3832 then s12_385c, s12_3893: Kazuki cheers them on as a bystander, then `…俺も…か？`.
- s12_4049 `まだまだ！/ほら！立って立って！` right after "I give up".
- s12_411c, s12_41b6, s12_41da: Kenji's pass reported as a tactical fact: `剣司に外に行こうと誘われたが断った` / `それが正解だと思う` / the girls concurred.
- s12_4284 to s12_430b: `好きか？` Kazuki hears romance, Canon means "are they good people to you".
- s12_87ff `我がゴウバインが正義の頂点に…` and s12_9e21 `レッツ！ゴウバイン！！`: Mamoru as his manga robot.
- s12_90dd `俺のは長距離型だってのによォ！` Kenji whining that the boss goes melee.
- s12_8fc0 / s12_8ffb: Soshi's encouragement; Koyo: easy for you to say.
- s12_b8ad `ただのグチだ`: Michio "just griping".

---

## STAGE 13 (route B, twin of 11)

### 13.1 Synopsis
**PROLOGUE** (aboard the returning transport plane: Michio, Kazuki, Fumihiko, Canon, Yumiko, Soshi; same text as stage 11)
1. The island is badly hit. Fumihiko: no landing there, ditch in the sea; pilots to the hangar, launch on touchdown.
2. Yumiko counts down; hard impact; they run aground in the shallows. Soshi opens the hangar hatch.

**BRIEFING**: Soshi admits it is bad, but they cannot lose here. Kazuki: I'll wipe out the Festum and protect Tatsumiyajima.

**BATTLE**
1. BATTLESTART: short, all set, go.
2. COMMENT_FRIENDS_1 (one partner): reactions to the ruined island. Soshi: underground is barely intact; destroy them before they get in. Sakura: they did as they pleased while we were out. Mamoru blames himself in hero voice. Michio jokes that the place has changed; Soshi answers seriously.
3. DISAPPEAR_PLE: the Pleiades type vanishes, lost from Soshi's system too.
4. CRASH_ALCYONE: the small ones self-destruct on contact.
5. COMMENT_FRIENDS_2: no end to them; clear the spawn and drag out the main body.
6. VAN_ALC_3: is it over? The lost one reappears and multiplies; it multiplies only while visible, so strike then.
7. COMMENT_FRIENDS_3: that's the main body; finish it before it multiplies.
8. HP_PLE_80/60/40/10, then STAGE_CLEAR: `か…勝った。` / `ああ…そうだな。`

**RESULT** (exactly one): GOOD: the island is saved, everyone underground is safe, let's go to them. NORMAL: well done, but losses are a bit high and supplies are finite. BAD: `どうにか勝てた…というところか`; he lets it go this once; `次は期待している`.
(In stage 11 the NORMAL/BAD lines criticise his use of the new Mark Sein. Not here.)

**INTERVALS** (player picks whom to visit; each stands alone)
- **SOSHI**: Kazuki thanks him: linked through the Siegfried System he feels he is not fighting alone.
- **TSUBAKI** (=11): "It isn't over", he recognises the girl from the underground capsule. `はじめまして…一騎。` She is Soshi's sister, protects the island through the Brünnhilde System, thanks him, warns "it will come once more", vanishes.
- **MAYA**: snaps photos of tired Kazuki; "a lifetime treasure"; he blushes, she shoots that too; more tomorrow.
- **KENJI**: monologue: travel made him a finer man; "student council president Kenji Kondo is back, hotter than ever". Notices Kazuki's blank face, declares a showdown with his long-time rival, postpones: busy (chasing girls).
- **MAMORU**: sulking in/with a new handmade Gouvain helmet he never got to wear; nobody sees how cool it is; Kazuki cannot answer.
- **SHOKO** (=11): collapses, wakes later; Dr Tomi says exhaustion. In New UN captivity she kept thinking he would come, as he did when they were small. About to confess when Fumihiko walks in (`一騎。ここにいたのか。仕事が…`), sees, says `何でもない`. She giggles, sends Kazuki to help him. (Picked up in the stage 12 Shoko ending; that is route A, so its reference is to the stage 11 copy.)
- **KOYO**: humming; Mrs Hazama looked after his dog Chocolat, who got on famously with Shoko's cat Coo. He sees an omen of a happy future (himself and Shoko). Kazuki doesn't get it.
- **SAKURA** (=11): we won, we protected the island like my father did; wishes he had seen it. Asks to be left alone (to cry).
- **MICHIO**: caught clearing his throat outside the infirmary: hoping to see Yumiko. Kazuki says she is at the shelter treating the injured, offers to take him; he flees.
- **CANON** (=11): why do you fight? For friends and family / "I don't understand". She fought because ordered. Perhaps no longer a `軍人`, still a `兵士`. `以上だ。何か質問は？`

### 13.2 Jokes and running gags
- s13_1fae `よりイケメン度を増して帰ってきたぞーッ！！` Fake statistic "handsome level". s13_1ef5 `旅は人間を成長させるという` mock-solemn proverb.
- s13_20fd `長年のライバル関係って…いつからだ？` Kazuki never noticed. s13_2130 `多忙につき勝負はお預けだ` stiff business phrase as a dodge.
- s13_1e78 `明日も撮るのか！？`
- s13_23d0 `…ちょっと俺には答えられない。` Honest dodge about the helmet.
- s13_2bf4, s13_2ccc: dense Kazuki: `暗示って……何を？？`
- s13_30d7, s13_3120 `じゃあ。そういうことで。あばよッ！` Michio's bolting excuse.
- s13_343a, s13_35d8 `以上だ。何か質問は？` Canon ends a heart-to-heart like a mission briefing.
- s13_743c `しまったぁッ！/一騎ッ！/危険があぶないッ！` Deliberate redundancy ("the danger is dangerous!"). Keep it silly: "Danger is imperiling you!"
- s13_7315 `機動侍ゴウバイン見参！` Parody of `機動戦士ガンダム`: "Mobile Samurai Gouvain".
- s13_71d0 `とうッ！脱出！！` Tokusatsu jump shout while ejecting.
- s13_8ae3 `ゴウバ…じゃないッ/マークフュンフ！` Soshi nearly calls him Gouvain. "Gouv-- I mean, Mark Fünf!"
- s13_8b38 / s13_8b70: `すっかり変わっちまったなァ` ("gone and changed on me") vs Soshi's literal, sad reply.
- s13_8e64 to s13_8ed1: Kenji wants to go home; Soshi: kill everything on the island on your way; `…言うと思ったよ`.
- s13_8f4e / s13_8f8d: Michio delivers Soshi's own order; Soshi can only say `了解…`. Compare Soshi's s13_8f11, same words: keep the English the same.
- s13_92d3 `２人とも/お兄さんの活躍を/見ておきなさい！` to Kazuki and Soshi; Soshi: `………`.

---

## STAGE 14 (route B finale)

### 14.1 Synopsis
**PROLOGUE** (CDC: Fumihiko, Soshi, Tsubaki, Yumiko; then Kazuki)
1. Damage reports; Soshi: we survived somehow. Fumihiko: a breather at last. Tsubaki: `それは無理だよ。`
2. Soshi: `乙姫！？…岩戸から出てきたのか？` She came to tell everyone `強い力が来るよ…` A Festum.
3. Yumiko detects it: sea level, fast, heading for the island; unidentifiable. Battle stations maintained.
4. Soshi: this one is different. Kazuki: `俺と総士と…みんながいればきっと勝てる！` Fumihiko to himself: we rely on you.

**BRIEFING**: Soshi: I have to ask you all to fight once more. Kazuki: I know. Let's go, Soshi.

**BATTLE** (as stage 12, reworded)
1. BATTLESTART: looks like a Fafner? Soshi: a Fafner assimilated by a Festum, a unit never seen before. `あのフェストゥムを無に還してほしい…` Kazuki: let's make them understand this island exists, and its pain.
2. FES_RESOLVE: fragments become Festum. Partner blocks: Maya, Shoko, Koyo (outclassed, "fight smarter" / "I know!"), Sakura, Kenji ("this is just a Fafner!"), Mamoru, Michio ("no rest even at home"), Canon (`こうはなりたくないものだな…`).
3. HP_NIC_*: damage reports. HP_NIC_50: arm becomes a sword, it wants close combat; Maya's block is the same text as stage 12.
4. COMMENT_FRIENDS_3: one partner block.
5. HP_NIC_00: the Fafner shuts down, the others vanish with it. Then it goes to fire Fenrir. Kazuki grabs it. `そいつを放せ！` / `だめだ！` / `命令だ！放せ！` / `総士……俺は島を守るよ。` / `今までありがとう…さよならだ。` Soshi: `一騎ッ！！戻れ―――ッッ！！！`
6. Signal lost, Mark Elf's reading gone. Soshi: have I lost a friend nobody can replace?
   - Variant A [code], Maya fielded: s14_56cc, s14_56fe, s14_5731.
   - Variant B, anyone else: s14_5751, s14_5775, s14_57ae, s14_57e9.
   - No reply comes. End of script text.

**No RESULT, INTERVAL or ENDING events** (nor in stage 12, apart from its ENDING). Extra events against stage 12: HP_BABALON_50 and HP_MTHERION_50.

### 14.2 Jokes
- s14_5a0a `こ…怖いよぉッ！母ちゃん！！` Kenji. s14_5b98 `わ、わざとじゃないよ！`
- s14_5db2 `来るなら来てみろ偽ファフナー！` Mamoru, hero taunt. s14_5f46 `一騎…許せ！` melodramatic samurai apology.
- s14_71fc `バッカヤロ！俺は味方だっつーの！` Michio.
- s14_754b `おっと！ゴメンゴメン！` Michio, breezy after shooting Kazuki.

---

## 2. Missing or wrong speaker codes

Every coded speaker in stages 12 to 14 that has a portrait op was compared with the portrait shown: no mismatch. Six lines have no code:

| ID | JP | Real speaker | Why |
|---|---|---|---|
| s12_1bb9 | …… | KAZ | Same portrait as his s12_1c16 (silent reaction to `わからない`) |
| s12_9556 | …… | KAZ | Same portrait as his s12_952d; last silent shot before the blast |
| s12_96fc | ！ | none | Portrait cleared; everyone's start as the call comes in |
| s13_1996 | …… | TBA | Tsubaki's portrait; she appears |
| s14_1280 | …… | TBA | Tsubaki's portrait; pause before `フェストゥム。` |
| s14_560d | …… | KAZ | Same portrait as s12_9556 |


Also uncoded by design: captions s12_14d5, 1d33, 2b94, 36f2, 40b0, 4a6b, and tutorial lines (`照準を敵に…`, `ロックオン状態で…`, `○ボタンで…`).

---

## 3. Terms

English marked * is my proposal from memory or transliteration; check against the official release before it enters the glossary.

| JP | Proposed | First use here |
|---|---|---|
| フェストゥム | Festum | s12_12c4 |
| ファフナー | Fafner | s12_1730 |
| 竜宮島 | Tatsumiyajima (official reading; not "Ryugujima") | s12_1351 |
| アルヴィス | Alvis | s12_4233 |
| 岩戸 | the Iwato* (sacred cave of the Amaterasu myth; where Tsubaki sleeps) | s12_1241 |
| ひとり山 | Hitori Mountain* | s12_1d67 |
| 楽園 | paradise (motif; also stage 1's title) | s12_18cf |
| 蒼穹 | azure sky (title word) | s12_1cf3 |
| アーカディアン・プロジェクト | Arcadian Project | s12_29f8 |
| 人類軍 | Human Army* | s12_45cb |
| 新国連 / 新国連軍 | New UN / New UN Forces* | s12_4614 / s12_8564 |
| ＣＤＣ | CDC | s12_51b9 |
| 重力振 | gravity tremor* | s12_1302 |
| 第一種戦闘配置 | battle stations, Condition One* | s12_1415 |
| 警戒警報 | alert | s12_518d |
| 同化 | assimilation / assimilate | s12_549b |
| 変成意識 | altered consciousness* (defined by Yoko early in the game: match it) | s12_9b2a |
| コア | core | s12_b91a |
| 本体 | main body | s12_b529 |
| 換装地点 | weapon change point* | s12_8deb |
| ブルク | the Bulk / Burg* (Fafner hangar) | s13_119b |
| ジークフリード・システム | Siegfried System | s13_17b1 |
| ブリュンヒルデ・システム | Brünnhilde System | s13_1a61 |
| シェルター | shelter | s13_3059 |
| 移動要塞 | mobile fortress | s13_920f |
| ザルヴァートルモデル | Salvator Model | s12_8372 |
| マークザイン | Mark Sein (Kazuki, route A) | s12_85b3 |
| マークエルフ | Mark Elf (Kazuki, route B) | s13_82de |
| マークドライ | Mark Drei (Sakura) | s12_6b98 |
| マークフィアー | Mark Vier (Koyo) | s12_6297 |
| マークフュンフ | Mark Fünf (Mamoru) | s12_701b |
| マークゼクス | Mark Sechs (Shoko) | s12_671f |
| マークジーベン | Mark Sieben (Maya) | s12_5e1e |
| マークアハト | Mark Acht (Kenji) | s12_74f9 |
| メガセリオン | Megatherion* (Michio; label MTHERION) | s12_b3ba |
| ベイバロン | Babalon* (Canon; the game's own label is BABALON, not Babylon) | s12_7ede |
| プレアデス型 | Pleiades type | s13_6671 |
| アルキオネ型 | Alcyone type (dialogue says only `小型のフェストゥム`, s13_673b) | eboot |
| ノルン | Norn(s) (barrier drones) | s12_55cf |
| フェンリル | Fenrir (self-destruct weapon) | s12_9363 |
| マインブレード | Mine Blade | s12_5635 |
| レールガン | Railgun | s12_5702 |
| ドラゴントゥース | Dragon Tooth | s12_5797 |
| ロングソード | Long Sword | s12_5856 |
| ピラム | Pilum | s12_58db |
| ルガーランス | Luger Lance | s12_5961 |
| デュランダル | Durandal | s12_59e7 |
| ゲーグナー | Gegner | s12_5a6f |
| ガルム-44 | Garm 44* (label GARUM44) | s12_5b3b |
| スコーピオン | Scorpion | s12_5c05 |
| プラズマライフル | Plasma Rifle | s12_5c8e |
| 次元砲 | Dimension Cannon* | s12_5d6f |
| ゴウバイン / 機動侍ゴウバイン | Gouvain* / Mobile Samurai Gouvain* | s12_87ff / s13_7315 |
| ショコラ | Chocolat* (Koyo's dog) | s13_29c3 |
| クー | Coo* (Shoko's cat) | s13_2a45 |
| 皆城乙姫 | Tsubaki Minashiro (kanji look like "Otohime") | s13_1a1b |
| あなたはそこにいますか | "Are you there?" (fixed slogan; one wording everywhere) | s12_8c65 |

---

## 4. Voices

**Soshi (SOU)**: `僕`; calls Kazuki `お前`/`一騎`. Clipped, controlled, plain-form commands. Polite only to Fumihiko and Michio.
- s12_11a6 `そうですね。今回は我々の辛勝…` (to Fumihiko); s14_1140 `司令。`; s12_79e4 `日野さん、…下さい`
- s12_1bcb `でも僕は…お前と一緒なら`; s12_94aa `命令だ！放せ！`; s14_5697 `僕は…かけがえのない友を…`
- Address: `遠見`, `羽佐間`, `要`, `日野さん` by surname; `一騎`, `甲洋`, `衛`, `剣司`, `カノン`, `乙姫` by given name. In attack/evade/wait orders he uses the unit name (`マークジーベン`), in "cover Kazuki" orders the person (`遠見、一騎の援護に回れ`). Keep that split.

**Kazuki (KAZ)**: `俺`. Laconic, hesitant (`そ…そうか`), polite only to Michio in these stages.
- s12_1c4d `俺はお前と一緒に…`; s12_29f8 `…そんなことじゃない`; s12_4d28 `座って食えよ！`; s13_2f82 `あれ？道生さん。どうしたんですか？`; s13_1c83 `と、遠見…`
- Address: `総士`/`お前`, `遠見` (`真矢` only from s12_2823), `羽佐間` in person but `翔子` in battle and at emotional points (s13_24a9 `翔子！おいッ！` then s13_24c5 `羽佐間…大丈夫か？`), `咲良`, `甲洋`, `剣司`, `衛`, `カノン`, `道生さん`, `父さん`, `君` to Tsubaki.

**Maya (MYA)**: `私` (once `わたし`, s12_1d67); `一騎くん`, `翔子`. Bright, chatty, drawn-out vowels, `もん`, nervous retreat into jokes.
- s12_1f49 `一騎く～ん！もうすぐ着くよ～！`; s12_25af `頼もしく見えたもん`; s12_27ee `なーんてね！`; s13_1df5 `いいよぉ～！`; altered: s12_a5e4 `そこ邪魔ッッ！！`, s13_7a12

**Shoko (SYO)**: `私`; `一騎くん`, `皆城くん` (s13_7d47), `おじさん` for Fumihiko, `遠見先生`. Soft, apologetic, trailing dots; one formal `あなた` in the confession.
- s12_2fba `いつも心配かけてごめんね`; s12_340a `私は…どうなってもいい`; s12_3535 `私は…あなたが好きです`; s13_28d0; altered: s12_a9eb `一騎くんをいじめるなーッ！！`, s13_7ddc `私の一騎くんに手を出すなーッ！！`

**Sakura (SAK)**: `私`, `あんた`/`あんたたち`, bare names. Tomboy: mixes rough `だよ/だろ/な` with `わよ/わね`. `父さん`, `母さん`.
- s12_3724 `さてと…あんたたち`; s12_3be4 `私をバカにしてんの！？`; s12_3fd6 `待ったなし！`; s12_6d73 `なにやってんのよ、一騎！`; s13_2e4a `一騎。ごめん…`

**Kenji (KEN)**: `俺`; `姉御` (Sakura), `てめェ一騎`, once `剣司様` of himself. On the ground: loud, vain. In the cockpit: whimpering.
- s13_1f67 `イケメン生徒会長！近藤剣司様が！！`; s13_1ffa `てめェ一騎！`; s12_3765; s12_7523 `わ、わかったよ…`; s13_6f99 `俺、家に帰る！！`

**Mamoru (MAM)**: ordinary self `僕`, mild, gloomy (s12_38cd `僕も……`, s13_226e `結局かぶれなかったよ…`). In the cockpit `俺`, hero-show diction with `ぜ`.
- s12_719f `おうよ！力の限り戦うぜ！`; s12_7280 `助太刀するぜ！`; s13_8aab `俺が…俺が島を留守にしたばかりに`; s14_4a4d. Never let the two registers blend.

**Koyo (KOU)**: `俺`; `一騎`, `総士`, `羽佐間のおばさん`. Easy-going, friendly `だろー？`, `いやぁ`.
- s13_29c3, s13_2b7e, s12_8ffb `難しいことを言ってくれるよ…`, s12_af60 `ゴ、ゴメンよ！`; altered: vacant s12_ad82 `どうして俺…こんなところに？`

**Michio (MIT)**: `俺`, jokingly `お兄さん`; `一騎`, `総士`, bare `弓子`, `親父`. Slangy older brother: `ねェ`, `ちまった`, `やべェ`.
- s12_8836 `なんだァありゃ。`; s12_b2d9 `悪ィな！`; s13_92d3; s13_3120 `あばよッ！`; s14_7391 `そう心配するな。`

**Canon (CAN)**: `私`; `お前`/`お前たち`, all given names without honorific. Military, no feminine endings, no contractions; plain declaratives; `了解`, `以上だ`.
- s12_411c `別にどうということはない。`; s12_45cb; s12_49cc `礼にはおよばない。`; s13_35d8 `以上だ。何か質問は？`; s14_6f68 `限界だ。本機を捨てる。`

**Fumihiko (FMI)**: `俺` (`おれ` half asleep, s12_4b4d); `一騎`, `お前`, `総士くん` (s14_1587), `きみたち`. On duty: orders. At home: drowsy, evasive, dry.
- s12_1415 `総員、全ての作業を中断！`; s12_4c6e `…気にするな。`; s12_4e0b `本当にすまないと思っている`; s12_525f `やれやれだ。`

**Yumiko (YMI)**: operator reports in clipped nouns (s12_1302 `重力振検知！`), formal announcements (s12_5153), sisterly to Maya (s12_9692 `真矢…しっかりして。`), a plain scream (s13_1292).

**Tsubaki (TBA)**: `私`; calls Kazuki `一騎` and Soshi `総士` with no honorific. Childlike, calm, short sentences in `よ`/`の`; ominous because so simple.
- s12_11eb `まだ…終わってないよ。`; s13_19d5 `はじめまして…一騎。`; s13_1a61; s13_1b66 `すぐにわかるよ…`; s14_11a4 `それは無理だよ。`

---

## 5. Sense traps

**Theme**
- s12_94ce `総士。俺はここにいる…` He answers the Festum's question `あなたはそこにいますか`. "I'm here", worded to echo the slogan; also echoes s12_147d `ここにいる`. Not "I'll stay here" (he is flying away).
- s14_4643 `無に還してほしい`: "return it to nothingness", the Festum's own idiom. Not "defeat it".
- s14_46bc `この島の存在と…島が受けた痛みをわからせてやろう`: make THEM understand that the island exists, and its pain.
- s12_4a3d, s12_1cf3: `戦友` and `蒼穹` are title words (戦友 is a stage title). Keep the link.

**Omitted subject or object**
- s12_94aa / s14_553e `放せ！` Let go of the ENEMY. Not "release me", not "fire". s14_551e `だめだ！` = "No!", refusing.
- s12_9430 `させられるかッ！！` "Like hell I'll let it!"
- s12_2d56 `捕虜になって…帰ってきたと思ったら` SHOKO was the prisoner. s12_2d9f: `昨日` = Kazuki's stunt with the enemy.
- s12_2e9b Maya alone, after he left: she gives up her own chance. Don't make it breezy.
- s12_34cd `この間最後まで言えなかったこと` the confession Fumihiko interrupted (s11/s13 INTERVAL_SHOKO).
- s13_1b05 `もう一度くるよ` an enemy, not "I'll come again".
- s13_2bb1 Koyo's "happy future" is his and Shoko's; he never says so. Leave the hint, don't explain.
- s13_2e91 `ひとりにしてくれない？頼むから…` She is about to cry, not angry.
- s14_5775 `どうして一騎くんだけが…私たちのために` "Why does it have to be only Kazuki... for our sake!"

**Idiom, irony, register**
- s12_11a6 `辛勝` a narrow win, not a "painful" one.
- s13_1698 `次は期待している` after a bad result: "I expect better next time."
- s13_15bf `どうにか勝てた…というところか` faint praise: "Scraped by, I suppose."
- s12_b596 `そう願いたい` "Let's hope so." He is not sure.
- s12_23fe `それは抜かして２回` twice NOT counting the self-destruct incident.
- s12_22d7 `自分で何言ってるのか` she is flustered with herself.
- s12_3c1b `ほめたつもりだよ` "I meant it as a compliment."
- s12_430b `そういう意味なら。好きだよ` "In that sense, sure, I like them."
- s12_41b6 `正解` turning Kenji down was the right call.
- s12_4e44, s12_4eb5: sincere; the comedy stops at s12_4df9.
- s12_50fe `いただき…` the pre-meal phrase cut off; needs a cut-off English line ("All right, let's e--").
- s13_3546 `軍人` (member of a military) vs s13_3583 `兵士` (one who fights): "maybe not military any more, but still a soldier". Two different words needed.
- s13_7d47 `痛み` here = 傷み, damage to the machine, not pain.
- s13_1158 `降りる` to land; `着水` to ditch.
- s14_4b0b `同化の果てがこのザマか` contempt: "So this is where assimilation gets you."
- s12_8372 `多分`, s12_8875 `おそらく`: Soshi is guessing; keep the hedge.
- s12_88ae `親父の研究成果` Michio's father is Yoji Hino, who developed these machines: "my old man's research".
- s12_86b0 vs s14_4950: "Festum are coming out of the Fafner", not "from Fafner to Festum".
- s13_82de, s14_6eb6 `マークエルフのミスか。未熟な腕だ。` Canon means Kazuki, coldly.
- s12_8730 `敵いっこない` = かないっこない, "no way we can match it". Nothing to do with "enemy".
- s12_9fe4 `どこ見てんだ！` Sakura, angry at friendly fire: "Watch where you're shooting!"

**Consistency**
- s12_9d7f, s14_5d47 and the like: Soshi's "can you cover him?" lines differ slightly per stage by design; no need to harmonise across stages, only within one partner's set.
- ASSIMIL_MYFAF_100 (s12_8c1f, s13_6b84, s14_4dfc): slogan order differs (stage 12 puts Soshi's shock BEFORE the slogan, stage 14 AFTER it; stage 13 is the shortest). Keep each order.
- Ending captions are space-padded to centre them (s12_14d5 etc.): re-centre in English.
