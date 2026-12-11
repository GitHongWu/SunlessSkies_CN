using System;
using System.IO;
using System.Reflection;
using System.Security.Cryptography;
using HarmonyLib;
using UnityEngine;

namespace SunlessSkiesCN.Shared
{
    public static class TitleScreenLocalization
    {
        const string TitlePresenter = "Skyless.Assets.Code.Skyless.UI.Presenters.TitleScreen.TitleMenuPresenter";
        static Func<bool> active;
        static Action<string> log;
        static Sprite sovereign, classic;

        public static void Install(Assembly game, Func<bool> translationActive, Action<string> logger)
        {
            var presenter = game.GetType(TitlePresenter, true);
            var initialise = AccessTools.DeclaredMethod(presenter, "Initialise", Type.EmptyTypes);
            if (initialise == null || initialise.ReturnType != typeof(void))
                throw new MissingMethodException(presenter.FullName, "Initialise");

            active = translationActive;
            log = logger;
            var harmony = new Harmony("githongwu.sunlessskies.title-screen");
            harmony.Patch(initialise, postfix: new HarmonyMethod(typeof(TitleScreenLocalization), "AfterInitialise"));
        }

        static void AfterInitialise()
        {
            if (!active()) return;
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
