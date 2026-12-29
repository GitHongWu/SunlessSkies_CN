# ParaTranz 衍生译文核对与修复建议

整理于 2026-12-27，依据 [ParaTranz 5731](https://paratranz.cn/projects/5731) 的 2026-12-15 快照。Steam 与 Epic 的 32 条记录逐条相同，以下合并列出，编号沿用检查报告中每个平台的出现顺序。

**本次仅整理，全部保留现值。** 这份清单记录的是自动同步时无法直接决定的差异，不能据此认定游戏中有 32 处漏译。没有改写运行词表、同步规则或 ParaTranz 项目。

## 另存待审的区域跳转指令（39 条）

[NEW/events.json](placeholder-mismatch/NEW/events.json) 从 2026-12-26 修正批次移出，留待下次审校。当前 Steam 和 Epic 汉化补丁均不替换 `ExoticEffects` 字段。这 39 条单独保存，不计入下方 32 条衍生译文记录。

底稿为 ParaTranz 2026-12-28 快照，已核对游戏数据和 2026-12-15 快照。游戏按英文逗号拆分指令，将区域参数传给 `PlayerController.Warp`。12 月 28 日快照使用中文逗号和中文地名，待审文件按原文保留英文逗号和区域参数。

| 原文及建议保留的指令 | 词条数 |
| --- | ---: |
| `[MOVE_TO_REGION],Albion` | 10 |
| `[MOVE_TO_REGION],The Reach` | 12 |
| `[MOVE_TO_REGION],Eleutheria` | 11 |
| `[MOVE_TO_REGION],The Blue Kingdom` | 6 |

下次审校前，按文件、键和完整原文核对最新译文，跳过已修正的词条。

## 另存待审的任务完成标记（81 个词条，102 处）

[完整词条、修复方案和等级核对表](placeholder-mismatch/README.md) 来自 2026-12-26 修正批次，已按 2026-12-28 快照核对。Steam 和 Epic 均兼容 `[完成]` 与 `[COMPLETE]`，统一写法留待下次审校。这批词条单独统计，不计入下方 32 条衍生译文记录。

## 处理优先级

| 建议 | 条数 | 对应编号 |
|---|---:|---|
| 按属性、变量或等级分别核对 | 10 | 01、02、04、05、06、09、10、11、25、26 |
| 比对正文时识别等价的完成标记 | 13 | 12–24 |
| 沿用成对的中文引号 | 2 | 07、08 |
| 保留指定换行与按键间距 | 4 | 03、30–32 |
| 确认并固定单数名称的来源 | 3 | 27–29 |

原报告按差异类型统计为 14 条同文多译、18 条标记或排版差异。这里按建议处理方式重新分组。第 20 条虽然有多种写法，去掉完成标记后正文相同，因此归入完成标记组。第 11 条仍有两种正文，需单独核对。

建议优先处理 10 条上下文问题，再确认 3 条复数来源。其余 19 条可用明确的格式规则处理。若这些建议获确认并通过回归测试，预计可将这批需要反复人工核对的项目减少到 10 条。

## 如何回查

- 下方按处理方式列出每条的完整游戏原文、补丁现值、来源和建议。来源依次为 ParaTranz 文件、词条键以及可能存在的变量和等级路径。
- [结构化明细](review.json) 保存全部 32 个游戏键及其 60 处来源，包含来源英文、原始译文和分支路径。该文件仅供核对，不可直接导入 ParaTranz。
- 代码块使用 JSON 字符串表示文本。外层双引号只表示字符串边界，`\n` 代表 LF，`\r\n` 代表 CRLF，`\"` 代表英文双引号。空格按原数量保留。所有运行键均位于两版的 `Text/ui.txt`。
- 标记处理可对照[补丁中的完成标记逻辑](../../src/shared/RemainingCompositionLocalization.cs#L395)。译文由 ParaTranz 项目贡献者提供，按 [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) 整理。

## 建议的验收方法

1. 用同一快照复查两版，确认没有意外写入。对各组模拟一次正文更新，检查允许同步的条目是否只更新目标键。
2. 分别测试来源清空、多个正文互相冲突、原文或格式变化。遇到无法确认的情况应保留原值，在审核报告中列出原因，不影响其他明确更新。
3. 逐条检查任务完成状态和人物代词。用游戏界面确认按键位置、按钮换行和富文本样式。再次导入相同快照时应无重复改写。

以上是后续修复的验收建议，本次整理未做游戏内验证。

## 按上下文核对（10 条）

保留现值，分别核对属性、变量、等级和显示位置。缺少上下文时，不用一种译法覆盖其他分支。

### 01 · A gentleman

同一属性 133374 的不同变量分别使用「一位绅士」和「一位男士」。按变量读取，先核对是否有刻意的称谓区分。

```text
游戏原文  "A gentleman"
补丁现值  "一位绅士"
```

```text
快照译文  "一位绅士"
```

- `NEW/qualities.json#133374$VariableDescriptionText/ordeal_penitent/100`

```text
快照译文  "一位男士"
```

- `NEW/qualities.json#133374$VariableDescriptionText/endurance_penitent/100`
- `NEW/qualities.json#133374$VariableDescriptionText/conversion_penitent/190`
- `NEW/qualities.json#133374$VariableDescriptionText/inescapable_truth_penitent/100`

### 02 · Ghost

多个属性的 Ghost/0 分支同时存在英文和中文。先核实英文分支是否作为内部值使用，避免全局替换。

```text
游戏原文  "Ghost"
补丁现值  "幽灵"
```

```text
快照译文  "幽灵"
```

- `NEW/qualities.json#131142$VariableDescriptionText/Ghost/0`
- `NEW/qualities.json#131144$VariableDescriptionText/Ghost/0`
- `NEW/qualities.json#131145$VariableDescriptionText/Ghost/0`
- `NEW/qualities.json#131155$VariableDescriptionText/Ghost/0`

```text
快照译文  "Ghost"
```

- `NEW/qualities.json#131146$VariableDescriptionText/Ghost/0`
- `NEW/qualities.json#131147$VariableDescriptionText/Ghost/0`
- `NEW/qualities.json#131148$VariableDescriptionText/Ghost/0`

### 04 · Mother

132843 保留英文，138057 使用「母亲」。分别核对两个属性的用途，保留已确认的显示译文。

```text
游戏原文  "Mother"
补丁现值  "母亲"
```

```text
快照译文  "Mother"
```

- `NEW/qualities.json#132843$VariableDescriptionText/Mother/0`

```text
快照译文  "母亲"
```

- `NEW/qualities.json#138057$VariableDescriptionText/Mother/0`

### 05 · QuestStart

131797 使用「任务开始」，131798 保留英文。先核实 QuestStart 是否会直接显示给玩家，再决定是否需要中文。

```text
游戏原文  "QuestStart"
补丁现值  "QuestStart"
```

```text
快照译文  "任务开始"
```

- `NEW/qualities.json#131797$VariableDescriptionText/QuestStart/0`

```text
快照译文  "QuestStart"
```

- `NEW/qualities.json#131798$VariableDescriptionText/QuestStart/0`

### 06 · The Signalman is finished with his labours.

139873 使用「他」，139880 使用「她」，英文均为 his。核对两个属性指向的人物，再决定是否修正代词。

```text
游戏原文  "The Signalman is finished with his labours."
补丁现值  "信号员已经完成了他的工作。"
```

```text
快照译文  "信号员已经完成了他的工作。"
```

- `NEW/qualities.json#139873$ChangeDescriptionText/0`

```text
快照译文  "信号员已经完成了她的工作。"
```

- `NEW/qualities.json#139880$ChangeDescriptionText/0`

### 09 · Travel

三个属性分别使用英文、带句号的中文和不带句号的中文。先区分状态名、完整提示和内部值，按属性处理。

```text
游戏原文  "Travel"
补丁现值  "Travel"
```

```text
快照译文  "Travel"
```

- `NEW/qualities.json#133247$VariableDescriptionText/Travel/0`

```text
快照译文  "旅途中。"
```

- `NEW/qualities.json#133248$VariableDescriptionText/Travel/0`

```text
快照译文  "旅途中"
```

- `NEW/qualities.json#133249$VariableDescriptionText/Travel/0`

### 10 · You Commingled your Choirs!

同一属性 135948 的变化说明与等级说明都位于 25 级，分别使用「合唱团」和「重唱之音」。结合两处剧情核对术语，避免混用字段。

```text
游戏原文  "You Commingled your Choirs!"
补丁现值  "你混合了你的合唱团！"
```

```text
快照译文  "你混合了你的合唱团！"
```

- `NEW/qualities.json#135948$ChangeDescriptionText/25`

```text
快照译文  "你已混合了你的重唱之音！"
```

- `NEW/qualities.json#135948$LevelDescriptionText/25`

### 11 · [COMPLETE]Done

统一完成标记后仍有「完成」和「已完成」两种正文。按属性和等级核对，不能只按标记等价处理。

```text
游戏原文  "[COMPLETE]Done"
补丁现值  "[COMPLETE]完成"
```

```text
快照译文  "[COMPLETE]已完成"
```

- `NEW/qualities.json#133031$LevelDescriptionText/0`

```text
快照译文  "[COMPLETE]完成"
```

- `NEW/qualities.json#133325$LevelDescriptionText/0`
- `NEW/qualities.json#135358$LevelDescriptionText/0`
- `NEW/qualities.json#138941$LevelDescriptionText/0`
- `NEW/qualities.json#139299$LevelDescriptionText/1`
- `NEW/qualities.json#139881$LevelDescriptionText/1`

```text
快照译文  "[完成]完成"
```

- `NEW/qualities.json#136038$LevelDescriptionText/1`

### 25 · her

属性 133374 中 penitent_possessive 对应「她的」，penitent_object 对应「她」。保留两个变量的区别。

```text
游戏原文  "her"
补丁现值  "她的"
```

```text
快照译文  "她的"
```

- `NEW/qualities.json#133374$VariableDescriptionText/penitent_possessive/0`

```text
快照译文  "她"
```

- `NEW/qualities.json#133374$VariableDescriptionText/penitent_object/0`

### 26 · one

121348 的等级说明使用「一」，132354 的 test 分支保留 one。先核实测试分支是否面向玩家，避免全局替换。

```text
游戏原文  "one"
补丁现值  "一"
```

```text
快照译文  "一"
```

- `NEW/qualities.json#121348$LevelDescriptionText/1`

```text
快照译文  "one"
```

- `NEW/qualities.json#132354$VariableDescriptionText/test/1`

## 完成标记（13 条）

建议比对前先分离开头的 [COMPLETE]、[complete] 或 [完成]，仅在中文正文唯一时同步。保留游戏原文的完成标记，沿用现有显示逻辑。

### 12 · 兴奋的颓废者的作品未能出版，他的注意力已经移向新的灵感

本地以 [COMPLETE] 开头，快照译文以 [完成] 开头。正文一致，按完成标记规则核对即可。

```text
游戏原文  "[COMPLETE]The Ebullient Decadent failed to get published, and has moved onto another muse"
补丁现值  "[COMPLETE]兴奋的颓废者的作品未能出版，他的注意力已经移向新的灵感"
```

```text
快照译文  "[完成]兴奋的颓废者的作品未能出版，他的注意力已经移向新的灵感"
```

- `NEW/qualities.json#135223$LevelDescriptionText/50`

### 13 · 兴奋的颓废者的作品出版了，但他从商神宫消失了

本地以 [COMPLETE] 开头，快照译文以 [完成] 开头。正文一致，按完成标记规则核对即可。

```text
游戏原文  "[COMPLETE]The Ebullient Decadent was published, but disappeared from Caduceus"
补丁现值  "[COMPLETE]兴奋的颓废者的作品出版了，但他从商神宫消失了"
```

```text
快照译文  "[完成]兴奋的颓废者的作品出版了，但他从商神宫消失了"
```

- `NEW/qualities.json#135223$LevelDescriptionText/100`

### 14 · 悔过的魔鬼决定就此留在你的机车上

本地以 [COMPLETE] 开头，快照译文以 [完成] 开头。正文一致，按完成标记规则核对即可。

```text
游戏原文  "[COMPLETE]The Repentant Devil has become a permanent member of your crew"
补丁现值  "[COMPLETE]悔过的魔鬼决定就此留在你的机车上"
```

```text
快照译文  "[完成]悔过的魔鬼决定就此留在你的机车上"
```

- `NEW/qualities.json#137187$LevelDescriptionText/55`

### 15 · 悔过的魔鬼成了你在空中巴尼特区最有用的熟人

本地以 [COMPLETE] 开头，快照译文以 [完成] 开头。正文一致，按完成标记规则核对即可。

```text
游戏原文  "[COMPLETE]The Repentant Devil has become your most useful contact at Sky Barnet"
补丁现值  "[COMPLETE]悔过的魔鬼成了你在空中巴尼特区最有用的熟人"
```

```text
快照译文  "[完成]悔过的魔鬼成了你在空中巴尼特区最有用的熟人"
```

- `NEW/qualities.json#137187$LevelDescriptionText/90`

### 16 · 悔过的魔鬼正满腹怨气地住在狼之井

本地以 [COMPLETE] 开头，快照译文以 [完成] 开头。正文一致，按完成标记规则核对即可。

```text
游戏原文  "[COMPLETE]The Repentant Devil is now unhappily housed at the Well of the Wolf"
补丁现值  "[COMPLETE]悔过的魔鬼正满腹怨气地住在狼之井"
```

```text
快照译文  "[完成]悔过的魔鬼正满腹怨气地住在狼之井"
```

- `NEW/qualities.json#137187$LevelDescriptionText/80`

### 17 · 悔过的魔鬼如今永久定居在商神宫

本地以 [COMPLETE] 开头，快照译文以 [完成] 开头。正文一致，按完成标记规则核对即可。

```text
游戏原文  "[COMPLETE]The Repentant Devil now lives permanently at Caduceus"
补丁现值  "[COMPLETE]悔过的魔鬼如今永久定居在商神宫"
```

```text
快照译文  "[完成]悔过的魔鬼如今永久定居在商神宫"
```

- `NEW/qualities.json#137187$LevelDescriptionText/70`

### 18 · 陵墓运输总局训诫了车长

本地以 [COMPLETE] 开头，快照译文以 [完成] 开头。正文一致，按完成标记规则核对即可。

```text
游戏原文  "[COMPLETE]The captain was reprimanded by the Necropolis Line"
补丁现值  "[COMPLETE]陵墓运输总局训诫了车长"
```

```text
快照译文  "[完成]陵墓运输总局训诫了车长"
```

- `NEW/qualities.json#135570$LevelDescriptionText/10`

### 19 · 陵墓运输总局接受了车长的说法

本地以 [COMPLETE] 开头，快照译文以 [完成] 开头。正文一致，按完成标记规则核对即可。

```text
游戏原文  "[COMPLETE]The captain's account was accepted by the Necropolis Line"
补丁现值  "[COMPLETE]陵墓运输总局接受了车长的说法"
```

```text
快照译文  "[完成]陵墓运输总局接受了车长的说法"
```

- `NEW/qualities.json#135570$LevelDescriptionText/15`

### 20 · 你给魔鬼带了一只蜜蜂。她现在也是其中之一了

同一句关于蜜蜂的任务在三个来源中使用了两种完成标记，中文正文完全相同。按标记等价处理即可。

```text
游戏原文  "[COMPLETE]You brought the devil a bee. She is one of them, now"
补丁现值  "[COMPLETE]你给魔鬼带了一只蜜蜂。她现在也是其中之一了"
```

```text
快照译文  "[完成]你给魔鬼带了一只蜜蜂。她现在也是其中之一了"
```

- `2.0.7.0/qualities.json#135949$LevelDescriptionText/100`
- `NEW/qualities.json#135949$LevelDescriptionText/100`

```text
快照译文  "[COMPLETE]你给魔鬼带了一只蜜蜂。她现在也是其中之一了"
```

- `NEW/qualities.json#135950$LevelDescriptionText/100`

### 21 · 你找到了她

本地以 [完成] 开头，快照译文以 [COMPLETE] 开头。正文一致，按完成标记规则核对即可。

```text
游戏原文  "[COMPLETE]You found her"
补丁现值  "[完成]你找到了她"
```

```text
快照译文  "[COMPLETE]你找到了她"
```

- `NEW/qualities.json#138209$LevelDescriptionText/0`

### 22 · 你帮助了船夫号上知恩的活死人

本地以 [COMPLETE] 开头，快照译文以 [完成] 开头。正文一致，按完成标记规则核对即可。

```text
游戏原文  "[COMPLETE]You have assisted the grateful dead of the Boatman"
补丁现值  "[COMPLETE]你帮助了船夫号上知恩的活死人"
```

```text
快照译文  "[完成]你帮助了船夫号上知恩的活死人"
```

- `NEW/qualities.json#135568$LevelDescriptionText/40`

### 23 · 你现在可以到达坚石神像了

本地以 [COMPLETE] 开头，快照译文以 [完成] 开头。正文一致，按完成标记规则核对即可。

```text
游戏原文  "[COMPLETE]You may now reach the Adamant Idol"
补丁现值  "[COMPLETE]你现在可以到达坚石神像了"
```

```text
快照译文  "[完成]你现在可以到达坚石神像了"
```

- `NEW/qualities.json#137398$LevelDescriptionText/20`

### 24 · 你说服了布拉巴宗的一些受压迫的工人加入犹大诗篇教会

本地以 [完成] 开头，快照译文以 [COMPLETE] 开头。正文一致，按完成标记规则核对即可。

```text
游戏原文  "[COMPLETE]You persuaded some downtrodden workers at Brabazon to join the Church of the Judas Psalm"
补丁现值  "[完成]你说服了布拉巴宗的一些受压迫的工人加入犹大诗篇教会"
```

```text
快照译文  "[COMPLETE]你说服了布拉巴宗的一些受压迫的工人加入犹大诗篇教会"
```

- `NEW/qualities.json#139126$LevelDescriptionText/2`

## 中文引号（2 条）

建议仅当引号成对、位置可对应时沿用本地中文引号。正文更新时保留新正文，遇到引号缺失或嵌套变化时人工复核。

### 07 · 探索机车残骸时的对话

探索残骸时列车员的对话使用一对中文引号。保留对话边界，避免把其他标点一起替换。

```text
游戏原文  "The wreck hangs in the sky, pocked with recent gunfire. You and the boarding party don your sky-suits: garments of waxed canvas, lined with felt to protect against the cold of the sky. Two of the crew are whispering as they dress. \"What business did Captain Whitlock have in the Blue Kingdom anyway? Why the devil did we trespass on the districts of the dead?\" You silence him. Now's not the time."
补丁现值  "这艘残骸悬挂在空中，遍布着新近的弹痕。你和探索队员穿上了潜天装：这种服装以打蜡帆布制成，内衬毡布，以抵御天野的寒冷。两名列车员一边穿戴一边低声私语：“惠特洛克车长当初为何要去蓝色王国？我们又为何要闯入亡者的辖域？”你止住了他。现在不是说这个的时候。"
```

```text
快照译文  "这艘残骸悬挂在空中，遍布着新近的弹痕。你和探索队员穿上了潜天装：这种服装以打蜡帆布制成，内衬毡布，以抵御天野的寒冷。两名列车员一边穿戴一边低声私语：\"惠特洛克车长当初为何要去蓝色王国？我们又为何要闯入亡者的辖域？\"你止住了他。现在不是说这个的时候。"
```

- `NEW/qualities.json#138755$VariableDescriptionText/Root/0`

### 08 · 旅游家园的两处招牌文字

旅游家园招牌中的“闪亮的奇迹”和“向所有人开放”分别使用一对中文引号。保留两处引号和原有间距。

```text
游戏原文  "This homestead makes a living from tourism: an optimistic trade in the Reach. It has signs boasting of 'glittering wonders', 'open to all'."
补丁现值  "这个家园以旅游业为生：在外野是一个乐观的行业。它的招牌上写着 “闪亮的奇迹”，“向所有人开放”。"
```

```text
快照译文  "这个家园以旅游业为生：在外野是一个乐观的行业。它的招牌上写着 \"闪亮的奇迹\"，\"向所有人开放\"。"
```

- `NEW/qualities.json#132752$VariableDescriptionText/Homestead/91`

## 界面排版（4 条）

建议只对核实过的原文键保留指定位置的换行或空格。正文结构变化时暂停该条同步，避免自动重排。

### 03 · 埃文村信号员新闻

埃文村新闻的游戏原文和本地译文末尾都保留一个 LF，快照译文没有。同步正文时只补回末尾的一个 LF。

```text
游戏原文  "Horror in Port Avon as a senior Tackety signaller has been found dead, seemingly of stomach failure, as reported in the Oracle September 1921 edition. Leaked reports from the coroner indicate a sudden and lethal ingestion of a large quantity of Hybras fungus. The Windward Company have offered their condolences to the family, and a lifetime supply of mushroom soup.\n"
补丁现值  "据1921年9月版《神谕报》报道，埃文村发生了一起骇人事件，当地发现了一具钉鞋党高级信号员的遗体，死因似乎是胃衰竭。泄露的尸检报告提示，他短期内摄入了致死量的海波拉真菌。迎风公司已向死者家属表示慰问，并承诺终身供应蘑菇汤。\n"
```

```text
快照译文  "据1921年9月版《神谕报》报道，埃文村发生了一起骇人事件，当地发现了一具钉鞋党高级信号员的遗体，死因似乎是胃衰竭。泄露的尸检报告提示，他短期内摄入了致死量的海波拉真菌。迎风公司已向死者家属表示慰问，并承诺终身供应蘑菇汤。"
```

- `2.0.7.0/qualities.json#133438$VariableDescriptionText/Gazette/8`

### 30 · 派出侦察兽的按键提示

侦察兽提示中，游戏原文和现值均预留 8 个空格并使用 CRLF，快照译文有 5 个空格并使用 LF。保留按键间距与现有行尾，再检查不同按键提示是否遮挡正文。

```text
游戏原文  "Press        to send out your scout\r\n(costs Supplies)"
补丁现值  "按        派出你的侦察兽\r\n（需消耗补给）"
```

```text
快照译文  "按     派出你的侦察兽\n（需消耗补给）"
```

- `2.0.7.0/ui.json#asset_d4a393f70ee6989a36dd`

### 31 · Hide Advice

保留「隐藏」与「建议」之间的 LF。游戏原文键使用 CRLF，译文当前使用 LF，分别保留。若改译后无法判断断行位置，转人工核对。

```text
游戏原文  "Hide\r\nAdvice"
补丁现值  "隐藏\n建议"
```

```text
快照译文  "隐藏建议"
```

- `2.0.7.0-Addenda/ui-code-steam-2.0.6.454aad8.json#ui_code_steam_2.0.6.454aad8_61ec3c4260fe`

### 32 · Disable Advice

保留「禁用」与「建议」之间的 LF。游戏原文键使用 CRLF，译文当前使用 LF，分别保留。若改译后无法判断断行位置，转人工核对。

```text
游戏原文  "Disable\r\nAdvice"
补丁现值  "禁用\n建议"
```

```text
快照译文  "禁用建议"
```

- `2.0.7.0-Addenda/ui-code-steam-2.0.6.454aad8.json#ui_code_steam_2.0.6.454aad8_b4381bd62c77`

## 物品复数来源（3 条）

建议按指定文件、键和单数原文绑定来源。先确认选择，再同步到对应复数键。来源被清空、改名或出现歧义时保留现值。

### 27 · Commingling of Radiances

建议绑定 NEW/events.json 的 306276$Name，沿用「辉光交映」。属性 138919 的原有粗体与分字间距留在其自身语境。

```text
游戏原文  "Commingling of Radiances"
补丁现值  "辉光交映"
```

```text
快照译文  "辉光交映"
```

- `NEW/events.json#306276$Name`

```text
快照译文  "<b>辉 光 交 映</b>"
```

- `NEW/qualities.json#138919$Name`

### 28 · Firkin of Red Honeys

建议绑定 NEW/prospects.json 的 138996$Name，保留「一小桶红蜂蜜」的数量和单位。属性名「小桶红蜂蜜」保持独立。

```text
游戏原文  "Firkin of Red Honeys"
补丁现值  "一小桶红蜂蜜"
```

```text
快照译文  "一小桶红蜂蜜"
```

- `NEW/prospects.json#138996$Name`

```text
快照译文  "小桶红蜂蜜"
```

- `NEW/qualities.json#138996$Name`

### 29 · Trunk of Illicit Literatures

建议绑定 NEW/prospects.json 的 138995$Name，保留「一箱非法文学作品」的数量和包装。属性名「非法文学作品」保持独立。

```text
游戏原文  "Trunk of Illicit Literatures"
补丁现值  "一箱非法文学作品"
```

```text
快照译文  "一箱非法文学作品"
```

- `NEW/prospects.json#138995$Name`

```text
快照译文  "非法文学作品"
```

- `NEW/qualities.json#138995$Name`
