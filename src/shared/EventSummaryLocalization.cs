using System;
using System.Collections.Generic;
using System.Globalization;
using System.Reflection;
using System.Text;
using System.Text.RegularExpressions;
using HarmonyLib;

namespace SunlessSkiesCN.Shared
{
    // Only change the presentation. Event data is also read by the game and its serializer.
    public static class EventSummaryLocalization
    {
        static PropertyInfo rootEvent, eventId, description, eventTeaser, presentationBody, presentationTeaser, previewDescription;
        static MethodInfo format;
#if STEAM
        static MethodInfo castFormatter;
#endif
        static Func<string, string> translate;
        static Func<bool> enabled;
        static Action<string> log;
        static int traces;
        static readonly Regex Tag = new Regex(@"^<(?<close>/)?(?<name>[A-Za-z][A-Za-z0-9-]*)(?:\s[^<>]*|=[^<>]*)?\s*/?>$", RegexOptions.CultureInvariant);
        static readonly HashSet<string> Paired = new HashSet<string>(new[] { "style", "b", "i", "u", "s", "color", "size", "font", "link", "mark", "sup", "sub", "smallcaps", "uppercase", "lowercase", "voffset", "align", "indent", "line-indent", "cspace", "mspace", "nobr" }, StringComparer.OrdinalIgnoreCase);
        public static void Install(Assembly game, Func<string,string> lookup, Func<bool> active, Action<string> logger)
        {
            var card = game.GetType("Failbetter.Core.StoryletCard", true);
            var eventType = game.GetType("Failbetter.Core.Event", true);
            var character = game.GetType("Failbetter.Core.Character", true);
            var formatter = game.GetType("Failbetter.Presentation.Interfaces.IStoryFormatter", true);
            var tokenFormatter = game.GetType("Failbetter.Presentation.Interfaces.IReplacesTokens", true);
            var presentation = game.GetType("Failbetter.Presentation.PresentationData.EventPresentation", true);
            var preview = game.GetType("Failbetter.Presentation.PresentationData.EventPreviewPresentation", true);
            var overrideCharacter = game.GetType("Skyless.Game.Data.SkylessCharacter", true);
            rootEvent = card.GetProperty("RootEvent");
            eventId = eventType.GetProperty("Id");
            description = eventType.GetProperty("Description");
            eventTeaser = eventType.GetProperty("Teaser");
            presentationBody = presentation.GetProperty("Description");
            presentationTeaser = presentation.GetProperty("Teaser");
            previewDescription = preview.GetProperty("Description");
            format = tokenFormatter.GetMethod("ReplaceAllTokens", new[] { typeof(string), character });
#if STEAM
            castFormatter = typeof(Il2CppInterop.Runtime.InteropTypes.Il2CppObjectBase)
                .GetMethod("TryCast").MakeGenericMethod(tokenFormatter);
#endif
            var getter = card.GetProperty("Teaser")?.GetGetMethod();
            var generate = eventType.GetMethod("GenerateTeaser", new[] { typeof(string) });
            var present = presentation.GetConstructor(new[] { eventType, character, formatter, typeof(bool), typeof(bool), overrideCharacter });
            var previewEvent = preview.GetConstructor(new[] { eventType, character, formatter });
            if (rootEvent?.PropertyType != eventType || eventId?.PropertyType != typeof(int) ||
                description?.PropertyType != typeof(string) ||
                eventTeaser?.PropertyType != typeof(string) || getter?.ReturnType != typeof(string) ||
                generate?.ReturnType != typeof(string) || format?.ReturnType != typeof(string) ||
                presentationBody?.GetSetMethod(true) == null || presentationTeaser?.GetSetMethod(true) == null ||
                previewDescription?.GetSetMethod(true) == null ||
                present == null || previewEvent == null)
                throw new MissingMemberException("Unsupported event summary API");
            translate = lookup; enabled = active; log = logger;
            var harmony = new Harmony("githongwu.sunlessskies.event-summary");
            try {
                harmony.Patch(getter, prefix: new HarmonyMethod(typeof(EventSummaryLocalization), "Prefix"));
                harmony.Patch(generate, prefix: new HarmonyMethod(typeof(EventSummaryLocalization), "GeneratePrefix"));
                harmony.Patch(present, postfix: new HarmonyMethod(typeof(EventSummaryLocalization), "PresentationPostfix"));
                harmony.Patch(previewEvent, postfix: new HarmonyMethod(typeof(EventSummaryLocalization), "PreviewPostfix"));
            }
            catch { harmony.UnpatchSelf(); throw; }
            log("Event localization ready: scoped descriptions, explicit teasers and body fallback.");
        }
        static bool GeneratePrefix(string __0, ref string __result)
        {
            try { return Localize(__0, ref __result); }
            catch (Exception e) { if (traces++ < 6) log("Generated summary fallback: " + e.Message); return true; }
        }
        static bool Localize(string original, ref string result, string scoped = null)
        {
            if (!enabled() || String.IsNullOrEmpty(original)) return true;
            var translated = scoped ?? translate(original);
            string summary;
            if (String.IsNullOrEmpty(translated) || !HasChinese(translated) ||
                !TrySummarize(translated, Int32.MaxValue, out summary)) return true;
            result = summary;
            if (traces++ < 6) log("Event summary localized: body=" + original.Length + "; summary=" + summary.Length);
            return false;
        }
        static bool Prefix(object __instance, ref string __result)
        {
            try
            {
                if (!enabled()) return true;
                var ev = rootEvent.GetValue(__instance, null);
                if (ev == null) return true;
                var teaser = ExplicitTeaser(ev);
                if (teaser == null)
                {
                    var original = description.GetValue(ev, null) as string;
                    return Localize(original, ref __result, ScopedBody((int)eventId.GetValue(ev, null), original));
                }
                __result = teaser;
                return false;
            }
            catch (Exception e)
            {
                if (traces++ < 6) log("Event summary fallback: " + e.Message);
                return true;
            }
        }
        static void PresentationPostfix(object __instance, object __0, object __1, object __2)
        {
            SetPresentation(presentationBody, presentationTeaser, __instance, __0, __1, __2);
        }

        static void PreviewPostfix(object __instance, object __0, object __1, object __2)
        {
            SetPresentation(null, previewDescription, __instance, __0, __1, __2);
        }

        static string ScopedBody(int id, string original)
        {
            if (String.IsNullOrWhiteSpace(original)) return null;
            var key = id.ToString(CultureInfo.InvariantCulture) + "$Description:" + original;
            var value = translate(key);
            return String.IsNullOrWhiteSpace(value) || value == key || !HasChinese(value) ? null : value;
        }

        static string FormatDisplay(string text, object character, object formatter)
        {
            if (text == null || text.IndexOf('[') < 0) return text;
            if (formatter == null) return null;
#if STEAM
            formatter = castFormatter.Invoke(formatter, null);
            if (formatter == null) return null;
#endif
            return format.Invoke(formatter, new[] { text, character }) as string;
        }

        static void SetPresentation(PropertyInfo bodyField, PropertyInfo teaserField, object presentation,
            object ev, object character, object formatter)
        {
            try
            {
                if (!enabled() || ev == null) return;
                // A miss leaves the usual template and XUnity lookups intact.
                var original = description.GetValue(ev, null) as string;
                var scoped = ScopedBody((int)eventId.GetValue(ev, null), original);
                var body = FormatDisplay(scoped, character, formatter);
                if (bodyField != null && !String.IsNullOrWhiteSpace(body))
                    bodyField.SetValue(presentation, body, null);
                var teaser = ExplicitTeaser(ev);
                if (teaser != null) teaser = FormatDisplay(teaser, character, formatter);
                else if (!TrySummarize(body, Int32.MaxValue, out teaser)) return;
                if (!String.IsNullOrWhiteSpace(teaser)) teaserField.SetValue(presentation, teaser, null);
            }
            catch (Exception e) { if (traces++ < 6) log("Event presentation fallback: " + e.Message); }
        }

        static string ExplicitTeaser(object ev)
        {
            var original = eventTeaser.GetValue(ev, null) as string;
            if (String.IsNullOrWhiteSpace(original)) return null;
            return TranslateTeaser((int)eventId.GetValue(ev, null), original);
        }

        static string TranslateTeaser(int id, string original)
        {
            // Scope shared teaser text by event ID while retaining the exact English text.
            var key = id.ToString(CultureInfo.InvariantCulture) + "$Teaser:" + original;
            var translated = translate(key);
            if (String.IsNullOrWhiteSpace(translated) || translated == key) translated = translate(original);
            if (String.IsNullOrWhiteSpace(translated) || translated == original || !HasChinese(translated)) return null;
            string result;
            return TryReadSummary(translated, Int32.MaxValue, true, out result) ? result : null;
        }

        static bool HasChinese(string value)
        {
            foreach (char c in value) if (c >= '\u3400' && c <= '\u9fff') return true;
            return false;
        }
        // Tags and bracket expressions are atomic. Only visible prose marks a sentence.
        // Unknown/malformed markup falls back instead of emitting a broken tag.
        public static bool TrySummarize(string text, int maxVisible, out string result)
        {
            return TryReadSummary(text, maxVisible, false, out result);
        }

        static bool TryReadSummary(string text, int maxVisible, bool whole, out string result)
        {
            result = null;
            if (String.IsNullOrEmpty(text) || maxVisible <= 0) return false;
            var output = new StringBuilder();
            var stack = new Stack<string>();
            int visible = 0;
            bool sentence = false, clipped = false;
            for (int i = 0; i < text.Length;)
            {
                char c = text[i];
                if (sentence && c != '”' && c != '’' && c != '"' && c != '\'' && c != '）' && c != ')') break;
                if (c == '<')
                {
                    int end = text.IndexOf('>', i + 1);
                    if (end < 0) return false;
                    string raw = text.Substring(i, end - i + 1);
                    if (Regex.IsMatch(raw, @"^<#[0-9a-fA-F]{6}([0-9a-fA-F]{2})?>$"))
                    {
                        stack.Push("color"); output.Append(raw); i = end + 1; continue;
                    }
                    var m = Tag.Match(raw);
                    if (!m.Success) return false;
                    string name = m.Groups["name"].Value.ToLowerInvariant();
                    if (m.Groups["close"].Success)
                    {
                        if (stack.Count == 0 || stack.Peek() != name) return false;
                        stack.Pop();
                    }
                    else if (Paired.Contains(name) && !raw.EndsWith("/>", StringComparison.Ordinal)) stack.Push(name);
                    output.Append(raw); i = end + 1; continue;
                }
                if (visible >= maxVisible) { clipped = true; break; }
                if (c == '[')
                {
                    int end = text.IndexOf(']', i + 1);
                    if (end < 0) return false;
                    output.Append(text, i, end - i + 1); i = end + 1; visible++; continue;
                }
                if (c == '\r' || c == '\n')
                {
                    if (whole) output.Append(c);
                    else if (visible > 0) break;
                    i++; continue;
                }
                int size = Char.IsHighSurrogate(c) && i + 1 < text.Length && Char.IsLowSurrogate(text[i + 1]) ? 2 : 1;
                output.Append(text, i, size); i += size; visible++;
                if (!whole)
                    sentence = sentence || "。！？!?".IndexOf(c) >= 0 || (c == '.' && (i == text.Length || Char.IsWhiteSpace(text[i]) || text[i] == '<' || text[i] == '"'));
            }
            if (clipped) output.Append('…');
            if (whole && stack.Count > 0) return false;
            while (stack.Count > 0) output.Append("</").Append(stack.Pop()).Append('>');
            result = output.ToString();
            return visible > 0;
        }
    }
}
