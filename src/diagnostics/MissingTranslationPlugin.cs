using System;
using System.Linq;
using System.Reflection;
using BepInEx;
using BepInEx.Logging;
#if STEAM
using BepInEx.Unity.IL2CPP;
#else
using UnityEngine;
#endif
using SunlessSkiesCN.Shared;

namespace SunlessSkiesCN.Diagnostics
{
    [BepInPlugin("githongwu.sunlessskies.missing-translations", "Sunless Skies Missing Translations", PluginVersion)]
    [BepInDependency("githongwu.sunlessskies.template-localization", "0.3.11")]
    [BepInDependency("gravydevsupreme.xunity.autotranslator")]
#if STEAM
    public sealed class MissingTranslationPlugin : BasePlugin
#else
    public sealed class MissingTranslationPlugin : BaseUnityPlugin
#endif
    {
        const string PluginVersion = "1.0.0";
#if STEAM
        const string Platform = "Steam";
        const string PatchAssembly = "SunlessSkies.TemplateLocalization.Steam";

        public override void Load() => StartMonitor(Log);
#else
        const string Platform = "Epic";
        const string PatchAssembly = "SunlessSkies.TemplateLocalization";

        void Awake() => StartMonitor(Logger);
#endif

        void StartMonitor(ManualLogSource log)
        {
            try
            {
                var assemblies = AppDomain.CurrentDomain.GetAssemblies();
                var patch = assemblies.First(assembly => assembly.GetName().Name == PatchAssembly);
                var legacyReport = patch.GetType(typeof(MissingTranslationMonitor).FullName)
                    ?.GetField("report", BindingFlags.Static | BindingFlags.NonPublic);
                if (legacyReport?.GetValue(null) != null)
                {
                    log.LogWarning("Turn off RecordSuspectedMissingTranslations in the old template localization config and restart to use the standalone diagnostic plugin.");
                    return;
                }

                var translator = assemblies.First(assembly => assembly.GetName().Name == "XUnity.AutoTranslator.Plugin.Core");
                MissingTranslationMonitor.Initialize(Platform, PluginVersion, translator, patch, message => log.LogInfo(message));
#if STEAM
                AddComponent<MissingTranslationMonitor>();
#else
                var monitor = new GameObject("SunlessSkiesMissingTranslationMonitor");
                UnityEngine.Object.DontDestroyOnLoad(monitor);
                monitor.AddComponent<MissingTranslationMonitor>();
#endif
            }
            catch (Exception error)
            {
                log.LogWarning("Missing translation monitor unavailable: " + error);
            }
        }
    }
}
