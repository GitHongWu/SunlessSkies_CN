# Sunless Skies 中文补丁

## 鸣谢

感谢 [ParaTranz《无光之空》汉化项目](https://paratranz.cn/projects/5731) 的每一位翻译和校对，也感谢所有曾为《无光之空》制作汉化的作者们。正是你们多年来的付出，让我们得以用中文探索这片天野。

## 补丁简介

Windows 版《Sunless Skies》的离线汉化，分别提供 Epic 和 Steam 补丁。译文共享，加载器及运行时插件按游戏构建分别适配。

当前以 Steam 版为主要适配与原文检查对象；Epic 补丁继续单独保留。

版本变化与尚未发布的修改见 [更新日志](CHANGELOG.md)。

## 选择版本

[**汉化补丁最新正式版**](https://github.com/GitHongWu/SunlessSkies_CN/releases/latest)

下表的验证记录仅适用于对应的正式版安装包。安装后可在主菜单「汉化说明」中确认补丁版本。

| 直接下载 | 适用游戏版本 | 运行环境 | 验证状态 |
| --- | --- | --- | --- |
| [下载 Steam 版（ZIP）](https://github.com/GitHongWu/SunlessSkies_CN/releases/download/0.4.2/SunlessSkies-Steam-CN-0.4.2.zip) | 2.0.6.454aad8（Build ID 20365930） · [Steam 安装说明](patch-steam/README.md) | x86 / IL2CPP，Unity 2019.4.2f1 | 已通过离线回归，安装包已核对 |
| [下载 Epic 版（ZIP）](https://github.com/GitHongWu/SunlessSkies_CN/releases/download/0.4.2/SunlessSkies-Epic-CN-0.4.2.zip) | 2.0.7.0 · [Epic 安装说明](patch-epic/README.md) | x64 / Mono，Unity 2019.4.2f1 | 已通过离线回归，安装包已核对 |

**可选下载** · [独立漏译诊断工具（ZIP）](https://github.com/GitHongWu/SunlessSkies_CN/releases/download/0.4.0/SunlessSkies-MissingTranslations.zip) 随 0.4.0 单独发布，压缩包内含 Steam 和 Epic 各自的插件。仅在需要记录疑似漏译时，按[诊断安装步骤](#漏译报告与反馈)单独安装。

> [!IMPORTANT]
> **只安装与你的游戏平台对应的一个汉化包。** 两版的 DLL、配置和运行库不能混用。无需下载 GitHub 自动生成的 `Source code`（源码）。

## 安装步骤

### 1. 下载并解压补丁

1. 完全退出游戏，从[上表](#选择版本)下载 Steam 或 Epic 版汉化补丁。
2. 右键点击下载的 ZIP 文件，选择「全部解压缩」。打开解压后能同时看到 `BepInEx`、`winhttp.dll` 和 `overTMP` 的文件夹，保留这个窗口，稍后从这里复制文件。

### 2. 打开游戏安装目录

| 平台 | 操作 |
| --- | --- |
| Steam | 在「库」中右键点击《Sunless Skies》→「管理」→「浏览本地文件」。 |
| Epic | 在 Epic 游戏商城启动器的「库」中找到《Sunless Skies》→ 点击「⋯」→「管理」→ 点击「卸载」旁的**文件夹图标**。 |

新窗口里应能同时看到 `Sunless Skies.exe` 和 `Sunless Skies_Data` 文件夹。如果 Windows 隐藏了扩展名，前者会显示为 `Sunless Skies`，类型为「应用程序」。**停在这一层**，不要进入 `Sunless Skies_Data`。

### 3. 复制全部补丁文件

如果装过其他汉化或 BepInEx 插件，请先备份相关文件并确认兼容性。

1. 回到第 1 步打开的补丁文件夹，按 `Ctrl+A` 全选里面的所有文件和文件夹，再按 `Ctrl+C` 复制。请勿只复制 `BepInEx`，也不要复制最外层的解压文件夹。
2. 切换到第 2 步打开的游戏安装目录，按 `Ctrl+V` 粘贴。更新本补丁的同平台旧版本时，选择合并文件夹并替换同名补丁文件。
3. 检查 `winhttp.dll` 和 `Sunless Skies.exe` 是否**在同一层**。如果还要打开一层补丁文件夹才能看到 `winhttp.dll`，请把里面的全部内容复制到 `Sunless Skies.exe` 所在目录。

```text
游戏安装目录/                 （仅列出关键文件）
├── Sunless Skies.exe
├── Sunless Skies_Data/
├── winhttp.dll
├── doorstop_config.ini
├── overTMP
├── dotnet/                  （仅 Steam 版）
└── BepInEx/
    ├── plugins/
    ├── Translation/
    └── unstripped/          （仅 Epic 版）
```

### 4. 启动游戏并确认汉化生效

从 Steam 或 Epic 正常启动游戏。首次启动可能弹出控制台窗口，请等待主菜单出现。Steam 版首次启动还要生成运行文件，可能需要联网下载 Unity 基础库。两版均使用本地译文，无需配置翻译服务或 API 密钥。

在主菜单看到中文标题和「汉化说明」，说明补丁已加载。如果主菜单仍是英文，请先对照第 3 步检查文件位置，再确认游戏目录中 `doorstop_config.ini` 的 `[General]` 下为 `enabled = true`。如果仍未生效，请按下方的[反馈说明](#漏译报告与反馈)提供平台信息和 `BepInEx/LogOutput.log`（如有）。

## 更新提醒（从 0.4.1 起）

主菜单「汉化说明」显示当前补丁版本。每次启动游戏首次进入主菜单时，补丁默认在后台查询一次 GitHub 最新正式版。发现新版后，点击金色的「前往下载」即可在浏览器中打开对应的发布页。补丁不会自动下载安装，也不会上传存档或诊断报告。检查失败不影响本地汉化，返回主菜单不会重试。

要关闭检查，首次启动后退出游戏，打开游戏目录中的 `BepInEx/config/githongwu.sunlessskies.template-localization.cfg`，在 `[General]` 下设置 `CheckForUpdates = false`，重启游戏生效。

## 译文与审核进度

本分支使用 [ParaTranz 项目 5731](https://paratranz.cn/projects/5731) 的 **2026-12-29 官方快照**，包含 31 个文件。下表只统计上游词条，阶段 5 和 9 计入已审核。

| 源项目统计 | 数量 | 比例 |
| --- | ---: | ---: |
| 总词条 | 43,838 | 100% |
| 已翻译 | 43,837 | 99.998% |
| 已审核 | 23,309 | 53.17% |
| 尚未审核 | 20,529 | 46.83% |

快照中唯一的空译文对应零宽空格。一个词条可能包含多个等级或分支，外层已有译文仍可能有分支缺译。详见[逐文件统计和译文选用规则](translation-source/README.md)。

0.4.2 正式版使用上述快照，已移除旧词典回退，验证范围见[更新日志](CHANGELOG.md)。两版保留有快照依据的显示变体、自制中文图片和界面适配。少数属性分支暂用本地补译，待对应语境有唯一可用的上游译文后随补丁更新替换。这些补译不计入上表。

[GitHub Actions](.github/workflows/paratranz.yml) 每周检查一次译文变化。人工批准后，工作流会复核快照、导入通过检查的变化，并在有可发布更新时生成两版安装包和正式版。玩家需自行下载安装。线上进度见 [ParaTranz](https://paratranz.cn/projects/5731)。

## 漏译报告与反馈

### 安装独立漏译诊断工具（可选）

1. 先安装对应平台的汉化补丁，确认汉化生效后完全退出游戏。
2. 从[下载区](#选择版本)下载独立漏译诊断工具，将 `SunlessSkies-MissingTranslations.zip` 完整解压到单独的文件夹。保留 `diagnostics.cmd`、`diagnostics.ps1` 和 `plugins` 的相对位置。
3. 双击 `diagnostics.cmd`，输入 `1` 选择「安装漏译诊断」，按回车，再输入游戏目录对应的编号。若列表中没有你的游戏，输入 `M`，按提示填写 `Sunless Skies.exe` 所在文件夹的路径。
4. 如果仍在使用 0.3.11 且启用了内置诊断，请先关闭它。重启游戏，在 `BepInEx/LogOutput.log` 中搜索 `Missing translation monitor ready` 确认加载。Steam 版曾遇到依赖冲突，排查方法见[诊断工具说明](diagnostics/README.md)。

### 查看报告与反馈

生成报告后，双击 `diagnostics.cmd`，输入 `3` 选择「打开报告目录」，再选择对应的游戏目录。

开启后，插件会记录稳定显示的疑似漏译，约每 15 秒保存一次。在游戏目录的 `BepInEx/reports/MissingTranslations/` 下，按日志中记录的子目录打开 `missing-translations.md`，同目录的 `missing-translations.json` 提供详细信息。报告仅保存在本机。图片文字和短暂显示的文字可能漏记，专有名词也可能被误判。

发现漏译时，请在 [GitHub 提交 Issue](https://github.com/GitHongWu/SunlessSkies_CN/issues/new)，注明 Steam 或 Epic、补丁版本和发生场景，并附截图及相关报告片段；插件异常时可附 `BepInEx/LogOutput.log`。报告可能包含玩家名称，请先检查再分享。

如需卸载诊断，退出游戏后双击 `diagnostics.cmd`，输入 `2` 选择「卸载漏译诊断」，再选择对应的游戏目录。汉化补丁、配置和已有报告会保留。

## 停用与卸载

退出游戏，打开游戏目录中的 `doorstop_config.ini`，把 `[General]` 下的 `enabled = true` 改为 `enabled = false`，重启即可停用。此开关会同时停用该加载器启动的其他插件。恢复为 `true` 后重启即可启用。

卸载只移除补丁新增文件，不删除游戏 EXE、游戏数据和存档。若共用 BepInEx 加载器运行其他插件，不要直接删除整个 `BepInEx/`。

游戏更新后出现异常时，可先停用补丁检查原版运行情况。

## 仓库目录

| 目录 | 用途 |
| --- | --- |
| [patch-epic/](patch-epic/README.md) | Epic 安装文件 |
| [patch-steam/](patch-steam/README.md) | Steam 安装文件 |
| [src/epic/](src/epic/README.md) | Epic 自有插件源码 |
| [src/steam/](src/steam/README.md) | Steam 自有插件源码 |
| [src/shared/](src/shared/) | 两版共享的显示适配、图片和更新检查 |
| [src/diagnostics/](src/diagnostics/) | 可选漏译诊断插件源码 |
| [.github/paratranz/](.github/paratranz/) | 快照比对、译文导入、审校与发布脚本 |
| [diagnostics/](diagnostics/README.md) | 诊断安装脚本和说明，插件 DLL 见独立 ZIP |
| [translation-source/](translation-source/README.md) | 译文来源、审核统计、历史导出与审校记录 |

## 维护进度

- [x] 移除旧仓库词典回退，按属性分支管理临时补译
- [ ] 适配 macOS
- [ ] 合并 ParaTranz 文件分组，移除按目录选择译文的优先级
- [x] 每周检查 ParaTranz 变化，审批后自动更新和发布
- [x] 添加汉化补丁更新提醒（Steam / Epic，0.4.1 起）

## 来源与许可

| 内容 | 来源 |
| --- | --- |
| 汉化译文 | [ParaTranz 项目 5731](https://paratranz.cn/projects/5731)，InstantComet 与项目翻译贡献者，CC BY-NC 4.0；本仓库进行了格式转换、去重和冲突选择 |
| 历史资料 | [InstantComet/SunlessSkies](https://github.com/InstantComet/SunlessSkies) 及此前本地 UI 修订仅供追溯，保存在 `translation-source/`，不作为游戏译文回退来源 |
| 中文字体 `overTMP` | [InstantComet/SunlessSkies](https://github.com/InstantComet/SunlessSkies)，参考提交 `1f0533842efd13ccfd8dd2806b2947233f62cfcd` |
| Epic 加载器 | [BepInEx 5.4.23.5](https://github.com/BepInEx/BepInEx/releases/tag/v5.4.23.5) |
| Steam 加载器 | [BepInEx 6.0.0-be.788](https://builds.bepinex.dev/projects/bepinex_be)，IL2CPP win-x86 |
| 翻译插件 | [XUnity.AutoTranslator 5.6.2](https://github.com/bbepis/XUnity.AutoTranslator/releases/tag/v5.6.2)，配套 ResourceRedirector 2.1.0 |
| Epic Unity 完整托管库 | [Unity Libs](https://unity.bepinex.dev/)，2019.4.2 |
| Epic JSON 运行库修复 | [Newtonsoft.Json 8.0.3](https://www.nuget.org/packages/Newtonsoft.Json/8.0.3)，net45；去除强名称以匹配游戏程序集身份，程序集版本 8.0.0.0 |
| 方案参考 | [tinygrox/SunlessSeaCN](https://github.com/tinygrox/SunlessSeaCN) |

许可证见所选补丁目录中的 `THIRD_PARTY_LICENSES/` 和各上游项目。各资源权利归对应作者或权利人所有，本项目为非官方汉化。

译文采用 [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/deed.zh)：使用、改编和分发时保留来源署名及许可链接，注明修改，不得用于商业用途。此许可仅针对 ParaTranz 译文，不替代旧版补充来源或其他组件的许可。
