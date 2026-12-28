"""Prepare the approved translation release on a clean runner, then publish the verified pair."""
from datetime import date
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import urllib.request
import zipfile

from inspect_snapshot import INDEX, TEMP, NoRedirect, can_release, compare, require, snapshot, summary
from translations import PLATFORMS, RUNTIME_TABLES, folder, update
from derived import check

REPO = "GitHongWu/SunlessSkies_CN"
VERSION = r"\d+\.\d+\.\d+"
SOURCES = [Path("src/steam/TemplateLocalization.Steam.cs"), Path("src/epic/TemplateLocalization.cs")]
SHARED = Path("src/shared/PatchUpdateCheck.cs")
CHANGELOG = Path("CHANGELOG.md")
MANIFEST = TEMP / "release-plan.json"


def git(*args):
    return subprocess.check_output(["git", *args]).decode().strip()


def checksum(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def version_tuple(value):
    require(re.fullmatch(VERSION, value), "版本号必须为三段数字。")
    return tuple(map(int, value.split(".")))


def versions():
    tags = [v for v in git("tag", "--merged", "HEAD").splitlines() if re.fullmatch(VERSION, v)]
    require(tags, "缺少补丁版本标签。")
    latest = max(map(version_tuple, tags))
    sources = [p.read_text(encoding="utf-8") for p in SOURCES]
    versions = []
    if SHARED.exists():
        require(all("SunlessSkiesCN.Shared.PatchRelease.Current)]" in s for s in sources),
                "请核对两版插件的共享版本号。")
        versions = re.findall(r'const string Current = "(' + VERSION + ')"', SHARED.read_text(encoding="utf-8"))
        require(len(versions) == 1, "无法定位共享版本。")
    else:
        for source in sources:
            match = re.search(r'\[BepInPlugin\("githongwu\.sunlessskies\.template-localization", "[^"]+", "('
                              + VERSION + r')"\)\]', source)
            require(match, "模板插件版本声明格式未知。")
            versions.append(match[1])
    require(len(set(versions)) == 1, "两版版本号不一致。")
    current = versions[0]
    require(version_tuple(current) >= latest, "当前插件版本落后于已发布标签。")
    changelog = CHANGELOG.read_text(encoding="utf-8")
    pending = re.search(r"^#{2,3} [^\n]*未发布[^\n]*", changelog, re.M)
    planned = re.search(VERSION, pending[0]) if pending else None
    target = max((*latest[:2], latest[2] + 1), version_tuple(current),
                 version_tuple(planned[0]) if planned else latest)
    return current, ".".join(map(str, target))


def plugin(platform):
    suffix = ".Steam" if platform == "steam" else ""
    return Path(f"patch-{platform}/BepInEx/plugins/SunlessSkies.TemplateLocalization"
                f"/SunlessSkies.TemplateLocalization{suffix}.dll")


def rebuild(old, new):
    for path in ([SHARED] if SHARED.exists() else SOURCES):
        source = path.read_text(encoding="utf-8")
        prefix = 'const string Current = "' if path == SHARED else '"Sunless Skies Template Localization", "'
        require(source.count(prefix + old + '"') == 1, f"版本声明异常 {path}")
        path.write_text(source.replace(prefix + old + '"', prefix + new + '"'), encoding="utf-8")
    for platform in PLATFORMS:
        subprocess.run(["pwsh", "-NoProfile", "-File", str(INDEX.with_name("version-plugin.ps1")),
                        "-Platform", platform, "-Current", old, "-Next", new], check=True)
        for path in (Path(f"patch-{platform}/README.md"), Path(f"src/{platform}/README.md")):
            text = path.read_text(encoding="utf-8")
            text = re.sub(r"(TemplateLocalization(?:\.dll`)? |插件版本 )" + VERSION,
                          lambda m: m[1] + new, text)
            path.write_text(text, encoding="utf-8")


def translation_entries(counts):
    return "\n".join(f"- `{name}` 更新 {count} 条" for name, count in sorted(counts.items()) if count)


def release_notes(counts, stamp, pending, hashes):
    sections = [
        f"本次更新 **{sum(counts.values())} 条译文**，适用于 Steam 和 Epic 版。"
        f"译文来自 [ParaTranz](https://paratranz.cn/projects/5731) {stamp} 快照。",
        "### 译文更新\n\n" + translation_entries(counts),
    ]
    # Only feature bullets in this release are player-facing. Keep test reports in CHANGELOG.
    for title, text in re.findall(r"^- \*\*([^*\n]+)\*\*[ \t：:]+(.+)$", pending, re.M):
        if title.startswith(("译文更新", "译文快照", "译文导出", "验证", "测试", "构建", "打包")):
            continue
        if title == "更新提醒" and "「汉化说明」" in text and "「前往下载」" in text:
            text = "主菜单的「汉化说明」现在会显示补丁版本。发现新版时，点击「前往下载」即可打开发布页。"
        else:
            text = text.split("。", 1)[0].strip() + "。"
        sections.append(f"### {title}\n\n{text}")

    links = " · ".join(f"[{p.title()} 版安装说明](https://github.com/{REPO}/blob/main/patch-{p}/README.md#安装)"
                       for p in PLATFORMS)
    sections.append("### 下载与安装\n\n在下方 **Assets** 中下载与你的游戏平台对应的 ZIP 包，解压后按说明安装。"
                    f"\n\n{links}")
    checks = "\n\n".join(f"`{name}`\n\n```text\n{digest}\n```" for name, digest in hashes.items())
    sections.append(f"<details>\n<summary>查看安装包 SHA-256 校验值</summary>\n\n{checks}\n\n</details>")
    return "\n\n".join(sections)


def documentation(after, version, counts, stamp, today):
    total = sum(len(v) for v in after["files"].values())
    translated = sum(bool(row[2]) for f in after["files"].values() for row in f.values())
    reviewed = after["reviewed"]
    path = Path("README.md")
    readme = path.read_text(encoding="utf-8")
    # Keep the optional diagnostic download pinned to the release that contains it.
    readme = re.sub(r"(?<=\*\*汉化补丁 )" + VERSION + r"(?=\*\*)", version, readme)
    readme = re.sub(r"(?<=/releases/tag/)" + VERSION + r"(?=\) · \[最新正式版\])", version, readme)
    readme = re.sub(r"/releases/download/" + VERSION + r"/SunlessSkies-(Steam|Epic)-CN-" + VERSION + r"\.zip",
                    lambda m: f"/releases/download/{version}/SunlessSkies-{m[1]}-CN-{version}.zip", readme)
    readme = re.sub(r"^(\| \[下载 (?:Steam|Epic) 版.*\| )已通过实机游戏验证( \|)$",
                    r"\1安装包已核对\2", readme, flags=re.M)
    readme = re.sub(r"\d{4}-\d\d-\d\d 官方快照\*\*，包含 \d+ 个文件",
                    f"{stamp} 官方快照**，包含 {len(after['files'])} 个文件", readme)
    for label, count in (("总词条", total), ("已翻译", translated), ("已审核", reviewed), ("尚未审核", total-reviewed)):
        percent = "100%" if count == total else f"{count / total:.2%}"
        readme = re.sub(r"^\| " + label + r" \| .*", f"| {label} | {count:,} | {percent} |", readme, flags=re.M)
    path.write_text(readme, encoding="utf-8")

    log = CHANGELOG.read_text(encoding="utf-8")
    notes = (f"适用于 Steam / Epic。ParaTranz 快照 {stamp}。两版均已完成离线构建和安装包核对。\n\n"
             f"**译文更新**\n\n{translation_entries(counts)}")
    pending = re.search(r"^#{2,3} [^\n]*未发布[^\n]*", log, re.M)
    title = f"### {today} — {version}：更新译文"
    body = ""
    if pending:
        # Retain other features already recorded for this version without carrying over the old snapshot.
        following = re.compile(r"^#{1,3} ", re.M).search(log, pending.end())
        end = following.start() if following else len(log)
        body = log[pending.end():end]
        body = re.sub(r"^\d{4}-\d\d-\d\d，适用于 Steam / Epic。沿用 ParaTranz \d{4}-\d\d-\d\d 快照。",
                      "", body.strip())
        if body:
            notes += "\n\n" + body
    section = f"{title}\n\n版本标签 [{version}](https://github.com/{REPO}/tree/{version})。{notes}"
    if pending:
        log = log[:pending.start()] + section + "\n\n" + log[end:]
    else:
        anchor = "## 版本更新说明\n\n"
        require(log.count(anchor) == 1, "找不到版本更新说明。")
        log = log.replace(anchor, anchor + section + "\n\n")
    CHANGELOG.write_text(log, encoding="utf-8")
    return notes, body


def package(platform, version):
    prefix = f"patch-{platform}/"
    files = [p[len(prefix):] for p in git("ls-files", "-z", "--", prefix).split("\0") if p]
    required = {"winhttp.dll", "doorstop_config.ini", "overTMP", "README.md",
                plugin(platform).relative_to(prefix).as_posix()}
    required.update("BepInEx/Translation/zh/" + n for n in (*RUNTIME_TABLES, "missing-translation-index.tsv"))
    require(required.issubset(files) and any(p.startswith("THIRD_PARTY_LICENSES/") for p in files),
            f"{platform} 安装包缺少文件。")
    require(any(p.startswith("dotnet/") for p in files) == (platform == "steam") and
            any(p.startswith("BepInEx/unstripped/") for p in files) == (platform == "epic"),
            "平台运行库异常。")
    dest = TEMP / f"SunlessSkies-{platform.title()}-CN-{version}.zip"
    with zipfile.ZipFile(dest, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name in files:
            path = Path(prefix, name)
            require(path.is_file() and not path.is_symlink() and not re.search(
                r"MissingTranslations[./]|Sunless Skies_Data|/reports/|/cache/|\.log$", name, re.I),
                f"安装包文件异常 {name}")
            entry = zipfile.ZipInfo(name)  # fixed timestamps for retries
            entry.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(entry, path.read_bytes())
    with zipfile.ZipFile(dest) as check:
        require(check.namelist() == files, "安装包清单不符。")
        for name in files:
            require(check.read(name) == Path(prefix, name).read_bytes(), f"安装包校验失败 {name}")
    return dest


def allowed_files():
    paths = [CHANGELOG, Path("README.md"), INDEX.relative_to(Path.cwd()), SHARED, *SOURCES]
    for p in PLATFORMS:
        paths.extend([plugin(p), Path(f"patch-{p}/README.md"), Path(f"src/{p}/README.md")])
        paths.extend(folder(p) / n for n in (*RUNTIME_TABLES, "missing-translation-index.tsv"))
    return {path.as_posix() for path in paths}


def build():
    require(not git("status", "--porcelain"), "构建目录存在其他改动。")
    source = TEMP / "snapshot.zip"
    require(checksum(source) == os.environ["EXPORT_SHA"], "压缩包与审批时不一致。")
    stamp = date.fromisoformat(os.environ["EXPORT_DATE"]).isoformat()
    before = json.loads(INDEX.read_bytes())
    require(stamp >= before["date"], "导出早于当前基线。")
    after = snapshot(source)
    items = compare(before, after)[1]
    derived = check(after, items)
    require(derived.fingerprint() == os.environ["DERIVED_PLAN"], "衍生译文与审批明细不同，请重新审核。")
    summary(derived.summary())
    if not any(i["translation"] for i in items):
        summary("没有新增或改译，保留本地词条，不创建版本。")
        return
    old, version = versions()
    counts, conflicts, removed = update(after, stamp, items, derived)
    if not counts:
        summary(f"没有生效的译文改动。涉及冲突或低优先级 {conflicts} 条，移除或清空 {removed} 条，保留现有映射。")
        return
    rebuild(old, version)
    today = date.fromisoformat(os.environ["APPROVAL_DATE"])
    log_notes, pending = documentation(after, version, counts, stamp, today)
    files = [package(p, version) for p in PLATFORMS]
    hashes = {p.name: checksum(p) for p in files}
    notes = release_notes(counts, stamp, pending, hashes)
    changed = set(git("diff", "--name-only").splitlines())
    require(changed <= allowed_files() and {"CHANGELOG.md", ".github/paratranz/baseline.json"} <= changed,
            "发现非预期的文件改动。")
    git("add", "--", *sorted(changed))
    plan = dict(version=version, notes=notes, hashes=hashes, tree=git("write-tree"))
    MANIFEST.write_text(json.dumps(plan, ensure_ascii=False), encoding="utf-8")
    checks = "\n".join(f"- {k}  {v}" for k, v in hashes.items())
    summary(f"## {version} · 已核对两份安装包\n\n{log_notes}\n\n**SHA-256**\n\n{checks}\n\n"
            f"涉及优先级或冲突 {conflicts} 条，"
            f"移除或清空 {removed} 条。未采用的映射保留原值。")
    with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as out:
        print("ready=true", file=out)


def github(route, *options):
    return json.loads(subprocess.check_output(["gh", "api", f"repos/{REPO}/{route}", *options]))


def remote_git(*args):
    return git("-c", "credential.helper=", "-c", "credential.helper=!gh auth git-credential", *args)


def upload(route, name):
    url = f"https://uploads.github.com/repos/{REPO}/{route}/assets?name={name}"
    path = TEMP / name
    headers = {"Authorization": "Bearer " + os.environ["GH_TOKEN"], "Content-Type": "application/zip",
               "Content-Length": str(path.stat().st_size)}
    with path.open("rb") as data:
        request = urllib.request.Request(url, data=data, headers=headers, method="POST")
        with urllib.request.build_opener(NoRedirect).open(request, timeout=300) as response:
            require(response.status == 201 and json.load(response)["name"] == name, "上传安装包失败。")


def publish():
    plan = json.loads(MANIFEST.read_bytes())
    version = plan["version"]
    version_tuple(version)
    hashes = plan["hashes"]
    require(set(hashes) == {f"SunlessSkies-{p.title()}-CN-{version}.zip" for p in PLATFORMS}
            and all(checksum(TEMP / k) == v for k, v in hashes.items()), "安装包与已核验的版本不同。")
    require(git("write-tree") == plan["tree"] and not git("diff", "--name-only") and
            set(git("diff", "--cached", "--name-only").splitlines()) <= allowed_files(), "构建后工作区发生变化。")
    sha = os.environ["GITHUB_SHA"]
    run = int(os.environ["GITHUB_RUN_ID"])
    message = f"更新 ParaTranz 译文至 {version}（导出 {int(os.environ['EXPORT_ID'])}，运行 {run}）"
    refs = {ref: oid for oid, ref in (line.split() for line in remote_git(
        "ls-remote", "origin", "refs/heads/main", f"refs/tags/{version}").splitlines())}
    head = refs["refs/heads/main"]
    tag = refs.get(f"refs/tags/{version}")
    releases = github("releases?per_page=100")
    matches = [r for r in releases if r["tag_name"] == version]
    if head == sha:
        require(not tag and not matches, "目标版本已存在，请重新检测。")
        git("-c", "user.name=github-actions[bot]", "-c",
            "user.email=41898282+github-actions[bot]@users.noreply.github.com",
            "commit", "-m", message)
        commit = git("rev-parse", "HEAD")
        require(git("rev-parse", "HEAD^{tree}") == plan["tree"], "提交内容与已核验版本不符。")
        remote_git("push", "--atomic", "origin", "HEAD:refs/heads/main", f"HEAD:refs/tags/{version}")
    else:
        # A failed upload can be retried only for the exact commit produced by this run.
        require(head == tag, "审批后 main 有新提交，请重新检测并审批。")
        remote_git("fetch", "--no-tags", "origin", head)
        require(git("show", "-s", "--format=%P%n%T%n%s", head) == f"{sha}\n{plan['tree']}\n{message}",
                "当前提交与已审批的构建不一致，禁止续传。")
        commit = head

    title = f"Sunless Skies 中文补丁 {version}"
    if matches:
        require(len(matches) == 1 and matches[0]["name"] == title and matches[0]["body"] == plan["notes"],
                "同名 Release 与本次构建不一致，停止写入。")
        release = matches[0]
    else:
        release = github("releases", "-X", "POST", "-f", f"tag_name={version}", "-f",
                         f"target_commitish={commit}", "-f", f"name={title}",
                         "-f", "body=" + plan["notes"], "-F", "draft=false",
                         "-F", "prerelease=false", "-f", "make_latest=false")
    require(not release["draft"] and not release["prerelease"] and release["tag_name"] == version,
            "正式版信息不符，停止写入。")
    route = f"releases/{int(release['id'])}"
    existing = {asset["name"]: asset.get("digest") for asset in release["assets"]}
    require(all(name in hashes and digest == "sha256:" + hashes[name] for name, digest in existing.items()),
            "正式版已有其他附件或未完成的上传，请核对后再重试。")
    for name in sorted(hashes.keys() - existing.keys()):
        upload(route, name)
    checked = github(route)
    assets = {a["name"]: a["digest"] for a in checked["assets"] if a["state"] == "uploaded"}
    require(not checked["draft"] and not checked["prerelease"] and checked["tag_name"] == version
            and len(checked["assets"]) == 2 and assets == {k: "sha256:" + v for k, v in hashes.items()},
            "正式版附件校验失败，未设为 Latest。")
    latest = github("releases/latest")
    if latest["id"] != checked["id"]:
        require(version_tuple(latest["tag_name"].removeprefix("v")) < version_tuple(version),
                "已有相同或更高版本，未更改 Latest。")
        github(route, "-X", "PATCH", "-f", "make_latest=true")
    require(github("releases/latest")["id"] == checked["id"], "正式版已发布，Latest 核对失败。")
    summary(f"## [{version} · 正式版已发布并设为 Latest]({checked['html_url']})\n\n"
            f"[提交 {commit[:7]}](https://github.com/{REPO}/commit/{commit}) · 两份安装包 SHA-256 已核对。")


if __name__ == "__main__":
    require(os.getenv("GITHUB_ACTIONS") == "true" and can_release() and os.environ["GITHUB_REPOSITORY"] == REPO
            and os.environ["GITHUB_REF"] == "refs/heads/main" and git("rev-parse", "HEAD") == os.environ["GITHUB_SHA"],
            "仅允许在已审批的 main 工作流中执行正式构建。")
    {"build": build, "publish": publish}[sys.argv[1]]()
