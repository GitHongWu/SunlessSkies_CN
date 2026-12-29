# 译文来源与审核进度

[返回仓库总览](../README.md) · [ParaTranz 项目 5731](https://paratranz.cn/projects/5731) · [官方导出](https://paratranz.cn/projects/5731/artifact)

本页统计对应 **2026-12-29** 快照，已与[导入基线](../.github/paratranz/baseline.json)核对。0.4.2 正式版使用此快照。各版本实际使用的快照见[更新日志](../CHANGELOG.md)。

玩家只需安装对应平台的汉化包。本目录保存译文来源、导出和审校资料，无需复制到游戏目录。译文由 InstantComet 和 ParaTranz 项目贡献者提供，按 [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/deed.zh) 使用。本仓库对译文进行格式转换、去重、冲突处理和显示适配。

## 译文选用规则

- [同步脚本](../.github/paratranz/translations.py) 按文件、`key` 和完整 `original` 识别词条。同键不同原文分别保留。导入时核对换行、占位符、标签及嵌套 JSON 分支，按游戏格式处理按键和区域跳转指令。
- 多个来源给出同一查找键时，非空译文依次优先取自 `2.0.7.0/`、`NEW/`、其他目录（含 `2.0.7.0-Addenda/`）。最高优先级仍有不同译法时，自动导入跳过该映射，保留现值供复核。
- `Text/ui.txt` 保存通用译文、事件专属正文和预览等。`Text/display-compatibility.txt` 保存平台显示适配。两版分别检查可从快照核实的[显示变体](../.github/paratranz/derived.py)，例如复数名称、机车名和日期。
- 属性分支优先查 `qvd-context.txt` 中的上下文及原文，再查 `qvd-branches.txt` 和主词表中的独立句子。12 月 29 日两版各保留 5 条临时补译，覆盖 4 处缺译和同文多译的 2 个等级。同步时逐条核对对应语境，译文冲突或不符合替换条件时继续保留补译。
- `Legacy-UI-8eb2eda.zip` 仅供追溯，内含本仓库提交 `8eb2eda3a6a34e61a75c957968643826d0411da6` 的旧 `ui.txt`，源自 [InstantComet/SunlessSkies](https://github.com/InstantComet/SunlessSkies) 提交 `1f0533842efd13ccfd8dd2806b2947233f62cfcd` 及后续本地修订。主分支已移除该词典回退。

## 导出和审校记录

[12 月 26 日修正批次](steam-game-export-2026-12-26/README.md) 已按 12 月 29 日快照复核，保留 4 个完整属性词条，各有一个等级待译。131797 和 135190 的现有译文已确认可接受，本批次不再列为待修项。[12 月 27 日待审目录](derived-review-2026-12-27/README.md) 保留衍生译文核对记录，另存 39 条区域跳转指令和 [81 个词条的 102 处完成标记修订](derived-review-2026-12-27/placeholder-mismatch/README.md)，留待下次审校。

旧批次中的空译文、修正建议和文件名反映导出当时的状态。查到相同键和原文只能说明快照已收录该原文。合并前还需核对文件路径、分组、等级和最新译文，避免用旧文件覆盖后续审校。

## 逐文件审核进度

按 `utf8/` 下的外层词条统计，阶段 5 和 9 计为已审核。共 43,838 条，43,837 条有译文，23,309 条已审核，20,529 条尚未审核。唯一空译文的原文为零宽空格（`U+200B`）。本地补译和运行时变体不计入进度。

| 文件 | 总词条 | 已审核 | 审核进度 |
| --- | ---: | ---: | ---: |
| `2.0.7.0-Addenda/ui-code-steam-2.0.6.454aad8.json` | 36 | 36 | 100.00% |
| `2.0.7.0-Addenda/ui-runtime.json` | 397 | 233 | 58.69% |
| `2.0.7.0-Addenda/z_shipnames.json` | 63 | 63 | 100.00% |
| `2.0.7.0/bargains.json` | 6 | 6 | 100.00% |
| `2.0.7.0/domiciles.json` | 2 | 2 | 100.00% |
| `2.0.7.0/events.json` | 1,752 | 1,752 | 100.00% |
| `2.0.7.0/landmarks.json` | 409 | 409 | 100.00% |
| `2.0.7.0/loadingHints.json` | 7 | 7 | 100.00% |
| `2.0.7.0/logEntries.json` | 574 | 574 | 100.00% |
| `2.0.7.0/personas.json` | 4 | 4 | 100.00% |
| `2.0.7.0/prospects.json` | 2 | 2 | 100.00% |
| `2.0.7.0/qualities.json` | 124 | 124 | 100.00% |
| `2.0.7.0/ui-map-tooltip-steam-2.0.6.454aad8.json` | 7 | 7 | 100.00% |
| `2.0.7.0/ui-runtime.json` | 126 | 126 | 100.00% |
| `2.0.7.0/ui.json` | 726 | 726 | 100.00% |
| `NEW/areas.json` | 240 | 240 | 100.00% |
| `NEW/bargains.json` | 491 | 395 | 80.45% |
| `NEW/events.json` | 30,390 | 14,566 | 47.93% |
| `NEW/exchanges.json` | 233 | 230 | 98.71% |
| `NEW/landmarks.json` | 54 | 54 | 100.00% |
| `NEW/loadingHints.json` | 38 | 38 | 100.00% |
| `NEW/logEntries.json` | 499 | 499 | 100.00% |
| `NEW/prospects.json` | 494 | 494 | 100.00% |
| `NEW/qualities.json` | 5,816 | 1,491 | 25.64% |
| `NEW/settings.json` | 47 | 47 | 100.00% |
| `NEW/ui-code-steam-2.0.6.454aad8.json` | 68 | 1 | 1.47% |
| `NEW/ui-code-templates-steam-2.0.6.454aad8.json` | 50 | 0 | 0.00% |
| `NEW/ui.json` | 564 | 564 | 100.00% |
| `NEW/z_logbook.json` | 10 | 10 | 100.00% |
| `NEW/z_shipnames.json` | 607 | 607 | 100.00% |
| `手动录入缺失词条.json` | 2 | 2 | 100.00% |
| **合计** | **43,838** | **23,309** | **53.17%** |
