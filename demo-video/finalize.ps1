$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot
$env:PYTHONPATH = "$(Join-Path $root 'target/qa-python');$env:PYTHONPATH"
$ffmpeg = (& python -c 'import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())').Trim()
$inputVideo = Join-Path $PSScriptRoot 'sequences/desktop.mkv'
$srt = (Join-Path $PSScriptRoot 'subtitles_fr.srt').Replace('\','/')
$output = Join-Path $PSScriptRoot 'EBank_Demonstration_Massane_FatimaZahra.mp4'
if (!(Test-Path $inputVideo)) { throw 'La capture desktop.mkv est absente.' }
& $ffmpeg -hide_banner -y -i $inputVideo -vf "subtitles='$srt':force_style='FontName=Arial,FontSize=24,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,BorderStyle=1,Outline=2,Shadow=1,Alignment=2,MarginV=34'" -c:v libx264 -preset medium -crf 21 -pix_fmt yuv420p -movflags +faststart -an $output
if ($LASTEXITCODE) { throw 'Assemblage sous-titré impossible. Vérifier libass dans FFmpeg.' }
& $ffmpeg -hide_banner -i $output -f null NUL 2>&1 | Select-String 'Video:|Duration:' | ForEach-Object { $_.Line }
if ($LASTEXITCODE) { throw 'Vérification FFmpeg échouée.' }
Write-Output "MP4 créé : $output"
