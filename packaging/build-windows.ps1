param(
    [string]$Python = "python",
    [string]$InnoCompiler = "ISCC.exe"
)

$ErrorActionPreference = "Stop"
$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
Push-Location -LiteralPath $repoRoot
try {
    $appVersion = @'
import sys
import sysconfig
import tomllib

if sysconfig.get_platform() != "win-amd64":
    sys.exit("The installer must be built with x64 Windows Python.")
with open("pyproject.toml", "rb") as metadata:
    print(tomllib.load(metadata)["project"]["version"])
'@ | & $Python -
    if ($LASTEXITCODE -ne 0) { throw "Use x64 Python 3.11 or newer on Windows." }

    $bundleArgs = @("--noconfirm", "--onedir", "--console", "--name", "darkbros",
        "--distpath", "build/windows", "--workpath", "build/pyinstaller",
        "--specpath", "build", "--copy-metadata", "openai", "Darkbros.py")
    & $Python -m PyInstaller @bundleArgs
    if ($LASTEXITCODE -ne 0) { throw "PyInstaller build failed." }

    & $InnoCompiler "/DAppVersion=$appVersion" packaging/windows.iss
    if ($LASTEXITCODE -ne 0) { throw "Windows installer build failed." }
} finally {
    Pop-Location
}
