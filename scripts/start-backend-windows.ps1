$ErrorActionPreference = 'Stop'
$projectDir = Split-Path -Parent $PSScriptRoot
$backendDir = Join-Path $projectDir 'backend'
Set-Location $backendDir
if (-not (Test-Path '.env')) {
    Write-Error '缺少 backend\.env；请先复制 backend\.env.example 并填写配置。'
    exit 1
}
$pythonExe = Join-Path $backendDir '.venv\Scripts\python.exe'
$versionCheck = 'import sys; raise SystemExit(sys.version_info < (3, 10))'
if (-not (Test-Path $pythonExe)) {
    $pythonCommand = $null
    $pythonPrefix = @()
    if (Get-Command py -ErrorAction SilentlyContinue) {
        foreach ($selector in @('-3', '-3.14', '-3.13', '-3.12', '-3.11', '-3.10')) {
            try {
                & py $selector -c $versionCheck *> $null
                if ($LASTEXITCODE -eq 0) {
                    $pythonCommand = 'py'
                    $pythonPrefix = @($selector)
                    break
                }
            } catch {}
        }
    }
    if (-not $pythonCommand -and (Get-Command python -ErrorAction SilentlyContinue)) {
        try {
            & python -c $versionCheck *> $null
            if ($LASTEXITCODE -eq 0) { $pythonCommand = 'python' }
        } catch {}
    }
    if (-not $pythonCommand) {
        Write-Error '需要安装 Python 3.10 或更新版本，并添加到 PATH。'
        exit 1
    }
    & $pythonCommand @pythonPrefix -m venv .venv
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}
& $pythonExe -c $versionCheck
if ($LASTEXITCODE -ne 0) {
    Write-Error '后端虚拟环境需要 Python 3.10 或更新版本。请安装后删除旧的 backend\.venv，再重新启动。'
    exit 1
}
& $pythonExe -c 'import fastapi, multipart, tencentcloud'
if ($LASTEXITCODE -ne 0) {
    & $pythonExe -m pip install -r requirements.txt
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}
& $pythonExe app.py
exit $LASTEXITCODE
