# Sunless Skies 中文补丁

## 鸣谢

感谢 [ParaTranz《无光之空》汉化项目](https://paratranz.cn/projects/5731) 的每一位翻译和校对，也感谢所有曾为《无光之空》制作汉化的作者们。正是你们多年来的付出，让我们得以用中文探索这片天野。

## 补丁简介

Windows 版《Sunless Skies》的离线汉化，分别提供 Epic 和 Steam 补丁。译文共享，加载器及运行时插件按游戏构建分别适配。

当前以 Steam 版为主要适配与原文检查对象；Epic 补丁继续单独保留。

版本变化与尚未发布的修改见 [更新日志](CHANGELOG.md)。

## 选择版本

| 游戏版本 | 平台说明 | 运行环境 | 验证状态 |
| --- | --- | --- | --- |
| Epic 2.0.7.0 | [Epic 版安装说明](patch-epic/README.md) | x64 / Mono，Unity 2019.4.2f1 | 已通过实机游戏验证 |
| Steam 资源版本 2.0.6.454aad8，Build ID 20365930 | [Steam 版安装说明](patch-steam/README.md) | x86 / IL2CPP，Unity 2019.4.2f1 | 已通过实机游戏验证 |

> [!IMPORTANT]
> **只安装对应版本，不要混用两个补丁目录中的 DLL、配置和运行库。**

## 安装

### 1. 下载并解压补丁

1. 完全退出游戏，打开 [GitHub Releases 下载页](https://github.com/GitHongWu/SunlessSkies_CN/releases)，找到支持你所在平台的最新版本，展开该版本下方的 **Assets**（附件）。
2. **只下载一个汉化补丁 ZIP 包**。Steam 版选文件名含 `Steam` 的包，Epic 版选文件名含 `Epic` 的包。请跳过 `Source code`（源码）和 `SunlessSkies-MissingTranslations.zip`（可选漏译诊断工具）。
3. 右键点击下载的 ZIP 文件，选择「全部解压缩」。打开解压后能同时看到 `BepInEx`、`winhttp.dll` 和 `overTMP` 的文件夹，保留这个窗口，稍后从这里复制文件。

### 2. 打开游戏安装目录

| 平台 | 操作 |
| --- | --- |
| Steam | 在「库」中右键点击《Sunless Skies》→「管理」→「浏览本地文件」。 |
| Epic | 在 Epic 游戏商城启动器的「库」中找到《Sunless Skies》→ 点击「⋯」→「管理」→ 点击「卸载」旁的**文件夹图标**。 |

新窗口里应能同时看到 `Sunless Skies.exe` 和 `Sunless Skies_Data` 文件夹。如果 Windows 隐藏了扩展名，前者会显示为 `Sunless Skies`，类型为「应用程序」。**停在这一层**，不要进入 `Sunless Skies_Data`。

### 3. 复制全部补丁文件

如果装过其他汉化或 BepInEx 插件，请先备份相关文件并确认兼容性。

1. 回到第 1 步的补丁文件夹，确认能同时看到 `BepInEx`、`winhttp.dll` 和 `overTMP`。按 `Ctrl+A` 全选，再按 `Ctrl+C` 复制。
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

## 译文与审核进度

优先采用 [ParaTranz 项目 5731](https://paratranz.cn/projects/5731) 的 **2026-12-15 官方快照**，包含 31 个文件。通过格式检查的 ParaTranz 译文优先用于游戏显示，本地译文用于补足暂时缺少可用译文的原文。

| 源项目统计 | 数量 | 比例 |
| --- | ---: | ---: |
| 总词条 | 43,839 | 100% |
| 已翻译 | 43,838 | 99.998% |
| 已审核 | 23,226 | 52.98% |
| 尚未审核 | 20,613 | 47.02% |

已翻译仅表示词条有译文，不代表游戏文本全部收录或译文全部审核；当前快照还有 1 条未译。统计不会实时更新；[译文来源说明](translation-source/README.md)中的逐文件统计为旧快照，最新进度请查看 ParaTranz 项目。

## 漏译报告与反馈

漏译诊断作为可选插件单独安装。先安装对应平台的汉化补丁，退出游戏，完整解压 `SunlessSkies-MissingTranslations.zip`，双击 `diagnostics.cmd` 并选择安装。下次启动游戏时诊断自动开启。安装工具也可以卸载诊断和打开报告目录。[安装及命令行用法](diagnostics/README.md)

开启后，插件会记录稳定显示的疑似漏译，约每 15 秒保存一次。在游戏目录的 `BepInEx/reports/MissingTranslations/` 下打开最新子目录中的 `missing-translations.md`，同目录的 `missing-translations.json` 提供详细信息。报告仅保存在本机。图片文字和短暂显示的文字可能漏记，专有名词也可能被误判。

发现漏译时，请在 [GitHub 提交 Issue](https://github.com/GitHongWu/SunlessSkies_CN/issues/new)，注明 Steam 或 Epic、补丁版本和发生场景，并附截图及相关报告片段；插件异常时可附 `BepInEx/LogOutput.log`。报告可能包含玩家名称，请先检查再分享。

如需停用诊断，退出游戏后在工具中选择卸载。汉化补丁和已有报告会保留。

## 停用与卸载

退出游戏，把游戏目录 doorstop_config.ini 中 `[General]` 的 `enabled = true` 改为 `enabled = false`，重启即可停用。恢复为 true 后重启即可启用。

卸载只移除补丁新增文件，不删除游戏 EXE、游戏数据和存档。若共用 BepInEx 加载器运行其他插件，不要直接删除整个 BepInEx/。

游戏更新后出现异常时，可先停用补丁检查原版运行情况。

## 仓库目录

| 目录 | 用途 |
| --- | --- |
| [patch-epic/](patch-epic/README.md) | Epic 安装文件 |
| [patch-steam/](patch-steam/README.md) | Steam 安装文件 |
| [src/epic/](src/epic/README.md) | Epic 自有插件源码 |
| [src/steam/](src/steam/README.md) | Steam 自有插件源码 |
| [diagnostics/](diagnostics/README.md) | 独立漏译诊断安装工具和使用说明 |
| [translation-source/](translation-source/README.md) | 译文来源地址与日期、审核统计及旧版补充资料 |

## TODO

- [x] 迁移旧仓库词典
- [ ] 适配 macOS
- [ ] 合并Paratranz文件夹，移除现有补丁文件夹读取顺序逻辑
- [ ] 自动化更新译文
- [ ] 添加汉化补丁更新提醒（Steam / Epic）。每次启动游戏时仅在后台检查一次 GitHub 最新正式版。发现新版本时，在主菜单「汉化说明」中显示可点击的下载页链接。

## 来源与许可

| 内容 | 来源 |
| --- | --- |
| 汉化译文 | [ParaTranz 项目 5731](https://paratranz.cn/projects/5731)，InstantComet 与项目翻译贡献者，CC BY-NC 4.0；本仓库进行了格式转换、去重和冲突选择 |
| 旧版补充译文 | [InstantComet/SunlessSkies](https://github.com/InstantComet/SunlessSkies) 及此前本地 UI 修订；仅补充 ParaTranz 未覆盖的原文，审核状态未知 |
| 中文字体 `overTMP` | [InstantComet/SunlessSkies](https://github.com/InstantComet/SunlessSkies)，参考提交 `1f0533842efd13ccfd8dd2806b2947233f62cfcd` |
| Epic 加载器 | [BepInEx 5.4.23.5](https://github.com/BepInEx/BepInEx/releases/tag/v5.4.23.5) |
| Steam 加载器 | [BepInEx 6.0.0-be.788](https://builds.bepinex.dev/projects/bepinex_be)，IL2CPP win-x86 |
| 翻译插件 | [XUnity.AutoTranslator 5.6.2](https://github.com/bbepis/XUnity.AutoTranslator/releases/tag/v5.6.2)，配套 ResourceRedirector 2.1.0 |
| Epic Unity 完整托管库 | [Unity Libs](https://unity.bepinex.dev/)，2019.4.2 |
| Epic JSON 运行库修复 | [Newtonsoft.Json 8.0.3](https://www.nuget.org/packages/Newtonsoft.Json/8.0.3)，net45；去除强名称以匹配游戏程序集身份，程序集版本 8.0.0.0 |
| 方案参考 | [tinygrox/SunlessSeaCN](https://github.com/tinygrox/SunlessSeaCN) |

许可证见所选补丁目录中的 `THIRD_PARTY_LICENSES/` 和各上游项目。各资源权利归对应作者或权利人所有，本项目不是 Failbetter Games 或 Epic Games 官方汉化。

译文采用 [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/deed.zh)：使用、改编和分发时保留来源署名及许可链接，注明修改，不得用于商业用途。此许可仅针对 ParaTranz 译文，不替代旧版补充来源或其他组件的许可。
