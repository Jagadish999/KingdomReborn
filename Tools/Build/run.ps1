# Runs one of the Fallen King build scripts headless (editor must be closed).
# Usage: powershell -File Tools\Build\run.ps1 <script.py> [-Full]
#   default: runs as a commandlet (-run=pythonscript)
#   -Full  : boots the full editor and runs the script with -ExecutePythonScript (needed for level/actor work)
param([Parameter(Mandatory)][string]$Script, [switch]$Full)
$ErrorActionPreference = 'Stop'
$Engine  = 'C:\Program Files\Epic Games\UE_5.8\Engine\Binaries\Win64'
$Project = Resolve-Path (Join-Path $PSScriptRoot '..\..\KingdomReborn.uproject')
$ScriptPath = (Resolve-Path (Join-Path $PSScriptRoot $Script)).Path
$Log = Join-Path $PSScriptRoot ("logs\" + [IO.Path]::GetFileNameWithoutExtension($Script) + ".log")
New-Item -ItemType Directory -Force (Split-Path $Log) | Out-Null
if ($Full) {
    & "$Engine\UnrealEditor-Cmd.exe" $Project "-ExecutePythonScript=$ScriptPath" -unattended -nosplash -nop4 -NoSound -stdout -FullStdOutLogOutput "-abslog=$Log" | Out-Null
} else {
    & "$Engine\UnrealEditor-Cmd.exe" $Project -run=pythonscript "-script=$ScriptPath" -unattended -nosplash -nop4 -NoSound -stdout -FullStdOutLogOutput "-abslog=$Log" | Out-Null
}
"exit code: $LASTEXITCODE"
Select-String -Path $Log -Pattern 'FK>|Error' | Where-Object { $_.Line -notmatch 'GameFeatureData|LogInit: Display' } | Select-Object -Last 150 | ForEach-Object { $_.Line -replace '^\[[^\]]*\]\[[^\]]*\]', '' }
