using System;
using System.IO;
using System.Reflection;
using System.Security.Cryptography;
using HarmonyLib;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace SunlessSkiesCN.Shared
{
    public static class TitleScreenLocalization
    {
        const string TitlePresenter = "Skyless.Assets.Code.Skyless.UI.Presenters.TitleScreen.TitleMenuPresenter";
        const string NoticeName = "Chinese localization notice";
        const float NoticeHeight = 162;
        const float SidePadding = 11;
        const float UpdateRowHeight = 31; // 26 for the link plus 5 below it.
        const string NoticeText = "<size=18><b><color=#F5D9AA>汉化说明</color></b></size>  v{0}\n" +
            "本补丁由玩家制作，仅供学习交流，\n请勿商用，并请于下载后 24 小时内\n删除补丁文件。\n" +
            "如遇错译、漏译或安装问题，欢迎加入\n《无光之空》QQ 交流群 <b><color=#F5D9AA>741633963</color></b> 反馈。";
        static Func<bool> active;
        static Action<string> log;
        static Sprite sovereign, classic;
        static bool checkForUpdates;
        static string patchVersion;
        static TextMeshProUGUI noticeLabel;

        public static void Install(Assembly game, Func<bool> translationActive, Action<string> logger,
            BepInEx.Configuration.ConfigFile config, string version)
        {
            var presenter = game.GetType(TitlePresenter, true);
            var initialise = AccessTools.DeclaredMethod(presenter, "Initialise", Type.EmptyTypes);
            if (initialise == null || initialise.ReturnType != typeof(void))
                throw new MissingMethodException(presenter.FullName, "Initialise");

            active = translationActive;
            log = logger;
            patchVersion = version;
            var harmony = new Harmony("githongwu.sunlessskies.title-screen");
            harmony.Patch(initialise, postfix: new HarmonyMethod(typeof(TitleScreenLocalization), "AfterInitialise"));
            checkForUpdates = config.Bind("General", "CheckForUpdates", true,
                "Check GitHub for a newer Chinese patch once at startup. Restart after changing.").Value;
        }

        static void AfterInitialise()
        {
            if (!active()) return;
            try { AddTranslationNotice(); }
            catch (Exception error) { log("Title localization notice unavailable: " + error.Message); }
            if (checkForUpdates)
            {
                try
                {
                    PatchUpdateCheck.StartOnce();
                    ShowUpdate();
                }
                catch (Exception error) { LogUpdate(error.Message); }
            }
            try
            {
                var renderer = FindLogoRenderer();
                if (renderer == null || renderer.sprite == null)
                {
                    log("Title logo renderer not found in the title scene.");
                    return;
                }

                var original = renderer.sprite;
                var rect = original.rect;
                var texture = original.texture;
                if (texture == null) return;
                string asset = IdentifyLogo(original.name, texture.name, texture.width, texture.height,
                    rect.x, rect.y, rect.width, rect.height);
                if (asset == null)
                {
                    log("Preserving unrecognized title logo: " + original.name + " / " + texture.name +
                        " (" + texture.width + "×" + texture.height + "), sprite " + rect);
                    return;
                }

                // Both supported packages contain the same two source textures.
                // Confirm the source bytes before replacing a logo with known dimensions.
                if (asset == "TitleSovereign.png")
                {
                    if (sovereign == null)
                    {
                        if (!MatchesTexture(Application.dataPath, "sharedassets0.assets.resS", 21637620, 2959616,
                            "c92ce934c459c379aeb839d8fb04c6dd2ca84d09896e0fc609518b7dacba9637"))
                        {
                            log("Preserving the original Sovereign title logo: texture fingerprint did not match.");
                            return;
                        }
                        sovereign = CreateLogo(original, asset);
                    }
                    renderer.sprite = sovereign;
                }
                else
                {
                    if (classic == null)
                    {
                        if (!MatchesTexture(Application.dataPath, "resources.assets.resS", 375072996, 7789452,
                            "109bc5bb75ec305b4d490065acc0b2e365e036ca2ff26e0beed4718ae2e26931"))
                        {
                            log("Preserving the original classic title logo: texture fingerprint did not match.");
                            return;
                        }
                        classic = CreateLogo(original, asset);
                    }
                    renderer.sprite = classic;
                }
            }
            catch (Exception error)
            {
                log("Title logo localization unavailable: " + error.Message);
            }
        }

        static void AddTranslationNotice()
        {
            foreach (var support in Resources.FindObjectsOfTypeAll<Image>())
            {
                if (support == null || support.name != "AlphaNotes" || support.gameObject.scene.buildIndex != 0)
                    continue;
                var content = support.transform.Find("Content");
                var supportLabel = content == null ? null : content.GetComponent<TextMeshProUGUI>();
                if (supportLabel == null || support.transform.Find(NoticeName) != null) return;

                var notice = OpeningLogLocalization.NewLayer(NoticeName, support.transform);
                try
                {
                    var background = notice.AddComponent<Image>();
                    background.color = new Color(.055f, .04f, .046f, .82f);
                    background.raycastTarget = false;
                    var rect = background.rectTransform;
                    // Stretch to the support panel's width and follow its top edge.
                    rect.anchorMin = new Vector2(0, 1);
                    rect.anchorMax = Vector2.one;
                    rect.pivot = new Vector2(.5f, 0);
                    rect.anchoredPosition = new Vector2(0, 10);
                    // Reserve space for the wrapped Chinese text before TMP finishes loading fallback glyphs.
                    rect.sizeDelta = new Vector2(0, NoticeHeight);

                    var label = OpeningLogLocalization.NewLayer("Text", notice.transform).AddComponent<TextMeshProUGUI>();
                    label.font = supportLabel.font;
                    label.fontSize = 16;
                    label.enableWordWrapping = true;
                    label.alignment = TextAlignmentOptions.TopLeft;
                    label.color = new Color(.93f, .88f, .83f);
                    label.raycastTarget = false;
                    label.margin = new Vector4(SidePadding, 9, SidePadding, 9);
                    label.text = string.Format(NoticeText, patchVersion);
                    // TMP can overwrite NewLayer's sizeDelta in Awake. Set the final bounds
                    // after adding the component and keep the bottom row free for updates.
                    var textRect = label.rectTransform;
                    textRect.anchorMin = new Vector2(0, 1);
                    textRect.offsetMin = new Vector2(0, -NoticeHeight);
                    textRect.offsetMax = Vector2.zero;
                    noticeLabel = label;
                }
                catch
                {
                    UnityEngine.Object.Destroy(notice);
                    throw;
                }
                return;
            }
        }

        internal static void LogUpdate(string message)
        {
            log("Patch update check: " + message);
        }

        internal static void ShowUpdate()
        {
            var tag = PatchUpdateCheck.NewTag;
            if (tag == null || noticeLabel == null || !active()) return;
            var panel = noticeLabel.transform.parent.GetComponent<RectTransform>();
            if (panel.Find("Update") != null) return;

            var link = OpeningLogLocalization.NewLayer("Update", panel);
            try
            {
                var label = link.AddComponent<TextMeshProUGUI>();
                label.font = noticeLabel.font;
                label.fontSize = 16;
                label.enableWordWrapping = false;
                label.enableAutoSizing = true;
                label.fontSizeMin = 10;
                label.fontSizeMax = 16;
                label.alignment = TextAlignmentOptions.MidlineLeft;
                label.color = new Color(1f, .79f, .42f);
                label.text = "<b>发现新版本 " + tag.TrimStart('v', 'V') + "　前往下载</b>";
                label.raycastTarget = true;
                var rect = label.rectTransform;
                rect.anchorMax = new Vector2(1, 0);
                rect.offsetMin = new Vector2(SidePadding, 5);
                rect.offsetMax = new Vector2(-SidePadding, UpdateRowHeight);
                var button = link.AddComponent<Button>();
                button.targetGraphic = label;
                var navigation = button.navigation;
                navigation.mode = Navigation.Mode.None;
                button.navigation = navigation;
#if STEAM
                button.onClick.AddListener((Action)(() => Application.OpenURL(PatchRelease.Page + tag)));
#else
                button.onClick.AddListener(() => Application.OpenURL(PatchRelease.Page + tag));
#endif
                panel.sizeDelta = new Vector2(0, NoticeHeight + UpdateRowHeight);
            }
            catch
            {
                UnityEngine.Object.Destroy(link);
                throw;
            }
        }

        // The title renderer can still be inactive when the separate menu prefab is initialized.
        static SpriteRenderer FindLogoRenderer()
        {
            foreach (var renderer in Resources.FindObjectsOfTypeAll<SpriteRenderer>())
                if (renderer != null && renderer.gameObject.name == "logo" && renderer.gameObject.scene.buildIndex == 0)
                    return renderer;
            return null;
        }

        static string IdentifyLogo(string sprite, string texture, int width, int height, float x, float y, float rectWidth, float rectHeight)
        {
            if (sprite == "logo" && texture == "logo" && width == 1051 && height == 704 &&
                x == 0 && y == 0 && rectWidth == 1051 && rectHeight == 704)
                return "TitleSovereign.png";
            if (sprite == "Sunless Logo" && texture == "Titlescreen" && width == 1920 && height == 761 &&
                x == 529 && y == 104 && rectWidth == 1288 && rectHeight == 254)
                return "TitleClassic.png";
            return null;
        }

        static bool MatchesTexture(string dataPath, string file, long offset, int size, string hash)
        {
            string path = Path.Combine(dataPath, file);
            if (!File.Exists(path)) return false;
            using (var reader = new BinaryReader(File.OpenRead(path)))
            using (var sha = SHA256.Create())
            {
                if (reader.BaseStream.Length < offset + size) return false;
                reader.BaseStream.Position = offset;
                var data = reader.ReadBytes(size);
                return data.Length == size && String.Equals(BitConverter.ToString(sha.ComputeHash(data)).Replace("-", ""),
                    hash, StringComparison.OrdinalIgnoreCase);
            }
        }

        static Sprite CreateLogo(Sprite original, string asset)
        {
            var rect = original.rect;
            var pivot = original.pivot;
            var image = OpeningLogLocalization.LoadTexture(asset, (int)rect.width, (int)rect.height);
            try
            {
                var sprite = Sprite.Create(image, new Rect(0, 0, rect.width, rect.height),
                    new Vector2(pivot.x / rect.width, pivot.y / rect.height), original.pixelsPerUnit, 0, SpriteMeshType.FullRect);
                if (sprite == null) throw new InvalidDataException("Could not create the Chinese logo");
                sprite.name = "Sunless Skies Chinese title " + asset;
                log("Title logo localized: " + asset);
                return sprite;
            }
            catch
            {
                UnityEngine.Object.Destroy(image);
                throw;
            }
        }
    }
}
