# Renders the demo cinematic to JPG frames with Movie Scene Capture (editor must be closed).
# Usage: powershell -File Tools\Build\render_preview.ps1 [-Fps 2] [-ResX 960] [-ResY 540] [-Out <folder>]
param([int]$Fps = 2, [int]$ResX = 960, [int]$ResY = 540, [string]$Out = '')
$Engine  = 'C:\Program Files\Epic Games\UE_5.8\Engine\Binaries\Win64'
$Project = (Resolve-Path (Join-Path $PSScriptRoot '..\..\KingdomReborn.uproject')).Path
if (-not $Out) { $Out = Join-Path $PSScriptRoot '..\..\Saved\PreviewRender' }
New-Item -ItemType Directory -Force $Out | Out-Null
$Out = (Resolve-Path $Out).Path
Get-ChildItem $Out -Filter *.jpg -ErrorAction SilentlyContinue | Remove-Item
$Log = Join-Path $PSScriptRoot 'logs\render_preview.log'
$args = @(
  "`"$Project`"", '/Game/FallenKing/Maps/L_FallenKing_Demo', '-game',
  '-MovieSceneCaptureType="/Script/MovieSceneCapture.AutomatedLevelSequenceCapture"',
  '-LevelSequence="/Game/FallenKing/Cinematics/LS_FallenKing_Demo"',
  "-MovieFolder=`"$Out`"", '-MovieName="frame_{frame}"', '-MovieFormat=JPG', "-MovieFrameRate=$Fps",
  '-MovieQuality=85', '-MovieWarmUpFrames=30', '-MovieDelayBeforeWarmUp=2', '-NoLoadingScreen', '-NoScreenMessages',
  "-ResX=$ResX", "-ResY=$ResY", '-ForceRes', '-windowed', '-NoSound', '-unattended', '-nosplash', "-abslog=`"$Log`""
)
$p = Start-Process -FilePath "$Engine\UnrealEditor.exe" -ArgumentList $args -PassThru -Wait
"exit code: $($p.ExitCode)"
"frames: " + (Get-ChildItem $Out -Filter *.jpg).Count + " in $Out"
