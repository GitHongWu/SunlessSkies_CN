# 缺少等级译文

[查看完整词条](NEW/qualities.json)

核对 ParaTranz 2026-12-29 快照后，保留 4 个完整词条。这些属性的部分等级在英文中存在，中文 JSON 中却没有对应键。导出已补齐键，只有能核对来源的等级才填入中文。请按下面的等级逐一合并，**不要用空字符串覆盖上游译文**。

## 已确认可接受的两项差异

2026-12-29 确认沿用现有译文。这两项暂不修改，不恢复审校导出。

- `131797$VariableDescriptionText` 的 `QuestEnd/2` 和 `QuestEnd/102` 英文相同，末句为 “A giggling nudist capers after them.” 两级分别使用「天体主义者」和「裸体主义者」。补丁仍按语境共用「天体主义者」。
- `135190$VariableDescriptionText` 的 `Donkey/60` 和 `Donkey/160` 比 45、145 级多出 “while it's not looking”，四处均沿用「你甚至不能对它做鬼脸」。

## 需要补译的四处

| 词条与等级 | 审校要点 |
| --- | --- |
| `134356$ChangeDescriptionText/80` | “You still have a lot of time.” 与 90 级 “You have plenty of time.” 措辞有别，需单独补译。 |
| `138956$ChangeDescriptionText/50` | 归还失落爱人声音的变化提示，英文带句点，无完成标记。 |
| `138956$LevelDescriptionText/50` | 同一任务的日志状态，英文无尾句点，补译以 `[COMPLETE]` 开头。 |
| `139311$LevelDescriptionText/60` | 前往吋塔询问仪节。英文末尾没有同级变化提示的句点，保留原格式待译。100 级保留快照中的 `[完成]`。 |
