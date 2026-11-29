# Tiles rendered preview frames into labelled contact sheets.
# Usage: powershell -File contact_sheet.ps1 [-Step 2] [-Fps 2] [-Cols 5] [-Rows 4]
param([int]$Step = 2, [double]$Fps = 2, [int]$Cols = 5, [int]$Rows = 4, [int]$TW = 384, [int]$TH = 216,
      [string]$In = '', [string]$Out = '', [int]$From = 0, [int]$To = 99999)
Add-Type -AssemblyName System.Drawing
if (-not $In)  { $In  = Join-Path $PSScriptRoot '..\..\Saved\PreviewRender' }
if (-not $Out) { $Out = Join-Path $PSScriptRoot '..\..\Saved\PreviewSheets' }
New-Item -ItemType Directory -Force $Out | Out-Null
Get-ChildItem $Out -Filter *.jpg -ErrorAction SilentlyContinue | Remove-Item
$files = Get-ChildItem $In -Filter 'frame_*.jpg' | Sort-Object Name | Where-Object {
  $n = [int]($_.BaseName -replace '\D', ''); ($n % $Step -eq 0) -and $n -ge $From -and $n -le $To }
$per = $Cols * $Rows; $sheet = 0
$font = New-Object System.Drawing.Font('Arial', 14, [System.Drawing.FontStyle]::Bold)
for ($i = 0; $i -lt $files.Count; $i += $per) {
  $bmp = New-Object System.Drawing.Bitmap ($Cols * $TW), ($Rows * $TH)
  $g = [System.Drawing.Graphics]::FromImage($bmp); $g.Clear([System.Drawing.Color]::Black)
  for ($j = 0; $j -lt $per -and ($i + $j) -lt $files.Count; $j++) {
    $f = $files[$i + $j]; $img = [System.Drawing.Image]::FromFile($f.FullName)
    $x = ($j % $Cols) * $TW; $y = [math]::Floor($j / $Cols) * $TH
    $g.DrawImage($img, $x, $y, $TW - 2, $TH - 2); $img.Dispose()
    $n = [int]($f.BaseName -replace '\D', ''); $t = '{0:0.0}s' -f ($n / $Fps)
    $g.FillRectangle([System.Drawing.Brushes]::Black, $x, $y, 62, 22)
    $g.DrawString($t, $font, [System.Drawing.Brushes]::Yellow, $x + 2, $y + 2)
  }
  $path = Join-Path $Out ('sheet_{0:00}.jpg' -f $sheet); $bmp.Save($path, [System.Drawing.Imaging.ImageFormat]::Jpeg)
  $g.Dispose(); $bmp.Dispose(); $sheet++
}
"sheets: $sheet in $((Resolve-Path $Out).Path)"
