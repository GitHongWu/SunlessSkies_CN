# JSON 结构键错误

[查看完整词条](NEW/qualities.json) · [返回批次说明](../README.md)

这些键决定程序从哪个分组、哪个等级读取文字。请在 ParaTranz 的 `NEW/qualities.json` 中核对下列两个词条的内层 JSON，保留外层 `key` 和完整英文 `original`。

## 138889$VariableDescriptionText

英文分组名是 `HowAreYou`，快照译文把它改成了「你好吗」。按原键查询时，整个分组的五句中文都会失去对应位置。请把分组键恢复为 `HowAreYou`，保留 0、2、4、6、8 级现有中文。合并后核对只有一个分组，不要同时保留中英文键。

## 135355$LevelDescriptionText

英文等级描述和游戏原文都只有 1、2、3 级，译文另有 0 级「你不再受到赞助」。这条没有对应的等级原文。请只删掉等级描述中的 0 键，保留三个赞助人的译文。`135355$ChangeDescriptionText` 确实有 0 级 “You are no longer patronised.”，该字段无需改动。
