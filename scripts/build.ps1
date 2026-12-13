$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent $PSScriptRoot

Set-Location $Root

$Data = "D:\BG_Studio_AI_Data"
$Temp = Join-Path $Data "Temp"
$Cache = Join-Path $Data "Cache"

New-Item -ItemType Directory -Force -Path `
    $Temp, $Cache, "$Root\build" | Out-Null

$env:TEMP = $Temp
$env:TMP = $Temp
$env:PIP_CACHE_DIR = "$Cache\pip"
$env:PYINSTALLER_CONFIG_DIR = "$Cache\pyinstaller"

$Python = Join-Path $Root ".venv\Scripts\python.exe"

if (-not (Test-Path $Python)) {
    throw "Virtual environment not found."
}

Write-Host "Preparing application icon..." -ForegroundColor Cyan

& $Python "$Root\scripts\prepare_assets.py"

if ($LASTEXITCODE -ne 0) {
    throw "Icon generation failed."
}

$BuildArguments = @(
    "--noconfirm",
    "--clean",
    "--windowed",
    "--onedir",
    "--name", "BGStudioAI",
    "--icon", "$Root\assets\app.ico",
    "--add-data", "$Root\assets;assets",
    "--add-data", "$Root\app\localization\en.json;app\localization",
    "--add-data", "$Root\app\localization\de.json;app\localization",
    "--hidden-import", "keyring.backends.Windows",
    "--collect-submodules", "keyring",
    "--distpath", "$Root\dist",
    "--workpath", "$Root\build",
    "--specpath", "$Root\build",
    "$Root\main.py"
)

Write-Host "Building BG Studio AI..." -ForegroundColor Cyan

& $Python -m PyInstaller @BuildArguments

if ($LASTEXITCODE -ne 0) {
    throw "PyInstaller build failed."
}

$Executable = Join-Path $Root "dist\BGStudioAI\BGStudioAI.exe"

if (-not (Test-Path $Executable)) {
    throw "Executable was not generated."
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "BUILD COMPLETED SUCCESSFULLY" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host $Executable