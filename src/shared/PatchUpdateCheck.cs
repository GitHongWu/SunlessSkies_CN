using System;
using System.Text.RegularExpressions;
using UnityEngine;
using UnityEngine.Networking;
#if STEAM
using Il2CppInterop.Runtime.Injection;
using System.Text.Json;
#else
using Newtonsoft.Json;
using Newtonsoft.Json.Linq;
#endif

namespace SunlessSkiesCN.Shared
{
    internal static class PatchRelease
    {
        internal const string Current = "0.4.8";
        const string Repository = "GitHongWu/SunlessSkies_CN";
        internal const string Endpoint = "https://api.github.com/repos/" + Repository + "/releases/latest";
        internal const string Page = "https://github.com/" + Repository + "/releases/tag/";

        // Only a validated stable tag can become part of the link or the TMP label.
        internal static string NewerTag(string json)
        {
            string tag;
#if STEAM
            using (var document = JsonDocument.Parse(json))
            {
                var release = document.RootElement;
                if (release.GetProperty("draft").GetBoolean() || release.GetProperty("prerelease").GetBoolean()) return null;
                tag = release.GetProperty("tag_name").GetString();
            }
#else
            var release = JsonConvert.DeserializeObject<JObject>(json);
            if (release == null || release["draft"]?.Type != JTokenType.Boolean || (bool)release["draft"] ||
                release["prerelease"]?.Type != JTokenType.Boolean || (bool)release["prerelease"] ||
                release["tag_name"]?.Type != JTokenType.String) return null;
            tag = (string)release["tag_name"];
#endif
            if (tag == null || !Regex.IsMatch(tag, @"\A[vV]?[0-9]{1,9}\.[0-9]{1,9}\.[0-9]{1,9}\z")) return null;
            var remote = new Version(tag.TrimStart('v', 'V'));
            return remote > new Version(Current) ? tag : null;
        }
    }

    // This temporary object survives leaving the title while the native request is in flight.
    public sealed class PatchUpdateCheck : MonoBehaviour
    {
#if STEAM
        public PatchUpdateCheck(IntPtr pointer) : base(pointer) { }
#endif
        static bool started;
        internal static string NewTag { get; private set; }
        UnityWebRequest request;

        internal static void StartOnce()
        {
            if (started) return;
            started = true;
#if STEAM
            ClassInjector.RegisterTypeInIl2Cpp<PatchUpdateCheck>();
#endif
            var owner = new GameObject("Chinese patch update check");
            try
            {
                DontDestroyOnLoad(owner);
                var check = owner.AddComponent<PatchUpdateCheck>();
                check.request = UnityWebRequest.Get(PatchRelease.Endpoint);
                check.request.timeout = 5;
                check.request.SendWebRequest();
            }
            catch
            {
                Destroy(owner);
                throw;
            }
        }

        void Update()
        {
            try
            {
                if (!request.isDone) return;
                if (request.responseCode == 200 && !request.isNetworkError)
                {
                    NewTag = PatchRelease.NewerTag(request.downloadHandler.text);
                    TitleScreenLocalization.LogUpdate(NewTag == null ? "no newer stable release" : "available " + NewTag);
                    if (NewTag != null) TitleScreenLocalization.ShowUpdate();
                }
                else TitleScreenLocalization.LogUpdate("unavailable (HTTP " + request.responseCode + ")");
            }
            catch (Exception error)
            {
                TitleScreenLocalization.LogUpdate(error.Message);
            }
            Destroy(gameObject);
        }

        void OnDestroy()
        {
            if (request != null) request.Dispose();
        }
    }
}
