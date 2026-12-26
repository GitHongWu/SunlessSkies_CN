# 通用显示模板适配

`TemplateLocalization.cs` 是随 patch-epic/ 发布的插件的最终源码。它读取合并后的 ui.txt，不保存另一份译文。ParaTranz 与旧译文的优先级沿用现有译文表。

安装时不需要此目录。已编译的 DLL 位于 patch-epic/BepInEx/plugins/SunlessSkies.TemplateLocalization/。本目录仅保留对应源码，不附带构建、测试或调试脚本。

插件对游戏的 BaseStoryFormatter.ReplaceAllTokens、ReplaceFormattingTokens 和 DynamicTokenReplacement.ReplaceDynamicVariableNameTokens 添加前置匹配；只对已有占位符且译文占位符集合相同的原文进行替换。GetDirectionForToken 的后置处理仅在中文模板展开期间生效。异常退出时通过 Harmony finalizer 恢复作用域。

游戏接口不提供词条 ID，所以相同原文的语境歧义仍遵循合并表的冲突选择。缺失原文、缺失译文、措辞变化以及绕过这些入口的文本不属于本插件能自动解决的范围。

安装说明和验证状态见 [Epic 补丁说明](../../patch-epic/README.md)。当前插件版本 0.4.1，发布时与仓库同名 tag 保持一致。

两版共用 `../shared/PatchUpdateCheck.cs` 中的版本号和更新检查逻辑。Epic 构建需引用游戏自带的 `UnityEngine.UnityWebRequestModule.dll` 和 `Newtonsoft.Json.dll`。

## 动态分支描述

模板插件在游戏选出 qvd 分支后翻译返回的显示文本，不修改属性数值或分支条件。分支表位于 BepInEx/Translation/zh/qvd-branches.txt，随补丁安装；它从现有译文的 JSON 字符串分支按相同键路径提取，不由 XUnity 当作普通全文译文加载。

当前 5,534 个无歧义映射中，5,534 个通过占位符校验；63 个存在多种译文的原文未加入分支表。优先使用分支译文，无对应映射时尝试现有独立句子译文，仍未命中则保留原文。在已包含中文的模板，或仅含 qvd 占位符和空白的正文展开期间生效。分支翻译与方向翻译分别管理作用范围；纯 qvd 正文不会额外启用方向翻译，嵌套调用与异常退出均恢复各自状态。
