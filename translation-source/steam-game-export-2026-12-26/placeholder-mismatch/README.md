# 控制标记与界面标签

[返回批次说明](../README.md)

本类只修改程序读取的标记及配对标签，保留原有中文和参数。请在 ParaTranz 打开与文件路径一致的版本。同一 ID 在不同版本下可能有不同的原文和等级，不要跨版本替换。

## 任务完成标记

游戏英文用 `[COMPLETE]` 标出已完成分支。当前补丁也接受 `[完成]`。为使上游数据保留原文语法，本批按确认方案改回英文标记，不改后面的中文。另有一处完全漏标。

| 文件 | 修改 |
| --- | --- |
| [NEW/qualities.json](NEW/qualities.json) | 98 处恢复英文标记。另在 `136056$LevelDescriptionText/80` 的「兰利勋爵把明光档案员当成了他失落的爱人」之前补上缺失的 `[COMPLETE]`，与原文及同组 70、90 级一致。 |
| [2.0.7.0/qualities.json](2.0.7.0/qualities.json) | 恢复 `134814$LevelDescriptionText` 的 5、6 级和 `135949$LevelDescriptionText` 的 100 级，共 3 处。 |

另有 1 处在[缺少等级译文](../missing-translation/README.md)的 `139311$LevelDescriptionText/100`，与同词条 60 级合并保存。总计替换 102 处，补回 1 处。核对时只在原文标明完成的分支开头保留一次标记。

## 界面提示的强调范围

[2.0.7.0-Addenda/ui-runtime.json](2.0.7.0-Addenda/ui-runtime.json) 的 `ui_runtime_2a76cadce995` 缺少 `[em]`，原译只有结尾的 `[/em]`。请将当前持有量写成 `[em]（你当前有{value3}）[/em]`。确认 `{value1}`、`{value2}`、`{value3}` 各出现一次，且 `[q-name]` 仍只包住 `{value2}`。

## 完成标记核对表

下表均为 `LevelDescriptionText`。除另注之外，操作均为恢复英文标记。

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
| `NEW/qualities.json` | 136056 | 80 | 补回缺失标记 |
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
| `NEW/qualities.json` | 138783 | 10 |  |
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
| `NEW/qualities.json` | 139311 | 100 | 见缺译分类 |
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
