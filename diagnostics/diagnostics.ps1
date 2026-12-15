# Windows PowerShell 5.1
$ErrorActionPreference = 'Stop'
$platformFiles = @{
    steam = @{
        Core = 'BepInEx/core/BepInEx.Unity.IL2CPP.dll'
        Patch = 'SunlessSkies.TemplateLocalization.Steam.dll'
        Plugin = 'SunlessSkies.MissingTranslations.Steam.dll'
    }
    epic = @{
        Core = 'BepInEx/core/BepInEx.dll'
        Patch = 'SunlessSkies.TemplateLocalization.dll'
        Plugin = 'SunlessSkies.MissingTranslations.dll'
    }
}
$pluginDir = 'BepInEx/plugins/SunlessSkies.MissingTranslations'
$reportDir = 'BepInEx/reports/MissingTranslations'

function Get-GamePlatform([string]$Directory) {
    if (!(Test-Path -LiteralPath (Join-Path $Directory 'Sunless Skies.exe') -PathType Leaf)) { return }
    if (Test-Path -LiteralPath (Join-Path $Directory 'GameAssembly.dll') -PathType Leaf) {
        'steam'
    } elseif (Test-Path -LiteralPath (Join-Path $Directory 'Sunless Skies_Data/Managed/Assembly-CSharp.dll') -PathType Leaf) {
        'epic'
    }
}

function Get-SteamDirectories {
    $steamRoots = @(
        (Get-ItemProperty -LiteralPath 'HKCU:\Software\Valve\Steam' -Name SteamPath -ErrorAction SilentlyContinue).SteamPath
        (Get-ItemProperty -LiteralPath 'HKLM:\SOFTWARE\WOW6432Node\Valve\Steam' -Name InstallPath -ErrorAction SilentlyContinue).InstallPath
        (Get-ItemProperty -LiteralPath 'HKLM:\SOFTWARE\Valve\Steam' -Name InstallPath -ErrorAction SilentlyContinue).InstallPath
        (Join-Path ${env:ProgramFiles(x86)} 'Steam')
    ) | Where-Object { $_ } | Sort-Object -Unique
    $libraries = foreach ($steamRoot in $steamRoots) {
        $steamRoot
        $vdf = Join-Path $steamRoot 'steamapps/libraryfolders.vdf'
        if (Test-Path -LiteralPath $vdf -PathType Leaf) {
            foreach ($match in [regex]::Matches((Get-Content -LiteralPath $vdf -Raw), '(?im)^\s*"(?:path|\d+)"\s+"([^"]+)"\s*$')) {
                $match.Groups[1].Value.Replace('\\', '\')
            }
        }
    }
    foreach ($library in ($libraries | Sort-Object -Unique)) {
        $app = Join-Path $library 'steamapps/appmanifest_596970.acf'
        if (!(Test-Path -LiteralPath $app -PathType Leaf)) { continue }
        $match = [regex]::Match((Get-Content -LiteralPath $app -Raw), '(?im)^\s*"installdir"\s+"([^"\\/]+)"\s*$')
        if ($match.Success -and $match.Groups[1].Value -notin '.', '..') {
            Join-Path (Join-Path $library 'steamapps/common') $match.Groups[1].Value
        }
    }
}

function Get-EpicDirectories {
    $root = Join-Path $env:ProgramData 'Epic/EpicGamesLauncher/Data/Manifests'
    $appName = 'b979fad811c64939af282f5892049b50'
    foreach ($file in (Get-ChildItem -LiteralPath $root -File -Filter '*.item' -ErrorAction SilentlyContinue)) {
        try { $manifest = Get-Content -LiteralPath $file.FullName -Raw -Encoding UTF8 | ConvertFrom-Json }
        catch { continue }
        if ($manifest.AppName -eq $appName -or $manifest.DisplayName -match '^Sunless Skies(?:\s*:\s*Sovereign Edition)?$') {
            $manifest.InstallLocation
        }
    }
    $installed = Join-Path $env:ProgramData 'Epic/UnrealEngineLauncher/LauncherInstalled.dat'
    if (Test-Path -LiteralPath $installed -PathType Leaf) {
        try { $entries = (Get-Content -LiteralPath $installed -Raw -Encoding UTF8 | ConvertFrom-Json).InstallationList }
        catch { return }
        foreach ($entry in $entries) {
            if ($entry.AppName -eq $appName) { $entry.InstallLocation }
        }
    }
}

function Find-Games([string]$Platform) {
    $directories = @(
        if ($Platform -ne 'epic') { Get-SteamDirectories }
        if ($Platform -ne 'steam') { Get-EpicDirectories }
    )
    $directories | Where-Object { $_ } | ForEach-Object {
        (Resolve-Path -LiteralPath $_ -ErrorAction SilentlyContinue).ProviderPath
    } | Sort-Object -Unique | ForEach-Object {
        $detected = Get-GamePlatform $_
        if ($detected -and (!$Platform -or $detected -eq $Platform)) {
            [pscustomobject]@{ Platform = $detected; Path = $_ }
        }
    }
}

function Install-Diagnostics($Game, $Files, [string]$Destination) {
    $requiredFiles = @(
        $Files.Core
        "BepInEx/plugins/SunlessSkies.TemplateLocalization/$($Files.Patch)"
        'BepInEx/plugins/XUnity.AutoTranslator/XUnity.AutoTranslator.Plugin.Core.dll'
        'BepInEx/Translation/zh/missing-translation-index.tsv'
        'BepInEx/Translation/zh/Text/ui.txt'
        'BepInEx/Translation/zh/qvd-branches.txt'
        'BepInEx/Translation/zh/qvd-context.txt'
    )
    $missing = @($requiredFiles | Where-Object { !(Test-Path -LiteralPath (Join-Path $Game.Path $_) -PathType Leaf) })
    if ($missing.Count) { throw "请先安装对应平台的 0.3.11 或更新汉化补丁。缺少文件：`n$($missing -join "`n")" }

    $source = Join-Path $PSScriptRoot "plugins/$($Game.Platform)/$($Files.Plugin)"
    if (!(Test-Path -LiteralPath $source -PathType Leaf)) { throw '缺少诊断插件 DLL。请完整解压诊断 ZIP 后重试。' }
    $hash = (Get-FileHash -LiteralPath $source -Algorithm SHA256).Hash
    if ((Test-Path -LiteralPath $Destination -PathType Leaf) -and (Get-FileHash -LiteralPath $Destination -Algorithm SHA256).Hash -eq $hash) {
        Write-Host "漏译诊断已安装：$Destination"
        return
    }

    $parent = Split-Path -Parent $Destination
    [void][IO.Directory]::CreateDirectory($parent)
    $temporary = Join-Path $parent ([guid]::NewGuid().ToString('N') + '.tmp')
    try {
        Copy-Item -LiteralPath $source -Destination $temporary
        if ((Get-FileHash -LiteralPath $temporary -Algorithm SHA256).Hash -ne $hash) { throw '插件校验失败，安装已中止。' }
        if ([IO.File]::Exists($Destination)) {
            [IO.File]::Replace($temporary, $Destination, [NullString]::Value)
        } else {
            [IO.File]::Move($temporary, $Destination)
        }
    } finally {
        if ([IO.File]::Exists($temporary)) { [IO.File]::Delete($temporary) }
    }
    Write-Host "漏译诊断已安装，下次启动游戏自动开启：$Destination"
}

function Show-Usage {
    Write-Host @'
diagnostics.cmd install|uninstall|open-reports [--steam|--epic] [--game-dir "游戏目录"]
diagnostics.cmd --help

不带参数打开菜单。命令行有多个匹配安装时，请指定平台或游戏目录。
'@
}

try {
    $interactive = $args.Count -eq 0
    $platform = $null
    $gameDir = $null
    if ($interactive) {
        $actions = @{ '1' = 'install'; '2' = 'uninstall'; '3' = 'open-reports' }
        $selection = Read-Host '1 安装漏译诊断 / 2 卸载漏译诊断 / 3 打开报告目录 / 0 退出'
        if ($selection -eq '0' -or !$selection) { exit 0 }
        $action = $actions[$selection]
    } else {
        $action = $args[0]
        if ($action -in '--help', '-h', '/?') { Show-Usage; exit 0 }
        for ($i = 1; $i -lt $args.Count; $i++) {
            $argument = $args[$i]
            switch ($argument) {
                { $_ -in '--steam', '--epic' } {
                    if ($platform) { throw '请只指定一个平台。' }
                    $platform = $argument.Substring(2).ToLowerInvariant()
                }
                '--game-dir' {
                    if ($gameDir -or $i + 1 -ge $args.Count -or $args[$i + 1] -like '--*') { throw '请提供一个有效的游戏目录。' }
                    $i++
                    $gameDir = $args[$i]
                }
                default { throw "未知参数：$argument" }
            }
        }
    }
    if ($action -notin 'install', 'uninstall', 'open-reports') { Show-Usage; exit 1 }

    if (!$gameDir) {
        $games = @(Find-Games $platform)
        if ($interactive) {
            for ($i = 0; $i -lt $games.Count; $i++) {
                Write-Host "$($i + 1) $($games[$i].Platform)  $($games[$i].Path)"
            }
            $choice = Read-Host '输入编号，或输入 M 手动指定游戏目录（0 退出）'
            if ($choice -eq '0' -or !$choice) { exit 0 }
            if ($choice -eq 'M') {
                $gameDir = (Read-Host '输入 Sunless Skies.exe 所在目录').Trim().Trim('"')
                if (!$gameDir) { exit 0 }
            } else {
                $index = 0
                if (![int]::TryParse($choice, [ref]$index) -or $index -lt 1 -or $index -gt $games.Count) { throw '游戏目录编号无效。' }
                $game = $games[$index - 1]
            }
        } elseif ($games.Count -eq 1) {
            $game = $games[0]
        } else {
            foreach ($candidate in $games) { Write-Host "$($candidate.Platform)  $($candidate.Path)" }
            throw '无法确定唯一的游戏目录。请指定 --steam、--epic 或 --game-dir。'
        }
    }
    if ($gameDir) {
        $resolved = (Resolve-Path -LiteralPath $gameDir).ProviderPath
        $detected = Get-GamePlatform $resolved
        if (!$detected -or ($platform -and $detected -ne $platform)) { throw '目录中未找到指定平台的《无光之空》。' }
        $game = [pscustomobject]@{ Platform = $detected; Path = $resolved }
    }

    if ($action -eq 'open-reports') {
        $path = Join-Path $game.Path $reportDir
        if (!(Test-Path -LiteralPath $path -PathType Container)) { throw '还没有诊断报告。请安装诊断后启动游戏，再查看报告目录。' }
        Start-Process explorer.exe -ArgumentList ('"{0}"' -f $path)
        exit 0
    }
    if (Get-Process -Name 'Sunless Skies' -ErrorAction SilentlyContinue) { throw '请退出《无光之空》后再安装或卸载诊断。' }

    $files = $platformFiles[$game.Platform]
    $destination = Join-Path (Join-Path $game.Path $pluginDir) $files.Plugin
    if ($action -eq 'install') {
        Install-Diagnostics $game $files $destination
    } elseif (Test-Path -LiteralPath $destination -PathType Leaf) {
        Remove-Item -LiteralPath $destination
        Write-Host '漏译诊断已卸载。汉化补丁和已有报告均已保留。'
    } else {
        Write-Host '未安装独立漏译诊断。'
    }
} catch {
    [Console]::Error.WriteLine($_.Exception.Message)
    exit 1
}
