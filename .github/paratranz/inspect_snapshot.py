"""Read-only ParaTranz 5731 source comparison. No installer or Git write operations."""
import hashlib
import html
import io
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
                files[name][identity] = digest(target) if target and target.strip() else ""
                stages.append([name, identity, stage])
    require(stages, "缺少 utf8 词条。")
    return {"files": files, "stages": digest(sorted(stages))}


def compare(before, after):
    changes = {}
    for name in sorted(before["files"].keys() | after["files"].keys()):
        old = before["files"].get(name, {})
        new = after["files"].get(name, {})
        changed = sum(bool(v) and old.get(k) != v for k, v in new.items())
        removed = sum(bool(v) and not new.get(k) for k, v in old.items())
        if changed or removed:
            changes[name] = [changed, removed]
    return changes


def preview():
    before = json.loads(INDEX.read_bytes())
    after = snapshot(TEMP / "snapshot.zip")
    delta = compare(before, after)
    number = int((TEMP / "export-id").read_text())
    manual = os.environ["GITHUB_EVENT_NAME"] == "workflow_dispatch"
    title = "手动演练" if manual else "每周检测"
    summary(f"## {title} · 未应用补丁\n\n项目 5731 导出 {number}，对比 {before['date']} 基线。"
            "\n\n仅统计源词条差异，尚未进行双平台导入验证。")
    if delta:
        summary("\n| 源文件 | 新增或改译 | 移除或清空 |\n|---|---:|---:|")
        for name, (changed, removed) in delta.items():
            summary(f"| <code>{html.escape(name)}</code> | {changed} | {removed} |")
    elif before["files"] != after["files"]:
        summary("\n仅文件或空译词条有变化。")
    elif before["stages"] != after["stages"]:
        summary("\n仅审核状态变化。")
    else:
        summary("\n译文无变化。")
    if manual:
        report = dict(mode="dry-run", applicable=False, project=5731, export=number,
                      run=int(os.environ["GITHUB_RUN_ID"]), attempt=int(os.environ["GITHUB_RUN_ATTEMPT"]),
                      commit=os.environ["GITHUB_SHA"], baseline=before["date"], changes=delta)
        (TEMP / "report.json").write_text(json.dumps(report, ensure_ascii=False), encoding="utf-8")


def api(route):
    return subprocess.check_output(["gh", "api", "repos/" + os.environ["GITHUB_REPOSITORY"] + route],
                                   stderr=subprocess.DEVNULL, timeout=40)


def confirm():
    report_id = os.environ["REPORT_ID"]
    require(re.fullmatch(r"[1-9][0-9]{0,19}", report_id), "报告编号格式错误。")
    path = "/actions/artifacts/" + report_id
    meta = json.loads(api(path))
    require(not meta["expired"] and meta["size_in_bytes"] <= 1024**2, "报告已过期或过大。")
    run_id = meta["workflow_run"]["id"]
    run = json.loads(api(f"/actions/runs/{run_id}"))
    attempt = run["run_attempt"]
    require(run["path"] == ".github/workflows/paratranz.yml" and run["conclusion"] == "success"
            and run["event"] == "workflow_dispatch" and run["head_branch"] == os.environ["GITHUB_REF_NAME"]
            and run["head_repository"]["full_name"] == os.environ["GITHUB_REPOSITORY"]
            and meta["name"] == f"paratranz-dry-run-{run_id}-{attempt}", "演练来源或状态无效。")
    raw = api(path + "/zip")
    require("sha256:" + hashlib.sha256(raw).hexdigest() == meta["digest"], "报告校验失败。")
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        require(z.namelist() == ["report.json"] and z.getinfo("report.json").file_size <= 1024**2,
                "演练报告格式异常。")
        report = json.loads(z.read("report.json"))
    require(report["mode"] == "dry-run" and report["applicable"] is False and report["project"] == 5731
            and report["run"] == run_id and report["attempt"] == attempt and report["commit"] == run["head_sha"]
            and type(report["export"]) is int and report["export"] > 0, "报告与运行记录不符。")
    actor = os.environ["GITHUB_TRIGGERING_ACTOR"]
    summary(f"## 已确认演练，未应用补丁\n\n确认人 {actor} · 报告 {report_id} · 导出 {report['export']}")


if __name__ == "__main__":
    try:
        {"fetch": fetch, "compare": preview, "confirm": confirm}[sys.argv[1]]()
    except Exception as exc:
        # Never print secret-bearing requests, signed URLs or source translations.
        sys.exit(f"操作未完成（{type(exc).__name__}），请检查服务、报告编号或输入格式。")
