# 任务完成标记统一方案（待审）

[返回待审目录](../README.md)

Steam 和 Epic 补丁均能将译文开头的 `[完成]` 转为原文的 `[COMPLETE]`。以下修订仅统一上游标记写法，暂缓合入。底稿为 ParaTranz 2026-12-28 快照，保留原有中文正文。

| 文件 | 完整词条 | 建议替换的标记 |
| --- | ---: | ---: |
| [NEW/qualities.json](NEW/qualities.json) | 79 | 99 |
| [2.0.7.0/qualities.json](2.0.7.0/qualities.json) | 2 | 3 |

下次审校时，按文件路径、`key` 和完整 `original` 核对最新译文。同一 ID 在不同版本下可能对应不同等级。仅在原文标明完成的分支开头将 `[完成]` 替换为 `[COMPLETE]`，保留一次标记。跳过已修正的分支，保留后续审校的正文。

`139311$LevelDescriptionText` 只审 100 级。60 级空值是[原批次的待译项](../../steam-game-export-2026-12-26/README.md)，不要用空值覆盖上游译文。2026-12-29 快照已补回 136056 第 80 级的 `[COMPLETE]`，本表的 102 处标记仍待审。

## 完成标记核对表

下表均为 `LevelDescriptionText`。所列等级仅调整开头的完成标记。

| ParaTranz 文件 | 属性 ID | 等级 | 备注 |
| --- | ---: | --- | --- |
| `2.0.7.0/qualities.json` | 134814 | 5、6 |  |
| `2.0.7.0/qualities.json` | 135949 | 100 |  |
| `NEW/qualities.json` | 132977 | 30、35 |  |
| `NEW/qualities.json` | 133050 | 3 |  |
| `NEW/qualities.json` | 133051 | 3 |  |
| `NEW/qualities.json` | 133052 | 3 |  |
| `NEW/qualities.json` | 133053 | 3 |  |
| `NEW/qualities.json` | 133054 | 3 |  |
| `NEW/qualities.json` | 133055 | 3 |  |
| `NEW/qualities.json` | 133057 | 3 |  |
| `NEW/qualities.json` | 133058 | 3 |  |
| `NEW/qualities.json` | 133059 | 3 |  |
| `NEW/qualities.json` | 133060 | 3 |  |
| `NEW/qualities.json` | 133112 | 3 |  |
| `NEW/qualities.json` | 133333 | 25 |  |
| `NEW/qualities.json` | 133356 | 70、150、60 |  |
| `NEW/qualities.json` | 133361 | 2 |  |
| `NEW/qualities.json` | 133362 | 2 |  |
| `NEW/qualities.json` | 134285 | 1300、1100 |  |
| `NEW/qualities.json` | 134287 | 30 |  |
| `NEW/qualities.json` | 134814 | 5、6 |  |
| `NEW/qualities.json` | 135223 | 50、100 |  |
| `NEW/qualities.json` | 135229 | 5 |  |
| `NEW/qualities.json` | 135427 | 0 |  |
| `NEW/qualities.json` | 135432 | 99 |  |
| `NEW/qualities.json` | 135435 | 100 |  |
| `NEW/qualities.json` | 135447 | 0 |  |
| `NEW/qualities.json` | 135568 | 40 |  |
| `NEW/qualities.json` | 135569 | 10、20 |  |
| `NEW/qualities.json` | 135570 | 10、15 |  |
| `NEW/qualities.json` | 135754 | 60 |  |
| `NEW/qualities.json` | 135932 | 20 |  |
| `NEW/qualities.json` | 135949 | 100 |  |
| `NEW/qualities.json` | 136038 | 1 |  |
| `NEW/qualities.json` | 136057 | 10 |  |
| `NEW/qualities.json` | 136062 | 10 |  |
| `NEW/qualities.json` | 136063 | 10 |  |
| `NEW/qualities.json` | 136065 | 10 |  |
| `NEW/qualities.json` | 136708 | 8 |  |
| `NEW/qualities.json` | 136827 | 10、5 |  |
| `NEW/qualities.json` | 136996 | 20 |  |
| `NEW/qualities.json` | 137014 | 3 |  |
| `NEW/qualities.json` | 137015 | 3 |  |
| `NEW/qualities.json` | 137065 | 100 |  |
| `NEW/qualities.json` | 137176 | 20、1 |  |
| `NEW/qualities.json` | 137187 | 70、80、90、55 |  |
| `NEW/qualities.json` | 137190 | 20 |  |
| `NEW/qualities.json` | 137191 | 20 |  |
| `NEW/qualities.json` | 137398 | 20 |  |
| `NEW/qualities.json` | 137400 | 10 |  |
| `NEW/qualities.json` | 137405 | 4 |  |
| `NEW/qualities.json` | 137800 | 100、110、120、140 |  |
| `NEW/qualities.json` | 138057 | 2100、2000 |  |
| `NEW/qualities.json` | 138454 | 14 |  |
| `NEW/qualities.json` | 138783 | 10 | 保留 12 月 28 日快照中的「贸易机会」等新译，只恢复完成标记 |
| `NEW/qualities.json` | 138883 | 3 |  |
| `NEW/qualities.json` | 138896 | 20 |  |
| `NEW/qualities.json` | 138929 | 30 |  |
| `NEW/qualities.json` | 138932 | 3 |  |
| `NEW/qualities.json` | 138936 | 3 |  |
| `NEW/qualities.json` | 139067 | 39、100 |  |
| `NEW/qualities.json` | 139102 | 20 |  |
| `NEW/qualities.json` | 139143 | 8 |  |
| `NEW/qualities.json` | 139276 | 7 |  |
| `NEW/qualities.json` | 139304 | 6 |  |
| `NEW/qualities.json` | 139310 | 100 |  |
| `NEW/qualities.json` | 139311 | 100 | 仅审 100 级，60 级另列待译 |
| `NEW/qualities.json` | 139323 | 2 |  |
| `NEW/qualities.json` | 139324 | 3 |  |
| `NEW/qualities.json` | 139325 | 3 |  |
| `NEW/qualities.json` | 139326 | 3 |  |
| `NEW/qualities.json` | 139336 | 3 |  |
| `NEW/qualities.json` | 139337 | 4、10 |  |
| `NEW/qualities.json` | 139453 | 20 |  |
| `NEW/qualities.json` | 139463 | 10、20 |  |
| `NEW/qualities.json` | 139501 | 20 |  |
| `NEW/qualities.json` | 139857 | 0 |  |
| `NEW/qualities.json` | 140254 | 20 |  |
| `NEW/qualities.json` | 140597 | 50 |  |
| `NEW/qualities.json` | 140601 | 20 |  |
| `NEW/qualities.json` | 140602 | 20 |  |
