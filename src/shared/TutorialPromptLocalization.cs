using System;
using System.Reflection;
using HarmonyLib;
using Rewired;
using TMPro;
using UnityEngine;
using UnityEngine.UI;
#if STEAM
using Il2CppInterop.Runtime.Injection;
using Bindings = Il2CppSystem.Collections.Generic.List<Rewired.ActionElementMap>;
#else
using Bindings = System.Collections.Generic.List<Rewired.ActionElementMap>;
#endif

namespace SunlessSkiesCN.Shared
{
    public sealed class TutorialPromptLocalization : MonoBehaviour
    {
#if STEAM
        public TutorialPromptLocalization(IntPtr pointer) : base(pointer) { }
#endif
        static Func<bool> active;
        static Action<string> log;
        TextMeshProUGUI label;
        bool gamepad;
        string group, translated, rendered;
        Row[] rows;
        Bindings bindings;
        float nextCheck;

        sealed class Row
        {
            public readonly string Child, Action;
            public readonly int Direction;
            public Image Icon;
            public Vector3 Position;
            public string Key;
            public Row(string child, string action, int direction = 0)
            {
                Child = child;
                Action = action;
                Direction = direction;
            }
        }

        static Row[] Controls(string group, bool pad)
        {
            switch (group)
            {
                case "Movement":
                    var thrust = new Row("Thrust", "Move Vertical", 1);
                    var brake = new Row("Brake", "Move Vertical", -1);
                    return pad ? new[] { thrust, brake, new Row("Steer", "Move Horizontal") }
                        : new[] { thrust, brake, new Row("Turn left", "Move Horizontal", -1), new Row("Turn right", "Move Horizontal", 1) };
                case "Dodging": return new[] { new Row("Dodge left", "LateralThrustLeft"), new Row("Dodge right", "LateralThrustRight") };
                case "Cruise control": return new[] { new Row("Cruise", "Cruise") };
                case "Scout": return new[] { new Row("Scout", "Scout") };
                case "Fire": return new[] { new Row("Fire", "Fire1") };
                case "Chart": return new[] { new Row("Icon", "Chart") };
                default: throw new ArgumentException(group);
            }
        }

        public static void Install(Assembly game, Func<bool> translationActive, Action<string> logger)
        {
            active = translationActive;
            log = logger;
#if STEAM
            ClassInjector.RegisterTypeInIl2Cpp<TutorialPromptLocalization>();
#endif
            var harmony = new Harmony("githongwu.sunlessskies.tutorial-prompts");
            Hook(harmony, game, "Skyless.Assets.Code.Skyless.UI.Presenters.ControllerSpecific.InWorldTutorialPrompts",
                "OnEnable", "AfterEnable");
            Hook(harmony, game, "TrackingPrompt", "ShowPromptImmediate", "AfterTrackingPrompt");
        }

        static void Hook(Harmony harmony, Assembly game, string type, string method, string postfix)
        {
            var target = AccessTools.DeclaredMethod(game.GetType(type, true), method, Type.EmptyTypes);
            if (target == null || target.ReturnType != typeof(void)) throw new MissingMethodException(type, method);
            harmony.Patch(target, postfix: new HarmonyMethod(typeof(TutorialPromptLocalization), postfix));
        }

        static void AfterEnable(Component __instance)
        {
            // The presenter switches entire device branches. Inactive branches update when enabled.
            foreach (var device in new[] { "Keyboard & Mouse", "Xbox", "PS4", "Switch" })
                foreach (var group in new[] { "Movement", "Dodging", "Cruise control", "Scout", "Fire" })
                    Attach(__instance.transform.Find(device + "/" + group), group, device != "Keyboard & Mouse");
        }

        static void AfterTrackingPrompt(Component __instance)
        {
            // TrackingPrompt reuses this layout group for both the radial menu and the chart.
            var pool = __instance.transform.Find("Backing/ControllerPrompts");
            if (pool == null) return;
            for (int i = 0; i < pool.childCount; i++)
            {
                var item = pool.GetChild(i);
                if (item.gameObject.activeSelf) Attach(item, "Chart", true);
            }
        }

        static void Attach(Transform root, string group, bool pad)
        {
            try
            {
                if (root == null || root.GetComponent<TutorialPromptLocalization>() != null) return;
                var text = root.Find("Text");
                var label = text == null ? null : text.GetComponent<TextMeshProUGUI>();
                if (label == null) return;
                var rows = Controls(group, pad);
                foreach (var row in rows)
                {
                    var picture = root.Find(row.Child);
                    if (picture == null) return;
                    row.Icon = picture.GetComponent<Image>();
                    if (row.Icon == null || !row.Icon.enabled) return;
                    row.Position = picture.localPosition;
                }
                var layout = root.gameObject.AddComponent<TutorialPromptLocalization>();
                layout.label = label;
                layout.rows = rows;
                layout.group = group;
                layout.gamepad = pad;
            }
            catch (Exception error) { log("Tutorial setup failed for " + group + ": " + error.Message); }
        }

        static string KeyName(ActionElementMap binding)
        {
            string name = binding.elementIdentifierName;
            if (String.IsNullOrEmpty(name)) return null;
            if (binding.hasModifiers)
            {
                if (binding.modifierKey3 != ModifierKey.None) name = binding.modifierKey3 + "+" + name;
                if (binding.modifierKey2 != ModifierKey.None) name = binding.modifierKey2 + "+" + name;
                if (binding.modifierKey1 != ModifierKey.None) name = binding.modifierKey1 + "+" + name;
            }
            return name.Replace('<', '＜').Replace('>', '＞');
        }

        // Thrust/brake and left/right share actions. A full stick axis supplies both signs,
        // while a pair of buttons must be selected by contribution, independent of map order.
        string SelectBinding(Row row)
        {
            string left = null, right = null;
            for (int i = 0; i < bindings.Count; i++)
            {
                var binding = bindings[i];
                string name = KeyName(binding);
                if (name == null) continue;
                if (row.Direction == 0 && row.Child != "Steer") return name;
                if (binding.elementType == ControllerElementType.Axis && binding.axisRange == AxisRange.Full)
                {
                    if (row.Direction == 0) return name;
                    return name + ((row.Direction > 0) != binding.invert ? " +" : " −");
                }
                int sign = binding.axisContribution == Pole.Positive ? 1 : -1;
                if (row.Direction == sign) return name;
                if (sign < 0 && left == null) left = name;
                if (sign > 0 && right == null) right = name;
            }
            if (row.Child == "Steer" && (left != null || right != null))
                return (left ?? "未绑定") + " / " + (right ?? "未绑定");
            return null;
        }

        string ReadBinding(Player player, Row row)
        {
            if (player == null) return null;
            var controllers = player.controllers;
            var maps = controllers.maps;
            if (bindings == null) bindings = new Bindings();
            bindings.Clear();
            if (gamepad)
            {
                var joystick = controllers.GetLastActiveController(ControllerType.Joystick);
                if (joystick != null) maps.GetElementMapsWithAction(joystick, row.Action, true, bindings);
                else maps.GetElementMapsWithAction(ControllerType.Joystick, row.Action, true, bindings);
            }
            else
            {
                maps.GetElementMapsWithAction(ControllerType.Keyboard, row.Action, true, bindings);
                string keyboard = SelectBinding(row);
                if (keyboard != null) return keyboard;
                bindings.Clear();
                maps.GetElementMapsWithAction(ControllerType.Mouse, row.Action, true, bindings);
            }
            return SelectBinding(row) ?? "未绑定";
        }

        static bool UseIcon(string sprite, string key)
        {
            if (key == null) return true;
            if (String.IsNullOrEmpty(sprite)) return false;
            if (sprite.EndsWith("@1x", StringComparison.Ordinal)) sprite = sprite.Substring(0, sprite.Length - 3);
            if (sprite.StartsWith("key_", StringComparison.Ordinal)) sprite = sprite.Substring(4);
            if (sprite.StartsWith("Button ", StringComparison.Ordinal)) sprite = sprite.Substring(7);
            if (String.Equals(sprite, key, StringComparison.OrdinalIgnoreCase)) return true;
            switch (sprite)
            {
                case "mouse_left": return key == "Left Mouse Button" || key == "Left Button" || key == "Mouse 0";
                case "Left Stick": return key == "Left Stick X" || key == "Left Stick Horizontal";
                case "D-Right": return key == "D-Pad Right";
                case "View (Back)": return key == "View" || key == "Back";
                default: return false;
            }
        }

        bool IsTranslated(string text)
        {
            if (String.IsNullOrEmpty(text)) return false;
            if (group == "Chart") return text == "打开航图";
            if (group == "Scout") return text.StartsWith("按 ", StringComparison.Ordinal);
            if (text[0] < '\u4e00' || text[0] > '\u9fff') return false;
            int count = 1;
            foreach (char c in text) if (c == '\n') count++;
            return count == rows.Length;
        }

        static string InsertKey(string text, string group, int line, string key)
        {
            string hint = "【" + key + "】";
            if (group == "Scout")
            {
                int end = 1;
                while (end < text.Length && text[end] == ' ') end++;
                return "按" + hint + text.Substring(end);
            }
            if (group == "Chart") return hint + text;
            int index = 0;
            for (int i = 0; i < line; i++) index = text.IndexOf('\n', index) + 1;
            int stop = text.IndexOf('\n', index);
            if (stop < 0) stop = text.Length;
            if (stop > index && text[stop - 1] == '\r') stop--;
            return text.Insert(stop, hint);
        }

        // The in-world label and its images are unscaled siblings. Use the rendered glyphs
        // for the baseline of each row instead of assuming the original English line pitch.
        bool PlaceIcons()
        {
            if (group == "Chart") return true; // Native HorizontalLayoutGroup owns this position.
            if (label.havePropertiesChanged || label.textInfo.characterCount == 0) label.ForceMeshUpdate();
            var info = label.textInfo;
            if (info.lineCount < rows.Length) return false;
            var chars = info.characterInfo;
            var lines = info.lineInfo;
            var origin = label.rectTransform.localPosition;
            float previousBottom = Single.PositiveInfinity;
            for (int i = 0; i < rows.Length; i++)
            {
                var row = rows[i];
                if (!row.Icon.enabled) continue;
                var line = lines[i];
                int first = line.firstCharacterIndex, last = line.lastVisibleCharacterIndex;
                if (first < 0 || last < first || last >= info.characterCount || !chars[first].isVisible) return false;
                var rect = row.Icon.rectTransform;
                var pos = row.Position;
                pos.y = origin.y + (chars[first].topRight.y + chars[first].bottomLeft.y) * .5f;
                if (pos.y + rect.rect.height * .5f > previousBottom) return false;
                previousBottom = pos.y - rect.rect.height * .5f;
                if (group == "Scout")
                {
                    int next = first + 1;
                    while (next <= last && chars[next].character == ' ') next++;
                    if (next > last || chars[first].character != '按' || !chars[next].isVisible) return false;
                    float left = chars[first].topRight.x, right = chars[next].bottomLeft.x;
                    if (right - left < rect.rect.width + 2f) return false;
                    pos.x = origin.x + (left + right) * .5f;
                }
                else
                {
                    float edge = origin.x + chars[last].topRight.x;
                    pos.x = Math.Max(pos.x, edge + 3f + rect.rect.width * .5f);
                }
                if (rect.localPosition != pos) rect.localPosition = pos;
            }
            return true;
        }

        void Render(bool textOnly)
        {
            rendered = translated;
            for (int i = 0; i < rows.Length; i++)
            {
                var row = rows[i];
                var sprite = row.Icon.sprite;
                bool show = row.Key == null || (!textOnly && UseIcon(sprite == null ? null : sprite.name, row.Key));
                if (group == "Chart") row.Icon.gameObject.SetActive(show);
                else row.Icon.enabled = show;
                if (!show)
                {
                    rendered = InsertKey(rendered, group, i, row.Key);
                }
            }
            if (label.text != rendered) label.text = rendered;
        }

        void LateUpdate()
        {
            if (label == null || Time.unscaledTime < nextCheck) return;
            nextCheck = Time.unscaledTime + .25f;
            try
            {
                string current = label.text;
                bool changed = rendered == null || current != rendered;
                string source = changed ? current : translated;
                if (!IsTranslated(source) || !active())
                {
                    Restore();
                    return;
                }
                var player = ReInput.isReady ? ReInput.players.GetPlayer(0) : null;
                foreach (var row in rows)
                {
                    string key = ReadBinding(player, row);
                    if (row.Key != key) changed = true;
                    row.Key = key;
                }
                if (changed)
                {
                    translated = source;
                    Render(false);
                }
                if (!PlaceIcons()) Render(true);
            }
            catch (Exception error)
            {
                enabled = false;
                log("Tutorial layout disabled for " + group + ": " + error.Message);
            }
        }

        void Restore()
        {
            if (rendered == null) return;
            if (label != null && label.text == rendered && rendered != translated) label.text = translated;
            rendered = null;
            foreach (var row in rows)
            {
                if (row.Icon == null) continue;
                if (group == "Chart") row.Icon.gameObject.SetActive(true);
                else
                {
                    row.Icon.rectTransform.localPosition = row.Position;
                    row.Icon.enabled = true;
                }
            }
        }

        void OnDisable()
        {
            nextCheck = 0;
            Restore();
        }
    }
}
