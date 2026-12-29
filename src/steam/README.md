# Steam 版模板与界面适配

[安装与验证状态](../../patch-steam/README.md) · [Steam 入口](TemplateLocalization.Steam.cs) · [共享源码](../shared/)

插件版本 0.4.2。入口为 `TemplateLocalization.Steam.cs` 的 `BasePlugin.Load`，输出到 `patch-steam/BepInEx/plugins/SunlessSkies.TemplateLocalization/SunlessSkies.TemplateLocalization.Steam.dll`。玩家只需安装 Steam 补丁包。

## 编译依赖

使用 .NET 6 和 `STEAM` 编译符号。引用 Steam 包的 `BepInEx.Core.dll`、`BepInEx.Unity.IL2CPP.dll`、`0Harmony.dll`、Il2CppInterop 和 XUnity 组件。先启动安装补丁后的 Steam 版生成 `BepInEx/interop/`。从这里引用游戏、Unity、`Il2CppSystem.dll` 和 `Rewired_Core.dll` 等互操作程序集。更新检查使用 `UnityEngine.UnityWebRequestModule.dll` 和 .NET 6 的 `System.Text.Json.dll`。

将本平台入口与 `src/shared/` 中的 C# 文件一起编译。两版都使用本平台的 `XUnity.AutoTranslator.Plugin.Core.dll` 读取词表并注册报告表单的按钮翻译回调。[PatchUpdateCheck.cs](../shared/PatchUpdateCheck.cs) 定义共享版本号和更新检查，[TutorialPromptLocalization.cs](../shared/TutorialPromptLocalization.cs) 读取当前按键绑定。

开场日志、载入画面和标题需要 Unity 视频、图片转换模块及四张内嵌图片。将 `src/shared/` 下的 `OpeningLog.png`、`LoadingLabel.png`、`TitleSovereign.png` 和 `TitleClassic.png` 分别以 `SunlessSkiesCN.` 加原文件名作为资源名，例如 `SunlessSkiesCN.OpeningLog.png`。

## 运行时查找顺序

词表位于 `BepInEx/Translation/zh/`。安装模板挂钩前检查下列五个方法的参数和返回类型。日志中出现 `Template localization ready` 表示模板挂钩已安装，各界面模块另行记录加载结果。

- `BaseStoryFormatter.ReplaceAllTokens`、`ReplaceFormattingTokens` 和 `DynamicTokenReplacement.ReplaceDynamicVariableNameTokens` 在展开前按完整原文匹配 `Text/ui.txt`。统一 CRLF 与 LF，核对识别出的占位符及其出现次数。带方括号的普通说明也可提前匹配。
- `GetQualityVariableForToken` 在游戏选定分支后翻译显示文本。先按上下文和原文查 `qvd-context.txt`，再按原文查 `qvd-branches.txt`，最后尝试 `Text/ui.txt` 的独立句子。上下文表末尾保留少量临时补译。两份分支表均在 `Text/` 之外。完成标记和按属性字段查找的逻辑见 [RemainingCompositionLocalization.cs](../shared/RemainingCompositionLocalization.cs)。
- `GetDirectionForToken` 只在中文模板展开期间转换方向。仅含 `qvd` 占位符、空白及允许标点的正文也会启用分支翻译。两种作用域分别维护，嵌套调用结束或异常退出时恢复。

[EventSummaryLocalization.cs](../shared/EventSummaryLocalization.cs) 优先用 `事件ID$Description:英文原文` 查找事件正文，未命中再查通用译文。预览优先使用独立译文，缺少可用译文时尝试从正文生成摘要。分支结果仍显示完整正文。上述适配仅改变显示，不改动游戏数据、分支条件和存档。

两版的 [译文来源与同步规则](../../translation-source/README.md) 相同。独立漏译诊断使用 [src/diagnostics](../diagnostics/) 中的源码，另行安装。
