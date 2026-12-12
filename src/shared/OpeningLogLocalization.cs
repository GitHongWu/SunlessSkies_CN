using System;
using System.IO;
using System.Reflection;
using HarmonyLib;
using UnityEngine;
using UnityEngine.UI;
using UnityEngine.Video;
#if STEAM
using Il2CppInterop.Runtime;
using Il2CppInterop.Runtime.Injection;
#endif

namespace SunlessSkiesCN.Shared
{
    public sealed class OpeningLogLocalization : MonoBehaviour
    {
#if STEAM
        public OpeningLogLocalization(IntPtr pointer) : base(pointer) { }
#endif

        struct Cue
        {
            public readonly float Top, Bottom;
            public readonly double InStart, InEnd, OutStart, OutEnd;

            public Cue(float top, float bottom, double inStart, double inEnd, double outStart, double outEnd)
            {
                Top = top / 1080f;
                Bottom = bottom / 1080f;
                InStart = inStart;
                InEnd = inEnd;
                OutStart = outStart;
                OutEnd = outEnd;
            }
        }

        static readonly Cue[] Cues =
        {
            new Cue(145, 279, 2.40, 4.65, 22.50, 25.45),
            new Cue(279, 659, 7.00, 10.70, 24.00, 26.90),
            new Cue(659, 791, 14.60, 16.75, 25.55, 28.20),
            new Cue(791, 937, 20.50, 22.90, 28.25, 30.55)
        };

        // Center the visible label together with its animated dot children in the loading prefab.
        const float LoadingGroupCenterOffset = 92.25f;

        static Func<bool> translationActive;
        static Action<string> log;
        static Sprite chineseLoading;
        Texture2D atlas;
        VideoPlayer player;
        RawImage[] masks, text;
#if !STEAM
        double playbackTime;
        bool wasPlaying;
#endif

        public static void Install(Assembly game, Func<bool> active, Action<string> logger)
        {
            var presenter = game.GetType("Skyless.Assets.Code.Skyless.UI.Presenters.Loading.BasicLoadingScreenPresenter", true);
            var showLoading = AccessTools.DeclaredMethod(presenter, "SetImageAndTip");
            var start = AccessTools.DeclaredMethod(presenter, "TriggerIntroText", Type.EmptyTypes);
            if (showLoading == null || showLoading.ReturnType != typeof(void))
                throw new MissingMethodException(presenter.FullName, "SetImageAndTip");
            if (start == null || start.ReturnType != typeof(void))
                throw new MissingMethodException(presenter.FullName, "TriggerIntroText");
#if STEAM
            ClassInjector.RegisterTypeInIl2Cpp<OpeningLogLocalization>();
#endif
            translationActive = active;
            log = logger;
            var harmony = new Harmony("githongwu.sunlessskies.opening-log");
            try
            {
                harmony.Patch(showLoading, postfix: new HarmonyMethod(typeof(OpeningLogLocalization), "AfterSetImageAndTip"));
                harmony.Patch(start, postfix: new HarmonyMethod(typeof(OpeningLogLocalization), "AfterIntroStarted"));
            }
            catch
            {
                harmony.UnpatchSelf();
                throw;
            }
        }

        static void AfterSetImageAndTip(Component __instance)
        {
            try
            {
                var label = __instance.transform.Find("LOADING");
                var image = label == null ? null : label.GetComponent<Image>();
                if (image == null || image.sprite == null || image.sprite.name != "loading text") return;
                bool translate = translationActive();
                bool wasTranslated = chineseLoading != null && image.overrideSprite == chineseLoading;
                if (translate == wasTranslated) return;
                if (translate && chineseLoading == null)
                {
                    var texture = LoadTexture("LoadingLabel.png", 908, 99);
                    try
                    {
                        chineseLoading = Sprite.Create(texture, new Rect(0, 0, 908, 99), new Vector2(.5f, .5f),
                            1, 0, SpriteMeshType.FullRect);
                        if (chineseLoading == null) throw new InvalidDataException("Could not create the loading label");
                    }
                    catch
                    {
                        Destroy(texture);
                        throw;
                    }
                }
                var rect = image.rectTransform;
                var position = rect.anchoredPosition;
                position.x += translate ? -LoadingGroupCenterOffset : LoadingGroupCenterOffset;
                rect.anchoredPosition = position;
                image.overrideSprite = translate ? chineseLoading : null;
            }
            catch (Exception error)
            {
                log("Loading label localization unavailable: " + error.Message);
            }
        }

        static void AfterIntroStarted(Component __instance)
        {
            GameObject holder = null;
            try
            {
                if (!translationActive()) return;
                var video = __instance.GetComponentInChildren<VideoPlayer>();
#if STEAM
                if (video == null || video.clip == null || video.clip.name != "Opening Sequence" ||
                    video.clip.width != 1920 || video.clip.height != 1080 ||
                    (video.clip.frameCount != 1348 && video.clip.frameCount != 1350))
                    return;
#else
                if (video == null || video.gameObject.name != "Video Player" ||
                    video.transform.parent == null || video.transform.parent.name != "OpeningSequenceVideo")
                    return;
#endif
                var picture = video.GetComponent<RawImage>();
                if (picture == null || picture.texture == null || picture.GetComponentInChildren<OpeningLogLocalization>() != null)
                    return;

                holder = NewLayer("Chinese opening log", picture.rectTransform);
                var overlay = holder.AddComponent<OpeningLogLocalization>();
                overlay.atlas = LoadTexture("OpeningLog.png", 1920, 2160);
                overlay.player = video;
                overlay.masks = new RawImage[Cues.Length];
                overlay.text = new RawImage[Cues.Length];
                for (int i = 0; i < Cues.Length; i++)
                {
                    overlay.masks[i] = overlay.AddBand(Cues[i], true);
                    overlay.text[i] = overlay.AddBand(Cues[i], false);
                }
            }
            catch (Exception error)
            {
                if (holder != null) Destroy(holder);
                log("Opening log localization unavailable: " + error.Message);
            }
        }

        internal static Texture2D LoadTexture(string name, int width, int height)
        {
            var texture = new Texture2D(2, 2, TextureFormat.RGBA32, false);
            try
            {
                using (var source = typeof(OpeningLogLocalization).Assembly.GetManifestResourceStream("SunlessSkiesCN." + name))
                {
                    if (source == null) throw new InvalidDataException("Missing image: " + name);
                    using (var data = new MemoryStream())
                    {
                        source.CopyTo(data);
                        if (!ImageConversion.LoadImage(texture, data.ToArray(), true) || texture.width != width || texture.height != height)
                            throw new InvalidDataException("Unexpected image format: " + name);
                    }
                }
                texture.wrapMode = TextureWrapMode.Clamp;
                texture.filterMode = FilterMode.Bilinear;
                return texture;
            }
            catch
            {
                Destroy(texture);
                throw;
            }
        }

        internal static GameObject NewLayer(string name, Transform parent)
        {
#if STEAM
            var layer = new GameObject(name, Il2CppType.Of<RectTransform>());
#else
            var layer = new GameObject(name, typeof(RectTransform));
#endif
            var rect = layer.GetComponent<RectTransform>();
            rect.SetParent(parent, false);
            rect.anchorMin = Vector2.zero;
            rect.anchorMax = Vector2.one;
            rect.offsetMin = Vector2.zero;
            rect.offsetMax = Vector2.zero;
            return layer;
        }

        RawImage AddBand(Cue cue, bool mask)
        {
            var image = NewLayer(mask ? "Opening log mask" : "Opening log text", transform).AddComponent<RawImage>();
            image.rectTransform.anchorMin = new Vector2(0, 1 - cue.Bottom);
            image.rectTransform.anchorMax = new Vector2(1, 1 - cue.Top);
            image.rectTransform.offsetMin = Vector2.zero;
            image.rectTransform.offsetMax = Vector2.zero;
            image.uvRect = new Rect(0, (1 - cue.Bottom) / 2 + (mask ? .5f : 0), 1, (cue.Bottom - cue.Top) / 2);
            image.texture = atlas;
            image.raycastTarget = false;
            image.color = new Color(1, 1, 1, 0);
            return image;
        }

        void Update()
        {
            if (player == null)
            {
                Destroy(gameObject);
                return;
            }
            try
            {
#if STEAM
                double time = player.isPrepared && player.frame >= 0 ? player.time : -1;
#else
                // shortcut: the stripped Epic player exposes isPlaying but no timeline; use elapsed playback until the native clock is available.
                bool playing = player.isPlaying;
                if (playing && wasPlaying) playbackTime += Time.unscaledDeltaTime;
                wasPlaying = playing;
                double time = playbackTime;
#endif
                if (!translationActive()) time = -1;
                float tone = MaskTone(time);
                for (int i = 0; i < Cues.Length; i++)
                {
                    var cue = Cues[i];
                    // Cover the English before each fade begins and uncover it after the original lettering is gone.
                    masks[i].color = new Color(tone, tone, tone, Opacity(time, cue.InStart - .70, cue.InStart - .18, cue.OutEnd + .10, cue.OutEnd + .65));
                    text[i].color = new Color(1, 1, 1, Opacity(time, cue.InStart, cue.InEnd, cue.OutStart, cue.OutEnd));
                }
            }
            catch (Exception error)
            {
                gameObject.SetActive(false);
                Destroy(gameObject);
                log("Opening log overlay stopped: " + error.Message);
            }
        }

        void OnDestroy()
        {
            if (atlas != null) Destroy(atlas);
        }

        static float MaskTone(double time)
        {
            if (time < 7) return (float)Math.Max(0, (time - 3.75) / 3.25);
            return (float)(1 - .5 * Math.Max(0, Math.Min(1, (time - 28) / 3)));
        }

        static float Opacity(double time, double inStart, double inEnd, double outStart, double outEnd)
        {
            double value = Math.Max(0, Math.Min(1, Math.Min((time - inStart) / (inEnd - inStart), (outEnd - time) / (outEnd - outStart))));
            return (float)(value * value * (3 - 2 * value));
        }
    }
}
