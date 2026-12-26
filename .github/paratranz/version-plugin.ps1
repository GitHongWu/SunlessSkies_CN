# Translation-only builds reuse the platform binary. The runner has no game assemblies.
param(
    [Parameter(Mandatory)][ValidateSet('steam','epic')][string]$Platform,
    [Parameter(Mandatory)][version]$Current,
    [Parameter(Mandatory)][version]$Next
)
$ErrorActionPreference = 'Stop'
$root = "patch-$Platform/BepInEx"
Add-Type -Path "$root/core/Mono.Cecil.dll"
$name = if ($Platform -eq 'steam') {'SunlessSkies.TemplateLocalization.Steam'} else {'SunlessSkies.TemplateLocalization'}
$path = (Resolve-Path "$root/plugins/SunlessSkies.TemplateLocalization/$name.dll").Path
function Get-PluginMetadata($assembly) {
    $module = $assembly.MainModule
    $il2cpp = $module.AssemblyReferences.Name -contains 'BepInEx.Unity.IL2CPP'
    if ($assembly.Name.Name -cne $name -or $il2cpp -ne ($Platform -eq 'steam') -or $assembly.Name.HasPublicKey) {
        throw "Unexpected $Platform plugin"
    }
    $plugin = @($module.Types | Where-Object Name -eq 'TemplateLocalization')
    $attribute = @($plugin.CustomAttributes | Where-Object { $_.AttributeType.Name -eq 'BepInPlugin' })
    if ($attribute.Count -ne 1 -or $attribute[0].ConstructorArguments[0].Value -cne 'githongwu.sunlessskies.template-localization') {
        throw 'Invalid plugin ID'
    }
    return $attribute[0]
}
function Get-ResourceHashes($assembly) {
    foreach ($resource in $assembly.MainModule.Resources) {
        $stream = $resource.GetResourceStream()
        try { $resource.Name + '=' + (Get-FileHash -InputStream $stream -Algorithm SHA256).Hash }
        finally { $stream.Dispose() }
    }
}
function Set-ReleaseVersion($assembly, $from, $to) {
    $attribute = Get-PluginMetadata $assembly
    $arg = $attribute.ConstructorArguments[2]
    if ($arg.Value -cne $from) { throw "Expected $from, found $($arg.Value)" }
    $attribute.ConstructorArguments[2] = [Mono.Cecil.CustomAttributeArgument]::new($arg.Type, $to)
    $release = $assembly.MainModule.GetType('SunlessSkiesCN.Shared.PatchRelease')
    if ($release) {
        $field = $release.Fields | Where-Object Name -eq 'Current'
        if ($field.Constant -cne $from) { throw 'Unexpected update checker version' }
        $field.Constant = $to
        # The compiler also embeds the version in NewerTag's version comparison.
        $method = $release.Methods | Where-Object Name -eq 'NewerTag'
        $inline = @($method.Body.Instructions | Where-Object {
            $_.OpCode.Code -eq [Mono.Cecil.Cil.Code]::Ldstr -and $_.Operand -ceq $from
        })
        if ($inline.Count -ne 1) { throw 'Unexpected inlined version in NewerTag' }
        $inline[0].Operand = $to
    }
}
$assembly = [Mono.Cecil.AssemblyDefinition]::ReadAssembly($path)
try {
    $resources = @(Get-ResourceHashes $assembly)
    $references = $assembly.MainModule.AssemblyReferences.FullName -join '|'
    $methods = @($assembly.MainModule.GetTypes().Methods).Count
    Set-ReleaseVersion $assembly $Current.ToString() $Next.ToString()
    if ($Current -ne $Next) { $assembly.Write("$path.new") }
} finally { $assembly.Dispose() }
if ($Current -ne $Next) { Move-Item -LiteralPath "$path.new" -Destination $path -Force }
$check = [Mono.Cecil.AssemblyDefinition]::ReadAssembly($path)
try {
    Set-ReleaseVersion $check $Next.ToString() $Next.ToString()
    if ($resources.Count -lt 4 -or (Compare-Object $resources @(Get-ResourceHashes $check)) -or
        ($check.MainModule.AssemblyReferences.FullName -join '|') -cne $references -or
        @($check.MainModule.GetTypes().Methods).Count -ne $methods) { throw 'Plugin verification failed' }
    Write-Output "$Platform $Next verified ($methods methods)"
} finally { $check.Dispose() }
