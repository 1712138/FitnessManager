$ErrorActionPreference = 'Stop'
if (-not (Get-Command node -ErrorAction SilentlyContinue) -or -not (Get-Command npm -ErrorAction SilentlyContinue)) {
    Write-Error '需要安装 Node.js 18 或更新版本，并添加到 PATH。'
    exit 1
}
$nodeVersion = & node --version
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
if ($nodeVersion -notmatch '^v([0-9]+)\.') {
    Write-Error "Cannot read Node.js version: $nodeVersion"
    exit 1
}
$major = [int]$Matches[1]
if ($major -lt 18) {
    Write-Error '需要 Node.js 18 或更新版本，推荐 Node.js 24 LTS。'
    exit 1
}
$projectDir = Split-Path -Parent $PSScriptRoot
Set-Location (Join-Path $projectDir 'frontend')
if (-not (Test-Path 'node_modules/.bin/vite.cmd') -or -not (Test-Path 'node_modules/@mediapipe/tasks-vision/wasm/vision_wasm_internal.js')) {
    & npm.cmd ci --no-audit --fetch-retries=1 --fetch-timeout=30000
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}
& npm.cmd run dev
exit $LASTEXITCODE
