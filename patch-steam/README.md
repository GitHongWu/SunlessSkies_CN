# Sunless Skies Steam 中文补丁

适用本机 Steam Windows **x86 / IL2CPP** 构建：Build ID **20365930**，游戏资源版本 **2.0.6.454aad8**，Unity **2019.4.2f1**。不是 Epic 版补丁，两个版本的加载器和 DLL 不可混用。

[返回仓库总览](../README.md) · [译文与审核详情](../translation-source/README.md) · [对应源码](../src/steam/README.md)

## 安装

1. 完全退出游戏。
2. 如果尚未下载补丁，打开 [GitHub Releases](https://github.com/GitHongWu/SunlessSkies_CN/releases)，在支持 Steam 的最新版本下展开 **Assets**，下载文件名含 `Steam` 的汉化补丁 ZIP 包并完整解压。
3. 打开能同时看到 `BepInEx`、`winhttp.dll` 和 `overTMP` 的文件夹，将**里面的全部内容**复制到 **`Sunless Skies.exe` 所在目录**，合并文件夹。
4. 从 Steam 启动游戏。首次启动会生成 IL2CPP 互操作程序集，耗时较长，并可能从 unity.bepinex.dev 下载 Unity 基础库。翻译本身使用本地译文，不调用在线翻译服务。

游戏目录可在 Steam → 管理 → 浏览本地文件中打开。安装后的 winhttp.dll、doorstop_config.ini、dotnet/、BepInEx/ 和 overTMP 均与游戏 EXE 同层。

## 更新提醒

主菜单「汉化说明」显示当前补丁版本。默认在每次启动游戏首次进入主菜单时，向 GitHub 查询一次本仓库的最新正式版。发现新版时，点击金色的「前往下载」即可在浏览器中打开发布页。补丁不会自动下载安装，也不会上传存档或诊断报告。

请求超时设为 5 秒。检查失败不影响本地汉化，返回主菜单不会重试。要关闭检查，首次启动后退出游戏，将游戏目录 `BepInEx/config/githongwu.sunlessskies.template-localization.cfg` 的 `[General]` 下的 `CheckForUpdates` 改为 `false`，重启游戏生效。

## 漏译报告与反馈

漏译诊断作为可选插件单独安装。退出游戏，解压 `SunlessSkies-MissingTranslations.zip` 后双击 `diagnostics.cmd`，选择安装和 Steam 游戏目录。下次启动游戏时诊断自动开启。[安装及命令行用法](../diagnostics/README.md)

开启后，插件会记录稳定显示的疑似漏译，约每 15 秒保存一次。在游戏目录的 `BepInEx/reports/MissingTranslations/` 下打开最新子目录中的 `missing-translations.md`，同目录的 `missing-translations.json` 提供详细信息。报告仅保存在本机。图片文字和短暂显示的文字可能漏记，专有名词也可能被误判。

发现漏译时，请在 [GitHub 提交 Issue](https://github.com/GitHongWu/SunlessSkies_CN/issues/new)，注明 Steam 版、补丁版本和发生场景，并附截图及相关报告片段；插件异常时可附 `BepInEx/LogOutput.log`。报告可能包含玩家名称，请先检查再分享。

如需停用诊断，退出游戏后在工具中选择卸载。汉化补丁和已有报告会保留。

## 内容

- BepInEx 6.0.0-be.788，Unity.IL2CPP win-x86；官方构建提交 5b766a3。
- XUnity.AutoTranslator 5.6.2 IL2CPP、ResourceRedirector 2.1.0。
- 游戏词表仅使用 ParaTranz 2026-12-15 快照及可核实的显示变体，含十二个月的日期适配。未命中时保留原文，不再回退到旧仓库译文。
- 中文 TMP 字体 overTMP，UGUI 使用 Microsoft YaHei。
- Steam 专用 TemplateLocalization 0.4.8，用于占位符展开前匹配模板，以及动态方向显示；源码见 [src/steam/](../src/steam/README.md)。

本版不使用 Epic 的 unstripped/、Mono 加载器和 Newtonsoft.Json 游戏运行库修复。XUnity 的 IL2CPP 版本不支持 TextGetterCompatibilityMode，因此配置为 False。

## 验证状态

已实机抽查主菜单、存档列表、选项、埃文村码头、日志、库存和角色界面。离线回放发现 17 个属性分支可能恢复英文，尚未在游戏中逐一触发。可选漏译诊断的原版插件存在依赖版本冲突，本次测试使用临时构建。0.4.1 的更新提醒已通过实机验证。

## 停用

退出游戏，把 doorstop_config.ini 的 enabled = true 改为 enabled = false。重启即停用补丁；不需要改动游戏原始数据和存档。

译文审核统计及来源见[仓库总览](../README.md)和[译文来源](../translation-source/README.md)。许可证见 THIRD_PARTY_LICENSES/。加载器来源：https://builds.bepinex.dev/projects/bepinex_be ，翻译插件来源：https://github.com/bbepis/XUnity.AutoTranslator 。本补丁并非官方汉化。
