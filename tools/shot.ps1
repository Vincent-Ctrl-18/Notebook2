[CmdletBinding()]
param(
    [Parameter(Mandatory, Position = 0)]
    [string] $Page,
    [string] $Name,
    [ValidateRange(320, 7680)]
    [int] $Width = 1280,
    [ValidateRange(480, 16000)]
    [int] $Height = 2400
)

$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
$siteRoot = (Resolve-Path -LiteralPath (Join-Path $projectRoot 'site')).ProviderPath
$pagePath = $Page -replace '^site[\\/]', ''
if (-not [IO.Path]::GetExtension($pagePath)) {
    $pagePath += '.html'
}
$html = (Resolve-Path -LiteralPath (Join-Path $siteRoot $pagePath)).ProviderPath
$sitePrefix = $siteRoot.TrimEnd([IO.Path]::DirectorySeparatorChar) + [IO.Path]::DirectorySeparatorChar
if (-not $html.StartsWith($sitePrefix, [StringComparison]::OrdinalIgnoreCase) -or
    [IO.Path]::GetExtension($html) -ne '.html' -or -not (Test-Path -LiteralPath $html -PathType Leaf)) {
    throw '请选择 site/ 下的 HTML 页面。'
}
$pageUri = ([Uri] $html).AbsoluteUri

if (-not $Name) {
    $Name = ($html.Substring($sitePrefix.Length) -replace '\.html$', '') -replace '[\\/]', '-'
}
if ($Name -match '[\\/:*?"<>|]' -or $Name -in '.', '..') {
    throw '截图名须为单个有效文件名。'
}
$shotDirectory = Join-Path $projectRoot 'work\shots'
New-Item -ItemType Directory -Path $shotDirectory -Force | Out-Null
$shot = Join-Path $shotDirectory ($Name + '.png')

$edge = (Get-Command msedge.exe -ErrorAction SilentlyContinue).Source
if (-not $edge) {
    $edgeCandidates = @(
        (Join-Path ${env:ProgramFiles(x86)} 'Microsoft\Edge\Application\msedge.exe')
        (Join-Path $env:ProgramFiles 'Microsoft\Edge\Application\msedge.exe')
        (Join-Path $env:LOCALAPPDATA 'Microsoft\Edge\Application\msedge.exe')
    )
    $edge = $edgeCandidates | Where-Object {
        Test-Path -LiteralPath $_ -PathType Leaf
    } | Select-Object -First 1
}
if (-not $edge) { throw '找不到 Microsoft Edge。' }

$browserProfile = New-Item -ItemType Directory -Path (
    Join-Path ([IO.Path]::GetTempPath()) ('notebook2-shot-' + [Guid]::NewGuid().ToString('N'))
)
try {
    $temporaryShot = Join-Path $browserProfile.FullName 'capture.png'
    $start = [Diagnostics.ProcessStartInfo]::new($edge)
    $start.UseShellExecute = $false
    $start.CreateNoWindow = $true
    $edgeArgs = @(
        '--headless', '--disable-gpu', '--no-first-run', '--no-default-browser-check',
        '--disable-background-networking', '--virtual-time-budget=8000',
        "--window-size=$Width,$Height", ('--screenshot="' + $temporaryShot + '"'),
        ('--user-data-dir="' + $browserProfile.FullName + '"'), ('"' + $pageUri + '"')
    )
    $start.Arguments = $edgeArgs -join ' '
    $browser = [Diagnostics.Process]::Start($start)
    if (-not $browser.WaitForExit(45000)) {
        & taskkill.exe /F /T /PID $browser.Id | Out-Null
        throw "Edge 截图超时：$pageUri"
    }
    if ($browser.ExitCode -ne 0 -or -not (Test-Path -LiteralPath $temporaryShot -PathType Leaf)) {
        throw "Edge 截图失败：$pageUri"
    }
    Copy-Item -LiteralPath $temporaryShot -Destination $shot -Force
    Write-Output $shot
} finally {
    $profilePath = (Resolve-Path -LiteralPath $browserProfile.FullName).ProviderPath
    $tempRoot = (Resolve-Path -LiteralPath ([IO.Path]::GetTempPath())).ProviderPath
    if ([IO.Path]::GetDirectoryName($profilePath) -eq $tempRoot.TrimEnd('\') -and
        [IO.Path]::GetFileName($profilePath) -match '^notebook2-shot-[a-f0-9]{32}$') {
        Remove-Item -LiteralPath $profilePath -Recurse -Force -ErrorAction SilentlyContinue
    }
}
