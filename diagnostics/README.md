# 《无光之空》漏译诊断

适用于已安装 **0.3.11 或更新汉化补丁**的 Windows Steam 和 Epic 版。诊断读取当前安装的汉化词表，将稳定显示的疑似漏译写入本地报告。

## 安装和卸载

1. 完全退出游戏，将 `SunlessSkies-MissingTranslations.zip` 完整解压到任意文件夹。
2. 双击 `diagnostics.cmd` 并选择**安装漏译诊断**。工具会查找 Steam 和 Epic 的游戏目录，也可手动选择 `Sunless Skies.exe` 所在目录。
3. 启动游戏。插件安装后默认开启，无需改配置。

如果曾在旧版汉化补丁（含 0.3.11）手动开启过内置诊断，使用任一安装方式后，都需要先将游戏目录中 `BepInEx/config/githongwu.sunlessskies.template-localization.cfg` 的 `RecordSuspectedMissingTranslations` 改为 `false`，再启动游戏。旧诊断仍在运行时，独立插件会跳过启动，避免重复记录。

需要停用时，退出游戏后重新打开工具并选择**卸载漏译诊断**。卸载只移除独立插件 DLL，保留汉化补丁、配置和已有报告。

## 手动安装和卸载

完全退出游戏并解压 `SunlessSkies-MissingTranslations.zip`。从压缩包复制对应平台的 DLL，放到该平台的游戏目录中。下表中的目标路径相对于 `Sunless Skies.exe` 所在目录，目标文件夹不存在时请先新建。

| 平台 | 压缩包中的 DLL | 游戏目录中的目标路径 |
| --- | --- | --- |
| Steam | `plugins/steam/SunlessSkies.MissingTranslations.Steam.dll` | `BepInEx/plugins/SunlessSkies.MissingTranslations/SunlessSkies.MissingTranslations.Steam.dll` |
| Epic | `plugins/epic/SunlessSkies.MissingTranslations.dll` | `BepInEx/plugins/SunlessSkies.MissingTranslations/SunlessSkies.MissingTranslations.dll` |

下次启动游戏时，独立诊断默认开启。要手动卸载，退出游戏并删除上表中该平台目标路径的 DLL。汉化补丁、配置和已有报告会保留。

## 命令行

```powershell
.\diagnostics.cmd install --steam
.\diagnostics.cmd install --epic
.\diagnostics.cmd install --epic --game-dir "D:\Games\SunlessSkies"
.\diagnostics.cmd open-reports --steam
.\diagnostics.cmd uninstall --epic
```

有多个匹配安装时，可用 `--steam` 或 `--epic` 指定平台。单独使用 `--game-dir` 时，工具会从所选目录识别游戏平台。

## 查看和反馈

工具的**打开报告目录**可定位到游戏里的 `BepInEx/reports/MissingTranslations/`。打开最新子目录中的 `missing-translations.md` 查看报告。同目录的 JSON 包含更多记录。出现疑似漏译时，报告约每 15 秒更新一次。

图片中的文字和闪过的文字可能漏记，专有名词也可能被误判。反馈时注明游戏平台、补丁版本和出现的场景，并附截图或相关报告片段。报告可能包含玩家名称，请先检查再分享。[提交 GitHub Issue](https://github.com/GitHongWu/SunlessSkies_CN/issues/new)
