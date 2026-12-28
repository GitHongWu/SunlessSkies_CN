# 缺少等级译文

[查看完整词条](NEW/qualities.json) · [返回批次说明](../README.md)

快照里这些属性的部分等级在英文中存在，中文 JSON 中却没有对应键。导出已补齐键，只有能核对来源的等级才填入中文。请按下面的等级逐一合并，**不要用空字符串覆盖上游译文**。

## 可直接核对的两处补译

| 词条与等级 | 依据与修改 |
| --- | --- |
| `137111$ChangeDescriptionText/40` | 与 `137215$ChangeDescriptionText/40` 的英文逐字一致。复用「进行一次伟大探险，然后把它写进《天野之歌》的第四章。」核对章节为第四章。 |
| `137529$LevelDescriptionText/0` | 英文与 4 级仅相差开头的完成标记。按确认方案填入「你遗弃了全部3个死亡」，只有 4 级带 `[COMPLETE]`。 |

## 需要补译的四处

| 词条与等级 | 审校要点 |
| --- | --- |
| `134356$ChangeDescriptionText/80` | “You still have a lot of time.” 与 90 级 “You have plenty of time.” 措辞有别，需单独补译。 |
| `138956$ChangeDescriptionText/50` | 归还失落爱人声音的变化提示，英文带句点，无完成标记。 |
| `138956$LevelDescriptionText/50` | 同一任务的日志状态，英文无尾句点，补译以 `[COMPLETE]` 开头。 |
| `139311$LevelDescriptionText/60` | 前往吋塔询问仪节。英文末尾没有同级变化提示的句点，保留原格式待译。同词条 100 级已把 `[完成]` 恢复为 `[COMPLETE]`。 |

本批还有一处待译，见[等级错位中的 132302 第 60 级](../branch-mismatch/README.md)。该词条保留在原分类，避免重复导入。
