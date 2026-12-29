# Sunless Skies Steam 中文补丁

适用于 Steam Windows **x86 / IL2CPP** 构建：Build ID **20365930**，游戏资源版本 **2.0.6.454aad8**，Unity **2019.4.2f1**。请勿混用 Epic 版加载器或 DLL。

[仓库总览](https://github.com/GitHongWu/SunlessSkies_CN) · [译文来源与审核进度](https://github.com/GitHongWu/SunlessSkies_CN/blob/main/translation-source/README.md) · [主分支源码](https://github.com/GitHongWu/SunlessSkies_CN/blob/main/src/steam/README.md)

## 安装

1. 完全退出游戏。如果装过其他汉化或 BepInEx 插件，请先备份并检查兼容性。
2. 如果尚未下载补丁，打开 [GitHub Releases](https://github.com/GitHongWu/SunlessSkies_CN/releases)，在最新正式版下展开 **Assets**，下载文件名含 `Steam` 的汉化补丁 ZIP 包并完整解压。
3. 打开能同时看到 `BepInEx`、`winhttp.dll` 和 `overTMP` 的文件夹，将**里面的全部内容**复制到 **`Sunless Skies.exe` 所在目录**，合并文件夹。升级同平台补丁时替换同名补丁文件。
4. 从 Steam 启动游戏。首次启动会生成 IL2CPP 互操作程序集，耗时较长，并可能从 unity.bepinex.dev 下载 Unity 基础库。翻译本身使用本地译文，不调用在线翻译服务。

游戏目录可在 Steam → 管理 → 浏览本地文件中打开。安装后的 `winhttp.dll`、`doorstop_config.ini`、`dotnet/`、`BepInEx/` 和 `overTMP` 均与游戏 EXE 同层。

主菜单出现中文标题和「汉化说明」即表示补丁已加载。随包的 `README (AutoTranslator).md` 是 XUnity 通用文档，安装本补丁无需另装翻译插件或启用在线服务。

## 更新提醒

主菜单「汉化说明」显示当前补丁版本。默认在每次启动游戏首次进入主菜单时，向 GitHub 查询一次本仓库的最新正式版。发现新版时，点击金色的「前往下载」即可在浏览器中打开发布页。补丁不会自动下载安装，也不会上传存档或诊断报告。

请求超时设为 5 秒。检查失败不影响本地汉化，返回主菜单不会重试。要关闭检查，首次启动后退出游戏，将游戏目录 `BepInEx/config/githongwu.sunlessskies.template-localization.cfg` 的 `[General]` 下的 `CheckForUpdates` 改为 `false`，重启游戏生效。

## 漏译报告与反馈

漏译诊断需要单独安装。退出游戏，完整解压 [SunlessSkies-MissingTranslations.zip](https://github.com/GitHongWu/SunlessSkies_CN/releases/download/0.4.0/SunlessSkies-MissingTranslations.zip) 后双击 `diagnostics.cmd`，选择安装和 Steam 游戏目录。重启后，在 `BepInEx/LogOutput.log` 中搜索 `Missing translation monitor ready` 确认诊断已加载。[安装及命令行用法](https://github.com/GitHongWu/SunlessSkies_CN/blob/main/diagnostics/README.md)

开启后，插件会记录稳定显示的疑似漏译，约每 15 秒保存一次。在游戏目录的 `BepInEx/reports/MissingTranslations/` 下，按日志中记录的子目录打开 `missing-translations.md`，同目录的 `missing-translations.json` 提供详细信息。报告仅保存在本机。图片文字和短暂显示的文字可能漏记，专有名词也可能被误判。

发现漏译时，请在 [GitHub 提交 Issue](https://github.com/GitHongWu/SunlessSkies_CN/issues/new)，注明 Steam 版、补丁版本和发生场景，并附截图及相关报告片段；插件异常时可附 `BepInEx/LogOutput.log`。报告可能包含玩家名称，请先检查再分享。

如需停用诊断，退出游戏后在工具中选择卸载。汉化补丁和已有报告会保留。

## 内容

- BepInEx 6.0.0-be.788，Unity.IL2CPP win-x86；官方构建提交 5b766a3。
- XUnity.AutoTranslator 5.6.2 IL2CPP、ResourceRedirector 2.1.0。
- 游戏词表来自 ParaTranz 及可核实的显示变体，含十二个月的日期适配。随包快照日期见 `BepInEx/Translation/zh/missing-translation-index.tsv` 首行。少数属性分支暂用本地补译。优先按上下文匹配，再查通用分支和独立句子。均未命中时保留原文。
- 中文 TMP 字体 overTMP，UGUI 使用 Microsoft YaHei。
- Steam 专用 TemplateLocalization 0.4.2，用于占位符展开前匹配模板，以及动态方向显示。事件正文在显示时优先匹配事件 ID 和完整英文原文，未命中时沿用通用词表。独立预览译文优先于正文生成的摘要。

本版不使用 Epic 的 `unstripped/`、Mono 加载器和 Newtonsoft.Json 游戏运行库修复。XUnity 的 IL2CPP 版本不支持 TextGetterCompatibilityMode，因此配置为 False。

交互提示优先使用整条译文，缺失时尝试翻译动作名称。教程会读取当前键鼠或手柄绑定，图标与改键不符或空位不足时显示键名。

## 验证状态

0.4.1 的更新提醒已通过实机验证。此前实机抽查过主菜单、存档列表、选项、埃文村码头、日志、库存和角色界面。

2026-12-29 的两版离线回归覆盖事件、属性、交互提示和库存符印。11 个属性分支位置已改用上游译文，余下 6 个位置沿用 5 条临时补译。此次译文更新尚未在游戏中逐一验证。Steam 独立诊断插件曾遇到依赖版本冲突，当时用临时构建测试，详见[诊断说明](https://github.com/GitHongWu/SunlessSkies_CN/blob/main/diagnostics/README.md)。

## 停用

退出游戏，把游戏目录中 `doorstop_config.ini` 的 `[General]` 下的 `enabled = true` 改为 `enabled = false`。重启后补丁和共用该加载器的其他插件都会停用，存档不受影响。

许可证随包保存在 `THIRD_PARTY_LICENSES/`。来源与卸载方法见[仓库总览](https://github.com/GitHongWu/SunlessSkies_CN)。本补丁为非官方汉化。
