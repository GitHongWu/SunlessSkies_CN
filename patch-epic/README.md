# Epic 版安装与使用

适用于 Windows x64、Epic Games 版 Sunless Skies 2.0.7.0（Unity 2019.4.2f1 / Mono）。使用 BepInEx 5.4.23.5、XUnity.AutoTranslator 5.6.2 和 ResourceRedirector 2.1.0。

[仓库总览](https://github.com/GitHongWu/SunlessSkies_CN) · [译文来源与审核进度](https://github.com/GitHongWu/SunlessSkies_CN/blob/main/translation-source/README.md) · [主分支源码](https://github.com/GitHongWu/SunlessSkies_CN/blob/main/src/epic/README.md)

## 安装

1. 完全退出游戏。如果装过其他汉化或 BepInEx 插件，请先备份并检查兼容性。
2. 如果尚未下载补丁，打开 [GitHub Releases](https://github.com/GitHongWu/SunlessSkies_CN/releases)，在最新正式版下展开 **Assets**，下载文件名含 `Epic` 的汉化补丁 ZIP 包并完整解压。
3. 打开能同时看到 `BepInEx`、`winhttp.dll` 和 `overTMP` 的文件夹，将**里面的全部内容**复制到 **`Sunless Skies.exe` 所在目录**，合并文件夹。升级同平台补丁时替换同名补丁文件。
4. 从 Epic 启动游戏。

不要只复制 `BepInEx/`，也不要把解压后的外层文件夹整个放进游戏目录。安装后应为：

```text
游戏目录/
├── Sunless Skies.exe          # 游戏原有文件
├── winhttp.dll
├── doorstop_config.ini
├── .doorstop_version
├── overTMP
├── THIRD_PARTY_LICENSES/
└── BepInEx/
    ├── core/
    ├── plugins/
    ├── config/AutoTranslatorConfig.ini
    ├── Translation/zh/
    │   ├── Text/              # 包含 ui.txt 和 display-compatibility.txt
    │   ├── qvd-branches.txt
    │   ├── qvd-context.txt
    │   └── missing-translation-index.tsv
    └── unstripped/
        ├── Newtonsoft.Json.dll
        └── …                 # 完整保留本包内的其余运行库
```

Epic 汉化补丁包已包含全部补丁运行文件，包括修复版 `Newtonsoft.Json.dll`，安装不依赖译文来源资料或任何额外脚本。不需要配置 API 密钥或在线翻译服务。传统 UGUI 文本使用系统的 Microsoft YaHei 字体。

请勿覆盖游戏的 `Sunless Skies_Data/Managed/`。

主菜单出现中文标题和「汉化说明」即表示补丁已加载。随包的 `README (AutoTranslator).md` 是 XUnity 通用文档，安装本补丁无需另装翻译插件或启用在线服务。

## 更新提醒

主菜单「汉化说明」显示当前补丁版本。默认在每次启动游戏首次进入主菜单时，向 GitHub 查询一次本仓库的最新正式版。发现新版时，点击金色的「前往下载」即可在浏览器中打开发布页。补丁不会自动下载安装，也不会上传存档或诊断报告。

请求超时设为 5 秒。检查失败不影响本地汉化，返回主菜单不会重试。要关闭检查，首次启动后退出游戏，将游戏目录 `BepInEx/config/githongwu.sunlessskies.template-localization.cfg` 的 `[General]` 下的 `CheckForUpdates` 改为 `false`，重启游戏生效。

## 漏译报告与反馈

漏译诊断需要单独安装。退出游戏，完整解压 [SunlessSkies-MissingTranslations.zip](https://github.com/GitHongWu/SunlessSkies_CN/releases/download/0.4.0/SunlessSkies-MissingTranslations.zip) 后双击 `diagnostics.cmd`，选择安装和 Epic 游戏目录。重启后，在 `BepInEx/LogOutput.log` 中搜索 `Missing translation monitor ready` 确认诊断已加载。[安装及命令行用法](https://github.com/GitHongWu/SunlessSkies_CN/blob/main/diagnostics/README.md)

开启后，插件会记录稳定显示的疑似漏译，约每 15 秒保存一次。在游戏目录的 `BepInEx/reports/MissingTranslations/` 下，按日志中记录的子目录打开 `missing-translations.md`，同目录的 `missing-translations.json` 提供详细信息。报告仅保存在本机。图片文字和短暂显示的文字可能漏记，专有名词也可能被误判。

发现漏译时，请在 [GitHub 提交 Issue](https://github.com/GitHongWu/SunlessSkies_CN/issues/new)，注明 Epic 版、补丁版本和发生场景，并附截图及相关报告片段；插件异常时可附 `BepInEx/LogOutput.log`。报告可能包含玩家名称，请先检查再分享。

如需停用诊断，退出游戏后在工具中选择卸载。汉化补丁和已有报告会保留。

## 常见问题

| 现象 | 检查方法 |
| --- | --- |
| 完全没有中文 | 确认 `winhttp.dll` 与游戏 EXE 同层，并检查 `BepInEx/LogOutput.log` 是否生成 |
| 中文显示方块 | 完整复制 `overTMP` 和 `BepInEx/unstripped/`，然后重启游戏 |
| 按钮或 R 键交互异常 | 保持配置中 `TextGetterCompatibilityMode=True` |
| 进港后明显缓慢或 JObject / VTable 报错 | 确认 `BepInEx/unstripped/Newtonsoft.Json.dll` 来自本包，并完全重启；不要用插件 `FullNET/` 内的同名文件替代 |
| 部分仍是英文 | 可能缺少对应译文，或属于图片文字和 Epic 叠加层 |

反馈时附上游戏版本、发生场景及 `BepInEx/LogOutput.log`。游戏更新后如出现异常，先停用补丁确认原版可运行。

## 运行时文本适配

游戏词表来自 ParaTranz 及可核实的显示变体，含十二个月的日期适配。随包快照日期见 `BepInEx/Translation/zh/missing-translation-index.tsv` 首行。少数属性分支暂用本地补译。优先按上下文匹配，再查通用分支和独立句子。均未命中时保留原文。

补丁包含 `SunlessSkies.TemplateLocalization.dll` 0.4.2，在游戏显示层展开占位符之前，用 `ui.txt` 中的完整原文模板查找译文。统一 CRLF/LF 换行差异；角色名、数值、地点 ID 等占位符必须在译文中完整保留，包括重复次数，否则跳过该模板。通用模板按原文匹配。事件正文在显示时优先匹配事件 ID 和完整英文原文，未命中时沿用通用词表。独立预览译文优先于正文生成的摘要。插件不修改游戏数据、事件条件或存档。

游戏计算方向与距离后，插件再转换显示结果，未知名称保留原文。

升级时如存在旧的 `BepInEx/Translation/zh/Text/runtime-compatibility.txt`，请删除；通用插件已取代它。插件启动成功会在 BepInEx 日志写入 `Template localization ready`。部分界面功能独立加载，出现异常请检查对应的错误日志。可在插件生成的配置文件 `BepInEx/config/githongwu.sunlessskies.template-localization.cfg` 中设置 `Enabled = false`，重启后停用此功能。Alt+T 切回原文后新生成的模板不再提前翻译，但已经生成的文本需要重新打开界面或重启才能恢复。

日期提示包含十二个月的拆分规则，目标格式为「1905年3月19日」，正文缺少译文时保留英文。实际显示仍受文本是否命中规则影响。

交互提示优先使用整条译文，缺失时尝试翻译动作名称。教程会读取当前键鼠或手柄绑定，图标与改键不符或空位不足时显示键名。

## 验证状态

0.4.1 的更新提醒已通过实机验证。此前实机抽查过主菜单、存档列表和选项，该轮未载入存档。

2026-12-29 的两版离线回归覆盖事件、属性、交互提示和库存符印。11 个属性分支位置已改用上游译文，余下 6 个位置沿用 5 条临时补译。此次译文更新尚未在游戏中逐一验证。

## 停用

退出游戏，把游戏目录中 `doorstop_config.ini` 的 `[General]` 下的 `enabled = true` 改为 `enabled = false`。重启后补丁和共用该加载器的其他插件都会停用，存档不受影响。

许可证随包保存在 `THIRD_PARTY_LICENSES/`。来源与卸载方法见[仓库总览](https://github.com/GitHongWu/SunlessSkies_CN)。本补丁为非官方汉化。
