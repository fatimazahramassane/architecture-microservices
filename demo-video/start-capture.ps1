$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot
$env:PYTHONPATH = "$(Join-Path $root 'target/qa-python');$env:PYTHONPATH"
$ffmpeg = (& python -c 'import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())').Trim()
if (!(Test-Path $ffmpeg)) { throw 'FFmpeg portable introuvable dans target/qa-python' }
$dir = Join-Path $PSScriptRoot 'sequences'
New-Item -ItemType Directory -Force -Path $dir | Out-Null
$output = Join-Path $dir 'desktop.mkv'
if (Test-Path $output) { throw 'Une capture existe déjà. Déplace-la avant de recommencer.' }
Write-Output 'Capture de bureau active. Arrêter avec Ctrl+C dans cette console.'
& $ffmpeg -hide_banner -loglevel warning -f gdigrab -framerate 30 -draw_mouse 1 -i desktop -vf 'scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2' -c:v libx264 -preset ultrafast -crf 22 -pix_fmt yuv420p -f matroska $output
