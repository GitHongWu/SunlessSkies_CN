"""Merge only reviewed source deltas into the two independent XUnity installations."""
import base64
from collections import Counter, defaultdict
import json
from pathlib import Path
import re

from inspect_snapshot import INDEX, TAG, decode_field, fingerprints, require, tokens

PLATFORMS = ("steam", "epic")
TABLES = ("Text/ui.txt", "qvd-branches.txt", "qvd-context.txt")
RUNTIME_TABLES = (*TABLES, "Text/display-compatibility.txt")
# XUnity ignores this comment. Keep patch-only overrides at the end of qvd-context.
TEMPORARY = "// Temporary context translations pending ParaTranz"
ALIASES = json.loads(INDEX.with_name("aliases.json").read_bytes())
# Keep a prompt's own translation without embedding the translator's key binding.
PROMPT = re.compile(r"(\[<#FFD27C>[^<>\r\n]{1,256}</color>\]) ([^<>\[\]{}\r\n]{1,512})")
PROMPT_PREFIX = "[<#FFD27C>{value1}</color>] "
BREAK = re.compile(r"\r\n|\r|\n")
STRUCTURED = re.compile(r'^\s*\{\s*"')


def folder(platform):
    return Path(f"patch-{platform}/BepInEx/Translation/zh")


def encode(text):
    value = (text.replace("\\", "\\\\").replace("/", r"\u002F").replace("%", r"\u0025")
             .replace("=", r"\=").replace("\r", r"\r").replace("\n", r"\n").replace("\t", r"\t"))
    value = re.sub(r"^ +| +$", lambda m: r"\u0020" * len(m[0]), value)
    require(decode_field(value) == text, "XUnity 转义往返失败。")
    return value


def align(source, target):
    require(target.strip() and "\0" not in target + source, "空译文或非法字符。")
    require(tokens(source) == tokens(target), "占位符或参数不同。")
    require(TAG.findall(source) == TAG.findall(target), "富文本标签不同。")
    breaks = BREAK.findall(source)
    require(len(breaks) == len(BREAK.findall(target)), "换行数量不同。")
    endings = iter(breaks)
    return BREAK.sub(lambda _: next(endings), target)


def leaves(source, target, path=()):
    if isinstance(source, dict):
        for name, child in source.items():
            yield from leaves(child, target.get(name) if isinstance(target, dict) else None, path + (name,))
    elif isinstance(source, str) and source.strip():
        yield path, source, target if isinstance(target, str) else ""


def format_tree(source, target):
    if isinstance(source, dict):
        require(isinstance(target, dict) and source.keys() == target.keys(), "分支键不同。")
        return {k: format_tree(source[k], v) for k, v in target.items()}
    if isinstance(source, str) and source.strip():
        require(isinstance(target, str), "分支译文类型异常。")
        return align(source, target)
    require(source == target, "分支结构不同。")
    return target


def mappings(name, key, source, text, changed):
    alias = ALIASES.get(name, {}).get(key)
    if alias and source == alias["display"]:
        source = alias["game"]
        if "\r\n" in source:
            text = text.replace(r"\r\n", "\r\n")
    event = name in ("NEW/events.json", "2.0.7.0/events.json")
    if event and key.endswith("$ExoticEffects") and source.startswith("[MOVE_TO_REGION],"):
        # The game splits on an ASCII comma and passes the region ID to Warp.
        text = source
    lookup = key + ":" + source if event and re.fullmatch(r"\d+\$Teaser", key) else source
    prompt = PROMPT.fullmatch(lookup)
    if prompt:
        binding, action = prompt.groups()
        if not text.startswith(binding):
            return
        label = text[len(binding):].lstrip(" ")
        if not label.strip() or label == action or re.search(r"[<>\[\]{}\r\n]", label):
            return
        if changed:
            label = align(action, label)
        yield 0, PROMPT_PREFIX + action, PROMPT_PREFIX + label
        return
    if changed:
        require(source.strip() and not source.lstrip().startswith(("r:", "sr:", "#", "//")),
                "特殊规则须单独审核。")
    if not STRUCTURED.match(source):
        value = align(source, text) if changed else text
        yield 0, lookup, value
        if event and re.fullmatch(r"\d+\$Description", key):
            # Keep the shared lookup for displays without the event ID.
            yield 0, key + ":" + source, value
        return
    original, translated = json.loads(source), json.loads(text)
    if changed:
        formatted = format_tree(original, translated)
        if formatted != translated:
            translated = formatted
            text = json.dumps(formatted, ensure_ascii=False, separators=(",", ":"))
    yield 0, lookup, text
    for path, src, dst in leaves(original, translated):
        if not dst.strip():
            continue
        src, dst = (v.replace("\r\n", "\n") for v in (src, dst))
        yield 1, src, dst
        if len(path) == 2 and key.endswith("$VariableDescriptionText"):
            yield 2, key.split("$")[0] + "(" + path[0] + ")\t" + src, dst
        elif len(path) == 1 and key.endswith(("$LevelDescriptionText", "$ChangeDescriptionText",
                                              "$DescendingChangeDescriptionText")):
            yield 2, key + "\t" + src, dst


def collect(after, changes=()):
    choices = defaultdict(list)
    affected = set()
    for name, entries in after["files"].items():
        priority = 0 if name.startswith("2.0.7.0/") else 1 if name.startswith("NEW/") else 2
        for identity, (key, source, text) in entries.items():
            if not text:
                continue
            ref = name, identity
            try:
                rows = list(mappings(name, key, source, text, ref in changes))
            except (ValueError, SystemExit) as error:
                if ref in changes:
                    raise SystemExit(f"{name} · {identity} 导入失败，请复核格式。{error}") from None
                continue
            for table, lookup, value in rows:
                slot = table, lookup
                choices[slot].append((priority, value, ref))
                if ref in changes:
                    affected.add(slot)
    return choices, affected


def candidates(after, changes):
    choices, affected = collect(after, changes)
    selected = {}
    skipped = set()
    for slot in sorted(affected):
        rows = choices[slot]
        best = min(p for p, _, _ in rows)
        values = {v for p, v, _ in rows if p == best}
        refs = {ref for p, _, ref in rows if p == best and ref in changes}
        if len(values) == 1 and refs:
            selected[slot] = (values.pop(), refs)
        else:
            skipped.update(ref for _, _, ref in rows if ref in changes)
    return selected, skipped


def read_table(path, temporary=None):
    rows = {}
    local = False
    for raw in path.read_text(encoding="utf-8").split("\n"):
        if not raw:
            continue
        if raw == TEMPORARY:
            require(path.name == TABLES[2] and not local, f"{path} 临时补译分区异常。")
            local = True
            continue
        left, right = re.split(r"(?<!\\)=", raw, maxsplit=1)
        key = decode_field(left)
        require(key not in rows, f"{path} 中存在重复映射。")
        rows[key] = left, right
        if local and temporary is not None:
            temporary.add(key)
    return rows


def merge(platform, selected):
    used = set()
    previous_branches = {}
    for table, name in enumerate(RUNTIME_TABLES):
        path = folder(platform) / name
        temporary = set()
        rows = read_table(path, temporary)
        edits = {}
        retired = False
        if name == "qvd-branches.txt":
            previous_branches = rows.copy()
        for (idx, key), (value, refs) in selected.items():
            if idx != table:
                continue
            if table == 0 and key not in rows and re.match(r"^\d+\$Description:", key):
                # Only add a new scoped row if the generic import cannot serve it.
                # Existing rows must still track later edits, including convergence.
                common = selected.get((0, key.split(":", 1)[1]))
                if common and common[0] == value:
                    continue
            # Only an unambiguous translation in this exact context may replace a
            # temporary one. An unrelated edit in the same JSON can re-emit the
            # original bad generic translation (e.g. the lark at water level 60).
            if key in temporary:
                src = key.split("\t", 1)[1]
                require(re.search(r"[\u3400-\u9fff]", value), "临时补译不能替换为非中文，请复核。")
                previous = decode_field(previous_branches[src][1]) if src in previous_branches else None
                if value == previous and value != decode_field(rows[key][1]):
                    continue
                temporary.remove(key)
                retired = True
                used.update(refs)
                common = selected.get((1, src))
                if value == (common[0] if common else previous):
                    del rows[key]
                    continue
            if table == 2 and key not in rows:
                common = selected.get((1, key.split("\t", 1)[1]))
                if common and common[0] == value:
                    continue
            if key in rows:
                left, old = rows[key]
                current = decode_field(old)
                if value == current or (STRUCTURED.match(key) and json.loads(value) == json.loads(current)):
                    continue
                require(not (key == value and re.search(r"[\u3400-\u9fff]", current)),
                        "检测到中文译文退回英文，需复核。")
            else:
                left = encode(key)
                if table == 2:
                    left = left.replace(r"\t", "\t", 1)
            rows[key] = left, encode(value)
            edits[key] = value
            used.update(refs)
        if edits or retired:
            lines = [a + "=" + b for k, (a, b) in rows.items() if k not in temporary]
            if temporary:
                lines.append(TEMPORARY)
                lines.extend(a + "=" + b for k, (a, b) in rows.items() if k in temporary)
            path.write_bytes(("\n".join(lines) + "\n").encode())
            remaining = set()
            saved = read_table(path, remaining)
            require(saved.keys() == rows.keys() and remaining == temporary
                    and all(decode_field(saved[k][1]) == v for k, v in edits.items()),
                    f"{path} 回读不一致。")
    return used


def rebuild_index(after, date):
    evidence = {}
    conflicts = set()

    def add(key, original, text, origin):
        if STRUCTURED.match(original):
            try:
                original = json.loads(original)
                text = json.loads(text or "{}")
            except ValueError:
                text = None
        seen = {}
        for path, source, value in leaves(original, text):
            slot = path[:-1], source
            if path and value.strip() and seen.setdefault(slot, value) != value:
                conflicts.add((key, slot))
            item = evidence.setdefault(source, [False, []])
            item[0] |= bool(value.strip() and value != source)
            ref = origin + "#" + key + "".join("/" + part for part in path)
            refs = item[1]
            if ref in refs:
                continue
            # Prefer the matching review over older exports only for conflicting levels.
            if (key, slot) in conflicts and "/translation-conflict/" in origin:
                refs.append(ref)
                refs.sort(key=lambda r: not (r.startswith("ParaTranz:") or "/translation-conflict/" in r))
                del refs[6:]
            elif len(refs) < 6:
                refs.append(ref)

    for name, entries in sorted(after["files"].items()):
        for row in entries.values():
            add(*row, f"ParaTranz:{date}:{name}")
    for file in sorted(Path("translation-source").rglob("*.json"), reverse=True):
        if file.parent.name in {"NEW", "2.0.7.0", "2.0.7.0-Addenda", "translator-delta", "delta"} or \
                file.parent.name.startswith("map-tooltip-delta-"):
            for row in json.loads(file.read_bytes()):
                # Keep export references without treating local translations as ParaTranz evidence.
                add(row["key"], row["original"], None, file.as_posix())

    def b64(text):
        return base64.b64encode(text.encode()).decode("ascii")

    lines = [f"# ParaTranz {date}; reviewed repository exports; generated by translations.py"]
    for source, (translated, refs) in sorted(evidence.items()):
        lines.append("\t".join(("T" if translated else "E", b64(source), b64("\n".join(refs)))))
    data = ("\n".join(lines) + "\n").encode()
    for platform in PLATFORMS:
        (folder(platform) / "missing-translation-index.tsv").write_bytes(data)


def update(after, date, items, plan=None):
    from derived import check
    if plan is None:
        plan = check(after, items)
    changes = {(i["file"], i["identity"]) for i in items if i["translation"]}
    selected, skipped = candidates(after, changes - plan.special)
    used = [merge(p, selected) for p in PLATFORMS]
    require(all(used) or not any(used), "仅一个平台有实际更新，请复核。")
    # A verified variant can be platform-specific even when its source is shared.
    for p, refs in zip(PLATFORMS, used):
        if plan.edits[p]:
            require(plan.edits[p].keys().isdisjoint(selected), "衍生项与直译更新重叠。")
            refs.update(merge(p, plan.edits[p]))
    actual = set.union(*used)
    if actual:
        rebuild_index(after, date)
        baseline = dict(date=date, files=fingerprints(after), stages=after["stages"])
        # Match the compact [key, fingerprint] rows of the existing index.
        data = json.dumps(baseline, ensure_ascii=False, indent=1, sort_keys=True)
        data = re.sub(r'\[\n    (".*"),\n    ("[0-9a-f]*")\n   \]', r'[\1, \2]', data)
        require(json.loads(data) == baseline, "基线回读失败。")
        INDEX.write_bytes((data + "\n").encode())
    return Counter(name for name, _ in actual), len(skipped), len(items) - len(changes)
