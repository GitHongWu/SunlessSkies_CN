# Epic 版安装与使用

适用于 Windows x64、Epic Games 版 Sunless Skies 2.0.7.0（Unity 2019.4.2f1 / Mono）。使用 BepInEx 5.4.23.5、XUnity.AutoTranslator 5.6.2 和 ResourceRedirector 2.1.0。

[返回仓库总览](../README.md) · [译文与审核详情](../translation-source/README.md) · [对应源码](../src/epic/README.md)

## 安装

1. 完全退出游戏。
2. 如果尚未下载补丁，打开 [GitHub Releases](https://github.com/GitHongWu/SunlessSkies_CN/releases)，在支持 Epic 的最新版本下展开 **Assets**，下载文件名含 `Epic` 的汉化补丁 ZIP 包并完整解压。
3. 打开能同时看到 `BepInEx`、`winhttp.dll` 和 `overTMP` 的文件夹，将**里面的全部内容**复制到 **`Sunless Skies.exe` 所在目录**，合并文件夹。
4. 启动游戏。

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
    ├── Translation/zh/Text/ui.txt
    └── unstripped/
        ├── Newtonsoft.Json.dll
        └── …                 # 完整保留本包内的其余运行库
```

Epic 汉化补丁包已包含全部补丁运行文件，包括修复版 `Newtonsoft.Json.dll`，安装不依赖译文来源资料或任何额外脚本。 不需要配置 API 密钥或在线翻译服务。传统 UGUI 文本使用系统的 Microsoft YaHei 字体。

已有其他 BepInEx 或汉化补丁时，先备份并检查兼容性。升级时用新版 Epic 补丁包中的文件覆盖同名补丁文件，不要覆盖游戏的 `Sunless Skies_Data/Managed/`。

## 更新提醒

主菜单「汉化说明」显示当前补丁版本。默认在每次启动游戏首次进入主菜单时，向 GitHub 查询一次本仓库的最新正式版。发现新版时，点击金色的「前往下载」即可在浏览器中打开发布页。补丁不会自动下载安装，也不会上传存档或诊断报告。

请求超时设为 5 秒。检查失败不影响本地汉化，返回主菜单不会重试。要关闭检查，首次启动后退出游戏，将游戏目录 `BepInEx/config/githongwu.sunlessskies.template-localization.cfg` 的 `[General]` 下的 `CheckForUpdates` 改为 `false`，重启游戏生效。

## 漏译报告与反馈

漏译诊断作为可选插件单独安装。退出游戏，解压 `SunlessSkies-MissingTranslations.zip` 后双击 `diagnostics.cmd`，选择安装和 Epic 游戏目录。下次启动游戏时诊断自动开启。[安装及命令行用法](../diagnostics/README.md)

开启后，插件会记录稳定显示的疑似漏译，约每 15 秒保存一次。在游戏目录的 `BepInEx/reports/MissingTranslations/` 下打开最新子目录中的 `missing-translations.md`，同目录的 `missing-translations.json` 提供详细信息。报告仅保存在本机。图片文字和短暂显示的文字可能漏记，专有名词也可能被误判。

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

游戏词表仅使用 ParaTranz 2026-12-15 快照及可核实的显示变体。未命中时保留原文，不再回退到旧仓库译文。

补丁包含 `SunlessSkies.TemplateLocalization.dll` 0.4.2，在游戏显示层展开占位符之前，用现有 ui.txt 中的完整原文模板查找译文。统一 CRLF/LF 换行差异；角色名、数值、地点 ID 等占位符必须在译文中完整保留，包括重复次数，否则跳过该模板。该入口没有词条 ID，仍按原文匹配，不修改游戏数据、事件条件或存档。

该插件在游戏计算方向与距离后转换显示结果，未知名称保留原文。0.2.2 让翻译挂钩在游戏进程内持续生效。2026-09-17，用户确认交易事件正文和动态方向已显示中文。该事件的连接词使用最新 ParaTranz 译文，不再保留本地 `，而` 覆盖。

升级时如存在旧的 `BepInEx/Translation/zh/Text/runtime-compatibility.txt`，请删除；通用插件已取代它。插件启动成功会在 BepInEx 日志写入 `Template localization ready`；遇到接口不兼容则停用自身并记录错误。可在插件生成的配置文件 `BepInEx/config/githongwu.sunlessskies.template-localization.cfg` 中设置 `Enabled = false`，重启后停用此功能。Alt+T 切回原文后新生成的模板不再提前翻译，但已经生成的文本需要重新打开界面或重启才能恢复。

日期提示包含十二个月的拆分规则，目标格式为「1905年3月19日」，正文缺少译文时保留英文。实际显示仍受文本是否命中规则影响。

## 验证状态

已实机抽查主菜单、存档列表和选项，未载入存档。离线回放发现 17 个属性分支可能恢复英文，尚未在游戏中逐一触发。0.4.1 的更新提醒已通过实机验证。

## 停用

退出游戏，将游戏目录 doorstop_config.ini 的 `[General]` 中 enabled 改为 false，再重启。卸载与来源许可见[仓库总览](../README.md)，许可证随包保存在 THIRD_PARTY_LICENSES/。
