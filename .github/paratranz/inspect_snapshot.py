"""Public ParaTranz 5731 comparison with an in-run GitHub approval gate."""
import hashlib
import html
import itertools
import json
import os
from pathlib import Path
import re
import subprocess
import sys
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


def fetch():
    token = os.environ.get("PARATRANZ_TOKEN", "").strip()
    require(token, "缺少仓库密钥 PARATRANZ_TOKEN。")
    opener = urllib.request.build_opener(NoRedirect)
    headers = {"Authorization": "Bearer " + token}
    try:
        with opener.open(urllib.request.Request(BASE + "/latest", headers=headers), timeout=30) as r:
            meta = json.loads(r.read(65536))
        require(meta is not None, "暂无导出包，无法比较。")
        number = meta["id"]
        require(meta["project"] == 5731 and type(number) is int and number > 0, "项目或导出 ID 异常。")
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
    return {"files": files, "stages": digest(sorted(stages))}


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


def details(items):
    # Escape untrusted Markdown, HTML, mentions and embedded line breaks.
    def field(value):
        if value is None:
            return "（无可核对的历史文本）"
        return html.escape(value).replace("@", "&#64;").replace("\r", "&#13;").replace("\n", "&#10;")

    result = []
    for name, rows in itertools.groupby(items, key=lambda row: row["file"]):
        entries = list(rows)
        result.append(f"<details><summary>{html.escape(name)} · {len(entries)} 条</summary>\n")
        for n, item in enumerate(entries, 1):
            lines = [f"{n}. {item['kind']} · {field(item['key'])}"]
            if item["original"] is not None:
                lines.append("原文　" + field(item["original"]))
            else:
                lines.append("原文已移除 · 词条指纹 " + item["identity"])
            if item["kind"] != "新增":
                lines.append("旧译　" + field(item["previous"]))
            if item["translation"]:
                lines.append("新译　" + field(item["translation"]))
            result.append("<pre>" + "&#10;".join(lines) + "</pre>\n")
        result.append("</details>\n")
    return "\n".join(result)


MODES = {"dry-run": "Dry Run 演练", "review": "正式审核", "weekly": "每周检测"}
ENVIRONMENT = "paratranz-review"
REVIEWER = 35793701


def preview():
    mode = os.environ["REVIEW_MODE"]
    before = json.loads(INDEX.read_bytes())
    after = snapshot(TEMP / "snapshot.zip")
    delta, items, structure_changed = compare(before, after)
    number = int((TEMP / "export-id").read_text())
    review = bool(items) or mode == "dry-run"
    lines = [f"## {MODES[mode]} · 导出 {number} · 未应用补丁",
             f"对比 [ParaTranz 5731](https://paratranz.cn/projects/5731) {before['date']} 快照。"
             "统计源词条差异，未经双平台导入验证。",
             "译文由 InstantComet 与项目贡献者提供，按 [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) "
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
    if review:
        lines.append("查看明细后，在本次运行的 **Review deployments** 中选择 "
                     "**paratranz-review** 并批准或拒绝。批准只记录确认，不会部署补丁。")
        report = dict(mode=mode, applicable=False, project=5731, export=number,
                      run=int(os.environ["GITHUB_RUN_ID"]), attempt=int(os.environ["GITHUB_RUN_ATTEMPT"]),
                      commit=os.environ["GITHUB_SHA"], baseline=before["date"], changes=delta, items=items)
        (TEMP / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        body = details(items)
        full = "\n\n".join(lines + [body])
        (TEMP / "review.md").write_text(full, encoding="utf-8")
        if len(full.encode()) < 950000:
            lines.append(body)
        else:
            lines.append("明细超过摘要长度上限，请先下载本次运行的 paratranz-review 附件查看完整清单。")
    summary("\n\n".join(lines))
    with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as output:
        print(f"review={str(review).lower()}\nexport_id={number}", file=output)


def api(route):
    return json.loads(subprocess.check_output(
        ["gh", "api", "repos/" + os.environ["GITHUB_REPOSITORY"] + route],
        stderr=subprocess.DEVNULL, timeout=40))


def preflight():
    # Missing environments can be implicitly created without approval rules.
    env = api("/environments/" + ENVIRONMENT)
    rules = [r for r in env["protection_rules"] if r["type"] == "required_reviewers"]
    require(len(rules) == 1 and not rules[0]["prevent_self_review"] and
            [(r["type"], r["reviewer"]["id"]) for r in rules[0]["reviewers"]] == [("User", REVIEWER)],
            "审批环境配置与指定审核人不符。")
    return env["id"]


def confirm():
    env_id = preflight()
    reviews = api(f"/actions/runs/{int(os.environ['GITHUB_RUN_ID'])}/approvals")
    approvals = [r for r in reviews if r["state"] == "approved" and r["user"]["id"] == REVIEWER
                 and any(e["id"] == env_id for e in r["environments"])]
    require(approvals, "未找到本次运行的指定审核人批准记录，不能跳过确认。")
    mode = MODES[os.environ["REVIEW_MODE"]]
    summary(f"## {mode}已确认 · 未应用补丁\n\n审核人 {approvals[0]['user']['login']} · "
            f"导出 {int(os.environ['EXPORT_ID'])}。未写入补丁、版本、更新日志或基线。")


if __name__ == "__main__":
    try:
        {"preflight": preflight, "fetch": fetch, "compare": preview, "confirm": confirm}[sys.argv[1]]()
    except Exception as exc:
        # Never print secret-bearing requests or signed URLs.
        sys.exit(f"操作未完成（{type(exc).__name__}），请检查网络、权限和输入格式。")
