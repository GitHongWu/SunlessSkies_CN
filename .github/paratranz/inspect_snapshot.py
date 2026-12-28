"""Public ParaTranz 5731 comparison with an in-run GitHub approval gate."""
from collections import Counter
import difflib
import hashlib
import html
import itertools
import json
import os
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
import re
import subprocess
import sys
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
import zipfile

BASE = "https://paratranz.cn/api/projects/5731/artifacts"
TEMP = Path(os.environ.get("RUNNER_TEMP", "."))
INDEX = Path(__file__).with_name("baseline.json")


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def summary(message):
    with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as out:
        print(message, file=out)


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def fetch(approved=False):
    token = os.environ.get("PARATRANZ_TOKEN", "").strip()
    require(token, "缺少仓库密钥 PARATRANZ_TOKEN。")
    opener = urllib.request.build_opener(NoRedirect)
    headers = {"Authorization": "Bearer " + token}
    try:
        if approved:
            number = int(os.environ["EXPORT_ID"])
            require(number > 0, "缺少已审批的导出编号。")
        else:
            with opener.open(urllib.request.Request(BASE + "/latest", headers=headers), timeout=30) as r:
                meta = json.loads(r.read(65536))
            require(meta is not None, "暂无导出包，无法比较。")
            number = meta["id"]
            require(meta["project"] == 5731 and type(number) is int and number > 0, "项目或导出 ID 异常。")
            created = datetime.fromisoformat(meta["createdAt"].replace("Z", "+00:00"))
            require(created.tzinfo, "缺少导出时间的时区。")
            date = created.astimezone(timezone(timedelta(hours=8))).date()
        request = urllib.request.Request(f"{BASE}/download?id={number}", headers=headers)
        try:
            response = opener.open(request, timeout=60)
        except urllib.error.HTTPError as redirect:
            if redirect.code != 302:
                raise
            url = urllib.parse.urljoin(BASE + "/download", redirect.headers["Location"])
            target = urllib.parse.urlsplit(url)
            host = target.hostname or ""
            require(target.scheme == "https" and target.port in (None, 443)
                    and not target.username and not target.password
                    and (host == "paratranz.cn" or host.endswith(".paratranz.cn")),
                    "导出地址不在已核准域名内，请私下核对下载域名。")
            response = opener.open(url, timeout=60)  # Do not forward Authorization.
        with response:
            raw = response.read(32 * 1024**2 + 1)
        require(len(raw) <= 32 * 1024**2, "压缩包过大。")
        checksum = hashlib.sha256(raw).hexdigest()
        if approved:
            require(checksum == os.environ["EXPORT_SHA"], "导出内容与审核时不一致，请重新检测。")
        else:
            with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as output:
                print(f"export_sha={checksum}\nexport_date={date}", file=output)
        (TEMP / "snapshot.zip").write_bytes(raw)
        (TEMP / "export-id").write_text(str(number), encoding="ascii")
    except urllib.error.HTTPError as exc:
        message = {401: "请检查 PARATRANZ_TOKEN。", 403: "请检查项目下载权限。",
                   429: "请求过于频繁，请稍后重试。"}.get(exc.code, "请稍后重试。")
        raise SystemExit(f"下载失败 HTTP {exc.code}，{message}") from None


def digest(value):
    data = json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode()
    return hashlib.sha256(data).hexdigest()[:32]


def snapshot(source):
    files = {}
    stages = []
    with zipfile.ZipFile(source) as archive:
        entries = archive.infolist()
        require(len(entries) <= 2000 and sum(e.file_size for e in entries) <= 256 * 1024**2,
                "导出包超限。")
        for entry in entries:
            name = entry.filename
            if not (name.startswith("utf8/") and name.endswith(".json")):
                continue
            name = name[5:]
            require(name not in files and re.fullmatch(r"[\w ./()-]{1,200}", name)
                    and not {"", ".", ".."}.intersection(name.split("/")), "路径异常或重复。")
            rows = json.loads(archive.read(entry))
            require(isinstance(rows, list), "文件格式不符。")
            files[name] = {}
            for row in rows:
                key, original, target, stage = (row[k] for k in ("key", "original", "translation", "stage"))
                require(isinstance(key, str) and isinstance(original, str)
                        and (target is None or isinstance(target, str)) and type(stage) is int,
                        "词条字段类型异常。")
                identity = digest([key, original])
                require(identity not in files[name], "同文件出现重复词条。")
                files[name][identity] = (key, original, target if target and target.strip() else "")
                stages.append([name, identity, stage])
    require(stages, "缺少 utf8 词条。")
    return {"files": files, "stages": digest(sorted(stages)),
            "reviewed": sum(row[2] in (5, 9) for row in stages)}


def fingerprints(snapshot):
    return {name: {i: [key, digest(t) if t else ""] for i, (key, _, t) in rows.items()}
            for name, rows in snapshot["files"].items()}


def decode_field(value):
    def unescape(match):
        code = match[1]
        if code.startswith("u"):
            return chr(int(code[1:], 16))
        return {"r": "\r", "n": "\n", "t": "\t"}.get(code, code)
    return re.sub(r"\\(u[\da-fA-F]{4}|[\\rn=t])", unescape, value)


def previous_texts(wanted):
    # Only display exact baseline matches. Platform-specific edits may differ.
    found = {}
    for platform in ("steam", "epic"):
        if not wanted:
            break
        path = Path(f"patch-{platform}/BepInEx/Translation/zh/Text/ui.txt")
        with path.open(encoding="utf-8-sig") as lines:
            for line in lines:
                pair = re.split(r"(?<!\\)=", line.rstrip("\r\n"), maxsplit=1)
                if len(pair) == 2:
                    value = decode_field(pair[1])
                    fingerprint = digest(value)
                    if fingerprint in wanted:
                        found[fingerprint] = value
                        wanted.remove(fingerprint)
                        if not wanted:
                            return found
    return found


def compare(before, after):
    current = fingerprints(after)
    changes, items = {}, []
    for name in sorted(before["files"].keys() | current.keys()):
        old = before["files"].get(name, {})
        new = current.get(name, {})
        counts = [0, 0]
        for identity in sorted(old.keys() | new.keys()):
            old_key, previous = old.get(identity, (None, ""))
            key, target = new.get(identity, (old_key, ""))
            if previous == target:
                continue
            original, text = None, None
            if identity in new:
                _, original, text = after["files"][name][identity]
            if target:
                kind = "改译" if previous else "新增"
                counts[0] += 1
            else:
                kind = "清空" if identity in new else "移除"
                counts[1] += 1
            items.append(dict(file=name, key=key, identity=identity, kind=kind,
                              original=original, previous_hash=previous, translation=text))
        if any(counts):
            changes[name] = counts
    items.sort(key=lambda row: (row["file"], row["key"], row["identity"]))
    texts = previous_texts({i["previous_hash"] for i in items if i["previous_hash"]})
    for item in items:
        item["previous"] = texts.get(item.pop("previous_hash"))
    return changes, items, before["files"] != current


# Keep the source change kind and the reviewer's classification separate.
CATEGORIES = ("新增", "文字", "标点", "格式", "移除", "清空", "待核对")
TOKEN = re.compile(
    r"\[(?:[A-Za-z_]\w*:[^\]\r\n]+|[A-Z][A-Z_0-9]*|gendertitle|genderdescription|"
    r"genderdescriptionsimple|he|his|him|Actor|CharacterName)\]|\$?\{\w+(?:,[+-]?\d+)?(?::[^{}]+)?\}|\$\d+")
TAG = re.compile(r"</?(?:[a-z][\w-]*|#[0-9a-f]+)(?=[\s>/=])[^<>\r\n]*>", re.I)
SPACE = {" ": "␠", "\t": "⇥", "\n": "↵LF", "\r": "↵CR", "\r\n": "↵CRLF",
         "\u00a0": "⍽", "\u3000": "␠全角", "\u200b": "⟦零宽空格⟧"}
LONG = 120
CONTEXT = 30


def tokens(text):
    # The game adapter accepts both forms of the completion marker.
    return Counter(TOKEN.findall(text.replace("[完成]", "[COMPLETE]").replace("[complete]", "[COMPLETE]")))


def classify(item):
    old, new = item["previous"], item["translation"]
    source = item["original"]
    risks = []
    if source is not None and new:
        if tokens(source) != tokens(new):
            risks.append("占位符或参数与原文不一致")
        if TAG.findall(source) != TAG.findall(new):
            risks.append("富文本标签或属性与原文不一致")
    category = item["kind"]
    if category == "改译":
        if old is None:
            return "待核对", risks

        def plain(value):
            return re.sub(r"[\s\u200b]+", "", TAG.sub("", value))

        def letters(value):
            return "".join(c for c in value if not unicodedata.category(c).startswith("P"))

        a, b = plain(old), plain(new)
        if a == b:
            category = "格式"
        elif letters(a) == letters(b):
            category = "标点"
        else:
            category = "文字"
    return category, risks


def field(text, *, changed=False):
    # Keep user text inside a raw HTML block, even across paragraph breaks.
    text = html.escape(text).replace("@", "&#64;")
    if changed:
        return re.sub(r"\r\n|[\s\u200b]", lambda m: SPACE.get(m[0], f"U+{ord(m[0][0]):04X}"), text)
    # Ordinary HTML collapses indentation and repeated spaces in the full text.
    text = re.sub(r"(?m)^ +| {2,}| +(?=\r?$)", lambda m: "&nbsp;" * len(m[0]), text)
    return re.sub(r"\r\n?|\n", "<br>", text.replace("\t", "&nbsp;" * 4))


def highlighted(text, group, side):
    pieces = []
    tag = "del" if side == 1 else "ins"
    if group[0][side]:
        pieces.append("…")
    for op in group:
        value = text[op[side]:op[side + 1]]
        if op[0] == "equal":
            pieces.append(field("".join(value)))
        elif value:
            if len(value) > LONG:
                omitted = len(value) - 2 * CONTEXT
                value = value[:CONTEXT] + [f"…（省略{omitted}字）…"] + value[-CONTEXT:]
            pieces.append(f"<{tag}><strong>{field(''.join(value), changed=True)}</strong></{tag}>")
    if group[-1][side + 1] < len(text):
        pieces.append("…")
    return "".join(pieces)


def paragraph(label, value):
    return f"<p><strong>{label}</strong><br>{value}</p>"


def risk_summary(item):
    source, target = item["original"], item["translation"]
    lines = ["<strong>⚠️ " + "；".join(item["risks"]) + "</strong>"]
    original, translated = tokens(source), tokens(target)
    if original != translated:
        for label, diff in (("仅原文", original - translated), ("仅新译", translated - original)):
            if diff:
                values = [f"<code>{field(token)}</code>" + (f" × {n}" if n > 1 else "")
                          for token, n in diff.items()]
                lines.append(label + "　" + "、".join(values))
    for a, b in itertools.zip_longest(TAG.findall(source), TAG.findall(target)):
        if a != b:
            lines.append(f"首处标签差异　原文 <code>{field(a or '无')}</code>　新译 <code>{field(b or '无')}</code>")
            break
    return "<p>" + "<br>".join(lines) + "</p>"


def entry_details(n, item):
    old, new, source = item["previous"], item["translation"], item["original"]
    fields = [("原文", source), ("旧译", old), ("新译", new)]
    long = any(len(value or "") > LONG for _, value in fields)
    parts = []
    if item["risks"]:
        parts.append(risk_summary(item))
    if source is None:
        parts.append(f"<p>原文已移除 · 词条指纹 <code>{item['identity']}</code></p>")
    elif not long:
        parts.append(paragraph("原文", field(source)))

    count = ""
    if old and new:
        # Treat CRLF as a unit so a change to LF remains visible on both sides.
        left, right = (re.findall(r"\r\n|.", t, re.S) for t in (old, new))
        length = max(len(left), len(right))
        matcher = difflib.SequenceMatcher(None, left, right, autojunk=length > 8192)
        groups = list(matcher.get_grouped_opcodes(CONTEXT if length > LONG else LONG))
        edits = sum(op[0] != "equal" for group in groups for op in group)
        count = f" · {edits} 处"
        for index, group in enumerate(groups, 1):
            if len(groups) > 1:
                parts.append(f"<p><strong>片段 {index} / {len(groups)}</strong></p>")
            parts.append(paragraph("旧译", highlighted(left, group, 1)))
            parts.append(paragraph("新译", highlighted(right, group, 3)))
    else:
        if not old and item["kind"] != "新增":
            parts.append("<p>未找到与基线完全匹配的旧译，无法逐字比较。</p>")
        for label, value in fields[1:]:
            if value:
                parts.append(paragraph(label, field(value[:LONG]) + ("…" if len(value) > LONG else "")))
    if long:
        full = "".join(paragraph(label, field(value)) for label, value in fields if value)
        parts.append(f"<details><summary>展开完整原文及译文</summary>{full}</details>")
    path = f"<code>{field(item['file'])}</code> · " if item["risks"] else ""
    title = f"{n}. {path}<code>{field(item['key'])}</code> · {item['category']}{count}"
    rows = "".join(f"<tr><td>{part}</td></tr>" for part in parts)
    return (f'<table><thead><tr><th scope="col">{title}</th></tr></thead>'
            f"<tbody>{rows}</tbody></table>")


def details(items):
    result = []
    for name, rows in itertools.groupby(items, key=lambda row: row["file"]):
        entries = list(rows)
        body = "\n".join(entry_details(n, item) for n, item in enumerate(entries, 1))
        result.append(f"<details><summary>{html.escape(name)} · {len(entries)} 条</summary>\n{body}\n</details>")
    return "\n\n".join(result)


MODES = {"dry-run": "Dry Run", "review": "译文审核", "weekly": "每周检测"}
ENVIRONMENT = "paratranz-review"
REVIEWER = 35793701


def html_report(report, stats, body, priority):
    # Use the same escaped tables as the Actions summary. Only the standalone file needs CSS.
    title = f"{MODES[report['mode']]} · 导出 {report['export']} · 源词条变化 {len(report['items'])} 条"
    status = ("审批通过后会自动提交有效更新并正式发布，核对两个安装包后设为 Latest" if report["applicable"]
              else "本次仅审核，不写入仓库")
    styles = """
body { max-width: 980px; margin: 28px auto; padding: 0 20px; color: #1f2328;
       font: 16px/1.65 -apple-system, BlinkMacSystemFont, "Segoe UI", "Microsoft YaHei", sans-serif;
       overflow-wrap: anywhere; }
h1 { font-size: 24px; margin: 6px 0 12px; }
h2 { font-size: 19px; margin: 18px 0 8px; }
.risks h2 { color: #8a4600; }
.risks th { background: #fff8e6; }
header { padding-bottom: 12px; border-bottom: 1px solid #d1d9e0; }
header p { margin: 8px 0; }
small { color: #59636e; }
a, td summary { color: #0969da; }
summary { cursor: pointer; font-weight: 600; }
body > details { margin: 16px 0; font-size: 17px; }
table { width: 100%; table-layout: fixed; border-collapse: collapse; margin: 12px 0 22px; font-size: 16px; }
th, td { border: 1px solid #d1d9e0; padding: 10px 16px; text-align: left; vertical-align: top;
         white-space: normal; overflow-wrap: anywhere; }
th { font-size: 15px; background: #f1f4f7; }
code { font: 600 14px ui-monospace, Consolas, monospace; }
tbody tr:nth-child(even) { background: #f6f8fa; }
td p { margin: 0; }
td summary, td p > strong:first-child { font-size: 14px; }
td details p { margin-top: 12px; }
ins { text-underline-offset: 3px; }
@media (max-width: 600px) {
  body { margin: 16px auto; padding: 0 12px; }
  h1 { font-size: 20px; } table { font-size: 15px; } th, td { padding: 9px 11px; }
}
"""
    return f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>ParaTranz · {title}</title><style>{styles}</style></head>
<body><header>
<small><a href="https://github.com/GitHongWu/SunlessSkies_CN/actions/runs/{report['run']}">查看本次运行</a>
 · 对比 {html.escape(report['baseline'])} 快照 · {status}</small>
<h1>{title}</h1>
<p>{html.escape(stats)}</p>
<p><small><del>删除线</del>表示移除，<ins>下划线</ins>表示新增。<br>
<code>␠</code> 表示空格、<code>↵</code> 表示换行、<code>⇥</code> 表示 Tab。</small></p>
<small><a href="https://paratranz.cn/projects/5731">ParaTranz 5731</a> · 译文由项目贡献者提供，按
<a href="https://creativecommons.org/licenses/by-nc/4.0/">CC BY-NC 4.0</a> 整理为差异清单。</small>
</header>
{f'<section class="risks">{priority}</section>' if priority else ''}
{body}
</body></html>"""


def comment_request():
    event = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_bytes())
    issue, comment = event["issue"], event["comment"]
    ids = json.loads(os.environ.get("MEMBERS") or "[]")
    require(isinstance(ids, list) and all(type(uid) is int and uid > 0 for uid in ids),
            "Issue 评论审批配置有误，请检查 GitHub 用户 ID 数组格式。")
    members = {REVIEWER, *ids}
    require(os.environ["GITHUB_EVENT_NAME"] == "issue_comment" and event["action"] == "created"
            and event["repository"]["full_name"] == "GitHongWu/SunlessSkies_CN"
            and "pull_request" not in issue and issue["state"] == "open"
            and str(issue["number"]) == os.environ["REVIEW_ISSUE"]
            and comment["user"]["type"] == "User" and comment["user"]["id"] in members
            and comment["created_at"] == comment["updated_at"]
            and comment["body"] in ("/dry-run", "/check-update")
            and os.environ["REVIEW_MODE"] == ("dry-run" if comment["body"] == "/dry-run" else "review"),
            "本次 Issue 评论未通过检测请求校验。")
    return issue["number"], members


def review_key():
    return f"{int(os.environ['GITHUB_RUN_ID'])}-{int(os.environ['GITHUB_RUN_ATTEMPT'])}"


def can_release():
    event = os.getenv("GITHUB_EVENT_NAME")
    return (event, os.environ["REVIEW_MODE"]) in {("schedule", "weekly"), ("workflow_dispatch", "review")}


def derived_details(plan):
    parts = ["<h2>衍生译文同步检查</h2>", paragraph("检查结果", plan.summary())]
    for platform, counts in plan.counts.items():
        parts.append(paragraph(platform.title(), " · ".join(f"{k} {v}" for k, v in sorted(counts.items()))))
    for action, label in (("保留", "保留现值，待人工核对"), ("同步", "审批后随来源同步")):
        rows = [row for row in plan.details if row["action"] == action]
        if not rows:
            continue
        parts.append(f"<details><summary>{label} · {len(rows)} 条</summary>")
        for row in rows:
            title = " · ".join((row["platform"].title(), row["table"], row["kind"]))
            parts.append(f"<p><strong>{field(title)}</strong><br>{field(row['key'])}</p>")
            if row["sources"]:
                parts.append(paragraph("来源", field("、".join(row["sources"]))))
            parts.append(paragraph("现值", field(row["previous"])))
            if row["proposed"] is not None:
                parts.append(paragraph("候选译文", field(row["proposed"])))
            if row["alternatives"]:
                parts.append(paragraph("不同来源的译法", "<br>".join(map(field, row["alternatives"]))))
            if row["reason"]:
                parts.append(paragraph("保留原因", field(row["reason"])))
        parts.append("</details>")
    return "\n".join(parts)


def preview():
    from derived import check
    mode = os.environ["REVIEW_MODE"]
    before = json.loads(INDEX.read_bytes())
    after = snapshot(TEMP / "snapshot.zip")
    delta, items, structure_changed = compare(before, after)
    plan = check(after, items)
    number = int((TEMP / "export-id").read_text())
    review = bool(items) or mode == "dry-run"
    status = "待审批" if can_release() and items else "未应用补丁"
    lines = [f"## {MODES[mode]} · 导出 {number} · {status}",
             f"对比 [ParaTranz 5731](https://paratranz.cn/projects/5731) {before['date']} 快照。"
             "统计源词条差异，未经双平台导入验证。",
             "译文由项目贡献者提供，按 [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) "
             "整理为差异清单。"]
    if delta:
        table = ["| 源文件 | 新增或改译 | 移除或清空 |", "|---|---:|---:|"]
        for name, (changed, removed) in delta.items():
            table.append(f"| <code>{html.escape(name)}</code> | {changed} | {removed} |")
        lines.append("\n".join(table))
    elif structure_changed:
        lines.append("仅文件或空译词条有变化。")
    elif before["stages"] != after["stages"]:
        lines.append("仅审核状态变化。")
    else:
        lines.append("译文无变化。")
    lines.append(plan.summary())
    if review:
        flagged, regular = [], []
        if items:
            for item in items:
                item["category"], item["risks"] = classify(item)
                (flagged if item["risks"] else regular).append(item)
            counts = Counter(item["category"] for item in items)
            types = [f"{key} {counts[key]}" for key in CATEGORIES if counts[key]]
            types.append(f"风险 {len(flagged)}（已计入各类及文件合计）")
            stats = " · ".join(types)
            lines.append(stats)
            lines.append("<del>删除线</del>表示移除，<ins>下划线</ins>表示新增。<br>"
                         "`␠` 表示空格、`↵` 表示换行、`⇥` 表示 Tab。")
        else:
            stats = lines[-1]  # No translation changes; reuse the status shown in the summary.
        if os.getenv("GITHUB_EVENT_NAME") == "issue_comment":
            issue, _ = comment_request()
            url = f"https://github.com/GitHongWu/SunlessSkies_CN/issues/{issue}"
            lines.append(f"查看明细后，请在报告发布后 30 分钟内到 [Issue #{issue}]({url}) "
                         f"新发一条评论，内容为 `/approve {review_key()}` 或 `/reject {review_key()}`。"
                         "以首条有效指令为准。批准只记录确认，不会部署补丁。")
        else:
            action = ("**批准即确认本次自动提交和正式发布。** 译文实际生效后将更新双平台补丁、版本和 CHANGELOG，"
                      "推送至 main，创建标签并公开发布 Release。两份安装包上传并核对后设为 Latest。" if can_release()
                      else "Dry Run 仅记录确认，不会修改仓库或创建 Release。")
            lines.append("查看明细后，在本次运行的 **Review deployments** 中选择 "
                         "**paratranz-review** 并批准或拒绝。" + action)
        report = dict(mode=mode, applicable=can_release(), project=5731, export=number,
                      snapshot_date=os.getenv("EXPORT_DATE"), sha256=os.getenv("EXPORT_SHA"),
                      run=int(os.environ["GITHUB_RUN_ID"]), attempt=int(os.environ["GITHUB_RUN_ATTEMPT"]),
                      commit=os.environ["GITHUB_SHA"], baseline=before["date"], changes=delta, items=items,
                      derived=plan.report())
        (TEMP / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        lines.append("下载本次运行的 `paratranz-review` 附件，打开 `review.html` 查看带自定义排版的明细。")
        priority = ""
        body = details(regular)
        if flagged:
            heading = f"<h2>⚠️ 优先核对 · 风险条目 {len(flagged)} 条</h2>"
            priority = heading + "\n" + "\n".join(entry_details(n, item) for n, item in enumerate(flagged, 1))
            lines.append(priority)
            if regular:
                body = f"<h2>其他明细 · {len(regular)} 条</h2>\n\n" + body
        body = derived_details(plan) + "\n\n" + body
        (TEMP / "review.html").write_text(html_report(report, stats, body, priority), encoding="utf-8")
        full = "\n\n".join(lines + [body])
        (TEMP / "review.md").write_text(full, encoding="utf-8")
        if len(full.encode()) < 950000:
            lines.append(body)
        else:
            if flagged and len("\n\n".join(lines).encode()) >= 950000:
                lines[-1] = heading + "\n<p>风险明细过长，请先打开附件 review.html 查看。</p>"
            lines.append("明细超过摘要长度上限，请先下载本次运行的 paratranz-review 附件查看完整清单。")
    elif plan.details:
        detail = derived_details(plan)
        lines.append(detail if len(detail.encode()) < 900000 else "请用 Dry Run 查看完整衍生明细。")
    summary("\n\n".join(lines))
    with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as output:
        print(f"review={str(review).lower()}\nexport_id={number}", file=output)
        print(f"derived_plan={plan.fingerprint()}", file=output)


def api(route):
    return json.loads(subprocess.check_output(
        ["gh", "api", "repos/" + os.environ["GITHUB_REPOSITORY"] + route],
        stderr=subprocess.DEVNULL, timeout=40))


def preflight():
    if os.getenv("GITHUB_EVENT_NAME") == "issue_comment":
        comment_request()
        return
    # Missing environments can be implicitly created without approval rules.
    env = api("/environments/" + ENVIRONMENT)
    rules = [r for r in env["protection_rules"] if r["type"] == "required_reviewers"]
    require(len(rules) == 1 and not rules[0]["prevent_self_review"] and
            [(r["type"], r["reviewer"]["id"]) for r in rules[0]["reviewers"]] == [("User", REVIEWER)],
            "审批环境配置与指定审核人不符。")
    return env["id"]


def first_decision(issue, reviewers, published):
    # GitHub returns issue comments in ascending ID order. Never evaluate comment text.
    commands = {f"/approve {review_key()}": True, f"/reject {review_key()}": False}
    for page in itertools.count(1):
        rows = api(f"/issues/{issue}/comments?since={published}&per_page=100&page={page}")
        for row in rows:
            if (row["user"]["type"] == "User" and row["user"]["id"] in reviewers
                    and published < row["created_at"] == row["updated_at"]
                    and row["body"] in commands):
                return commands[row["body"]], row
        if len(rows) < 100:
            return None


def comment_review():
    issue, reviewers = comment_request()
    artifact = api(f"/actions/artifacts/{int(os.environ['ARTIFACT_ID'])}")
    require(not artifact["expired"] and artifact["name"] == "paratranz-review-" + review_key()
            and artifact["workflow_run"]["id"] == int(os.environ["GITHUB_RUN_ID"])
            and artifact["workflow_run"]["head_sha"] == os.environ["GITHUB_SHA"],
            "审核附件与本次运行不匹配，请重新发起检测。")
    published = artifact["created_at"]
    deadline = datetime.fromisoformat(published.replace("Z", "+00:00")) + timedelta(minutes=30)
    while True:
        require(api(f"/issues/{issue}")["state"] == "open", "审核 Issue 已关闭。")
        decision = first_decision(issue, reviewers, published)
        if decision:
            approved, row = decision
            require(datetime.fromisoformat(row["created_at"].replace("Z", "+00:00")) <= deadline,
                    "审批评论已超时。")
            verdict = "已确认" if approved else "已拒绝"
            url = f"https://github.com/GitHongWu/SunlessSkies_CN/issues/{issue}#issuecomment-{row['id']}"
            summary(f"## {MODES[os.environ['REVIEW_MODE']]} · {verdict} · 未应用补丁\n\n"
                    f"审核人 [{row['user']['login']}]({url}) · 导出 {int(os.environ['EXPORT_ID'])}")
            require(approved, "审核人已拒绝，流程终止。")
            return
        remaining = (deadline - datetime.now(timezone.utc)).total_seconds()
        require(remaining > 0, "30 分钟内未收到有效审批，流程终止。")
        time.sleep(min(30, remaining))


def confirm():
    require(os.getenv("GITHUB_EVENT_NAME") != "issue_comment", "评论请求请使用评论审批。")
    env_id = preflight()
    reviews = api(f"/actions/runs/{int(os.environ['GITHUB_RUN_ID'])}/approvals")
    approvals = [r for r in reviews if r["state"] == "approved" and r["user"]["id"] == REVIEWER
                 and any(e["id"] == env_id for e in r["environments"])]
    require(approvals, "未找到本次运行的指定审核人批准记录，不能跳过确认。")
    mode = MODES[os.environ["REVIEW_MODE"]]
    result = "有效更新将自动构建并正式发布。" if can_release() else "Dry Run 未写入仓库或创建 Release。"
    if can_release():
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as out:
            print(f"approval_date={datetime.now(timezone(timedelta(hours=8))).date()}", file=out)
    summary(f"## {mode} · 已确认\n\n审核人 {approvals[0]['user']['login']} · "
            f"导出 {int(os.environ['EXPORT_ID'])}。{result}")


if __name__ == "__main__":
    try:
        {"preflight": preflight, "fetch": fetch, "fetch-approved": lambda: fetch(True),
         "compare": preview, "confirm": confirm,
         "comment-review": comment_review}[sys.argv[1]]()
    except Exception as exc:
        # Never print secret-bearing requests or signed URLs.
        sys.exit(f"操作未完成（{type(exc).__name__}），请检查网络、权限和输入格式。")
