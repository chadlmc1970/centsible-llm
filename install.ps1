# Installs centsible-llm into its own environment and links the command into ~\.local\bin.
$ErrorActionPreference = "Stop"
$src = Split-Path -Parent $MyInvocation.MyCommand.Path
$envDir = Join-Path $env:USERPROFILE ".local\share\centsible-llm"
$bin = Join-Path $env:USERPROFILE ".local\bin"
if (-not (Get-Command claude -ErrorAction SilentlyContinue)) { Write-Host "Install Claude Code first: https://claude.com/claude-code"; exit 1 }
python -c "import sys; sys.exit(sys.version_info < (3, 9))"
if ($LASTEXITCODE -ne 0) { Write-Host "Python 3.9 or later is needed."; exit 1 }
python -m venv $envDir
if ($LASTEXITCODE -ne 0) { exit 1 }
& "$envDir\Scripts\python.exe" -m pip install -q $src
if ($LASTEXITCODE -ne 0) { exit 1 }
New-Item -ItemType Directory -Force $bin | Out-Null
Copy-Item -Force "$envDir\Scripts\centsible-llm.exe" $bin
Write-Host "Installed. Run: centsible-llm"
if (($env:PATH -split ";") -notcontains $bin) { Write-Host "Add $bin to your PATH first." }
