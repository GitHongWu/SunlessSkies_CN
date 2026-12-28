# 分支错位

[查看完整词条](NEW/qualities.json) · [返回批次说明](../README.md)

核对时先找 `NEW/qualities.json` 中的外层词条，再对照分组、等级和对应英文。相邻分支经常只有半句话不同，请只改表中列出的位置。

## 132302$ChangeDescriptionText

快照在 60 级写了「一只云雀栖于古橡高枝……」，却少了 70 级。60 级的英文 “The sound of running water, close by.” 只提到近处的流水声。云雀和古橡树都出现在 70 级。

请把原有云雀译文移到 70 级，60 级另行补译。文件中 60 级暂用空字符串标记，不能用它覆盖上游已有内容。其余 19 个等级原样保留。

## 分支间的细节差异

下列 5 个词条的 11 个分支已按确认方案修正。核对时请保留参照等级原有的含义。

| 词条 | 分组和等级 | 问题与修改 |
| --- | --- | --- |
| `135188$VariableDescriptionText` | Lanes / 186 | “hollow-cheeked” 写成了 86 级的「脸颊微红」。186 级改为「双颊凹陷」。 |
| `137675$VariableDescriptionText` | speech_description / 1 | “only three” 只指三人。1 级改为「仅有的三位」，0 级保留「三四个」。 |
| `135189$VariableDescriptionText` | Tea / 20 | 只有 120 级提到气味。删除 20 级多出的气味描写，120 级保留。 |
| 同上 | Tea / 60、160 | 两处英文都有 “Broken glass carpets the floor.”，一处遗漏，另一处有错字。均改为「地上满是碎玻璃。」 |
| `135190$VariableDescriptionText` | Donkey / 60、160 | 补出 “while it's not looking” 的「趁它没在看」，保留 45、145 级原译。 |
| `134399$ChangeDescriptionText` | 100、200、300、400 | 四处 “special assignment” 原来都译成「任务」。补上「特殊」，其余普通任务保持不变。 |

已核对 `138988$ChangeDescriptionText` 的 200、300 级。按确认方案，Copper Companion 和 Bronze Companion 继续沿用「铜伴」，未导出该词条。
