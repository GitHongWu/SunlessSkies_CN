"""Resolve existing display variants from ParaTranz only. Never invent new lookup keys."""
from collections import Counter, defaultdict
from dataclasses import dataclass, field
import json
from pathlib import Path
import re

from inspect_snapshot import decode_field, digest
from translations import PLATFORMS, RUNTIME_TABLES, align, collect, folder, read_table

# English aliases and fingerprints of reviewed multiline/regex keys, no fallback translations.
RULES = json.loads(Path(__file__).with_suffix(".json").read_bytes())
LINKS = {}
for kind in ("case", "plural"):
    LINKS.update({x: (kind, s) for x, s in RULES[kind].items()})
for x in RULES["marker"]:
    LINKS[x] = "marker", "[ALWAYS]" + x
for x in RULES["vessel"]:
    LINKS[x] = "vessel", "The " + x[4:]
for x in RULES["wreck"]:
    LINKS["The " + x[4:]] = "wreck", x
LINKS["   (Legacy Mode)"] = "mode", "Legacy Mode enabled:"
LEVEL = ("Level: {value1}\nExperience: {value2}/{value3}\nFacets to take: {value4}"
         "\n\n<b><i>Click to view facets</i></b>")
# The February date label uses "Feb". "February" also names a character.
MONTHS = "January Feb March April May June July August September October November December".split()
EVENTS = {"title": ("228170$Name", "5828dcbb6cab05f6df04ed0cb1f3e9bd"),
          "intro": ("228170$Description", "58f69e9bd1e65862048f340f4f7916f4"),
          "body": ("309817$Description", "fa5be3a1594b29ddb41b4dc538da6783")}
LABELS = {"vessel": "机车名", "wreck": "残骸名", "case": "大小写", "plural": "复数",
          "marker": "隐藏标记", "mode": "存档模式", "level": "等级卡片",
          "ambition": "野心卡片", "date": "月份", "branch": "剧情分支", "log": "日志正文",
          "linebreak": "换行符", "escaping": "转义", "special": "转义源词条", "unknown": "来源待查"}


@dataclass
class Plan:
    edits: dict = field(default_factory=lambda: {p: {} for p in PLATFORMS})
    special: set = field(default_factory=set)
    counts: dict = field(default_factory=lambda: {p: Counter() for p in PLATFORMS})
    details: list = field(default_factory=list)

    def report(self):
        return dict(checked=self.counts, items=self.details)

    def fingerprint(self):
        return digest(self.report())

    def summary(self):
        counts = "、".join(f"{p.title()} {sum(v.values())} 条" for p, v in self.counts.items())
        edits = sum(len(v) for v in self.edits.values())
        return f"衍生检查覆盖 {counts}。按平台合计，拟同步 {edits} 条，保留待核对 {len(self.details)-edits} 条。"


def unescape(text):
    return text.replace(r"\r\n", "\n").replace(r"\n", "\n").replace(r"\=", "=")


def consensus(names, direct):
    # Require a whole same-name pair to identify the boundary, never just a common substring.
    prefixes = set()
    for name in names:
        full = direct.get(name)
        if not full:
            return None
        suffix = direct.get("The " + name[4:])
        if suffix and full.endswith(suffix) and full != suffix:
            prefixes.add(full[:-len(suffix)])
    if len(prefixes) == 1:
        prefix = prefixes.pop()
        if all(direct[n].startswith(prefix) and direct[n] != prefix for n in names):
            return prefix


def rule(x, lookup, choices):
    if x in LINKS:
        return LINKS[x]
    h = digest(x)
    for kind in ("linebreak", "escaping", "log"):
        if h in RULES[kind]:
            return kind, lookup.get(RULES[kind][h])
    if h == RULES["level"]:
        return "level", LEVEL
    if h in RULES["date"]:
        month = RULES["date"][h]
        return "date", MONTHS[month - 1]
    if h in RULES["ambition"]:
        return "ambition", RULES["ambition"][h]
    if (1, x) in choices:
        return "branch", x
    return "unknown", x


def verify(current, target, kind, x):
    if kind == "special" and not x.startswith("sr:"):
        align(unescape(x), unescape(target))
    if kind == "log" or (kind == "special" and x.startswith("sr:")):
        header = "<size=75%>${year}年${month}月${day}日</size>\n"
        if not target.startswith(header) or "$" in target[len(header):]:
            raise ValueError("日志日期模板或替换参数已改变")
    if re.search(r"[\u3400-\u9fff]", current) and not re.search(r"[\u3400-\u9fff]", target):
        raise ValueError("译文可能退回英文")
    return align(current, target)


def mode(value, template):
    m = re.fullmatch(r"已启用([^：\n]+模式)：", value)
    if not m or not re.fullmatch(r"   （[^（）\n]+模式）", template):
        raise ValueError("模式名称或括号排版无法核实")
    return "   （" + m[1] + "）"


def render(kind, x, source, pair, event, ship_prefix):
    """Reconstruct both versions to detect local overrides before replacing a display value."""
    if kind == "unknown":
        raise ValueError("无法核实原文来源")
    if kind == "ambition":
        if source == "title":
            old, target = event("title")
        else:
            old, target = ("\n".join(parts) for parts in zip(event("intro"), event("body")))
    else:
        old, target = pair(source, 1 if kind == "branch" else 0)
    if kind in ("vessel", "wreck"):
        last, pre = ship_prefix(x if kind == "vessel" else source)
        if kind == "wreck" and not target.startswith(pre):
            raise ValueError("机车直译名与阵营前缀不符")
        if kind == "vessel":
            old, target = (last or "") + old, pre + target
        else:
            old, target = old.removeprefix(last or ""), target.removeprefix(pre)
    elif kind == "marker":
        if not target.startswith("[ALWAYS]"):
            raise ValueError("缺少隐藏标记")
        old, target = (v.removeprefix("[ALWAYS]") for v in (old, target))
    elif kind in ("escaping", "log"):
        old, target = unescape(old), unescape(target)
    elif kind == "date":
        month = str(RULES["date"][digest(x)])
        if target != month:
            raise ValueError("月份来源与日期规则不一致")
        old, target = ("<size=75%>${year_i}年" + v + "月${day_i}日</size>${newline_i}${body}"
                       for v in (old, target))
    elif kind == "level":
        for i, name in enumerate(("level_i", "xp_i", "next_i", "facets_i"), 1):
            old, target = (v.replace("{value%d}" % i, "${%s}" % name) for v in (old, target))
    elif kind == "mode":
        frame = pair("   (Merciful Mode)")
        old, target = map(mode, (old, target), frame)

    return old, target


def check(after, items):
    plan = Plan()
    choices, _ = collect(after)
    changes = {(i["file"], i["identity"]) for i in items if i["translation"]}
    prior = {(i["file"], i["identity"]): i.get("previous") for i in items if i["translation"]}
    lookup = {digest(x): x for table, x in choices if table == 0}
    special = {lookup[h] for kind in ("log", "escaping") for h in RULES[kind].values() if h in lookup}
    for source in special:
        plan.special.update(ref for _, _, ref in choices[0, source] if ref in changes)

    values = {}
    for slot, rows in choices.items():
        targets = {t for _, t, _ in rows}
        if len(targets) == 1:
            values[slot] = targets.pop()
    direct = {s: v for (table, s), v in values.items() if table == 0}
    ships = defaultdict(set)
    events = {}
    event_keys = {v[0] for v in EVENTS.values()}
    for name, entries in after["files"].items():
        for identity, (key, original, text) in entries.items():
            if name == "NEW/z_shipnames.json" and original[:4] in ("UCE ", "HML "):
                ships[original[:4]].add(original)
            if name == "NEW/events.json" and key in event_keys:
                events[key, digest(original)] = original, text, (name, identity)
    prefixes = {p: consensus(names, direct) for p, names in ships.items()}
    prefix_changes = {p: {ref for s in names for _, _, ref in choices.get((0, s), []) if ref in changes}
                      for p, names in ships.items()}

    for platform in PLATFORMS:
        tables = {i: {k: decode_field(v) for k, (_, v) in read_table(folder(platform) / RUNTIME_TABLES[i]).items()}
                  for i in (0, 1, 3)}
        # A partial rollout can leave the direct names split across two prefixes.
        # Existing derived pairs can prove the old boundary only, never the new prefix.
        previous = {}
        for p, names in ships.items():
            held = {x for x in RULES["vessel"] if x.startswith(p) and x not in names}
            previous[p] = consensus(held, tables[0]) or consensus(names, tables[0])
        for table in (0, 3):
            for x, current in tables[table].items():
                if x == "\u200b":
                    continue
                if x in special:
                    if not any(ref in changes for _, _, ref in choices[0, x]):
                        continue
                    kind, source = "special", x
                elif (0, x) in choices:
                    # A direct translation supersedes its generated form.
                    continue
                else:
                    kind, source = rule(x, lookup, choices)
                label = LABELS[kind]
                plan.counts[platform][label] += 1
                refs, sources, alternatives = set(), set(), set()

                def record(ref):
                    name, identity = ref
                    sources.add(name + "#" + after["files"][name][identity][0])
                    if ref in changes:
                        refs.add(ref)

                def ship_prefix(name):
                    faction = name[:4]
                    pre = prefixes.get(faction)
                    last = previous.get(faction)
                    sources.add(f"{faction.strip()} 阵营前缀 · {len(ships[faction])} 个直译名")
                    if not pre:
                        raise ValueError("前缀不一致或缺少可验证的同名对照")
                    if pre != last:
                        refs.update(prefix_changes[faction])
                    return last, pre

                def pair(key, index=0):
                    slot = index, key
                    for _, _, ref in choices.get(slot, []):
                        record(ref)
                    if slot not in choices:
                        sources.add(key or "原文指纹 " + RULES[kind][digest(x)])
                    if slot not in values:
                        alternatives.update(v for _, v, _ in choices.get(slot, []))
                        raise ValueError("同一原文有多种译法" if slot in choices else "来源被清空或移除")
                    if key not in tables[index]:
                        raise ValueError("本地缺少对应源词条")
                    before = tables[index][key]
                    if key in special and any(prior[ref] != before for ref in refs):
                        raise ValueError("转义源词条与基线译文不一致")
                    return before, values[slot]

                def event(part):
                    row = events.get(EVENTS[part])
                    if not row or not row[1]:
                        raise ValueError("野心卡片来源被清空或原文已变")
                    key, text, ref = row
                    record(ref)
                    if (0, key) not in values and ref in changes:
                        alternatives.update(v for _, v, _ in choices.get((0, key), []))
                        raise ValueError("同一原文有多种译法")
                    return tables[0].get(key, ""), text

                reason = ""
                target = None
                try:
                    old, target = render(kind, x, source, pair, event, ship_prefix)
                    if current == target:
                        continue
                    if old != current:
                        raise ValueError("本地译法或排版与原有来源不同")
                    if not refs:
                        raise ValueError("与快照存在差异，本次没有对应源词条改译")
                    target = verify(current, target, kind, x)
                    if target == current:
                        continue
                    plan.edits[platform][table, x] = target, refs
                except (ValueError, SystemExit) as exc:
                    reason = str(exc)
                plan.details.append(dict(platform=platform, table=RUNTIME_TABLES[table], kind=label, key=x,
                                         alternatives=sorted(alternatives),
                                         sources=sorted(sources), previous=current, proposed=target,
                                         action="保留" if reason else "同步", reason=reason))
    return plan
