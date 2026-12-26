$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot
$pidFile = Join-Path $root 'target/demo-video-capture.pid'
if (!(Test-Path $pidFile)) { throw 'Aucune capture gérée par le script n’est active.' }
$captureId = [int](Get-Content -LiteralPath $pidFile -Raw).Trim()
$capture = Get-Process -Id $captureId -ErrorAction Stop
if ($capture.ProcessName -notlike 'ffmpeg*') { throw 'Le PID enregistré ne correspond pas à FFmpeg. Arrêt refusé.' }
Stop-Process -Id $captureId
Remove-Item -LiteralPath $pidFile
Write-Output 'Capture arrêtée. Le flux MPEG-TS reste lisible et peut être assemblé.'
