$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot
$env:PYTHONPATH = "$(Join-Path $root 'target/qa-python');$env:PYTHONPATH"
$ffmpeg = (& python -c 'import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())').Trim()
$sequenceDir = Join-Path $PSScriptRoot 'sequences'
$subtitles = (Join-Path $PSScriptRoot 'subtitles_fr.srt').Replace('\','/').Replace(':','\:')
$output = Join-Path $PSScriptRoot 'EBank_Demonstration_Massane_FatimaZahra.mp4'
$segments = @(Get-ChildItem -LiteralPath $sequenceDir -File | Where-Object { $_.Extension -in '.mkv','.webm','.ts' -and $_.Name -ne 'joined.mkv' } | Sort-Object Name)
if ($segments.Count -lt 1) { throw 'Aucune séquence MKV, WebM ou TS nommée.' }
$inputs = @()
$filters = @()
for ($index=0; $index -lt $segments.Count; $index++) {
    $inputs += @('-i', $segments[$index].FullName)
    $filters += "[$index:v:0]setpts=PTS-STARTPTS,fps=30,scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,setsar=1[v$index]"
}
$concatInputs = (@(0..($segments.Count-1) | ForEach-Object { "[v$_]" }) -join '')
$filters += "$concatInputs" + "concat=n=$($segments.Count):v=1:a=0[outv]"
$filterGraph = $filters -join ';'
$joined = Join-Path $sequenceDir 'joined.mkv'
& $ffmpeg -hide_banner -y @inputs -filter_complex $filterGraph -map '[outv]' -c:v libx264 -preset fast -crf 19 -pix_fmt yuv420p $joined
if ($LASTEXITCODE) { throw 'Assemblage des séquences originales impossible.' }
& $ffmpeg -hide_banner -y -i $joined -vf "subtitles='$subtitles':force_style='FontName=Arial,FontSize=24,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,BorderStyle=1,Outline=2,Shadow=1,Alignment=2,MarginV=34'" -c:v libx264 -preset medium -crf 21 -pix_fmt yuv420p -movflags +faststart -an $output
if ($LASTEXITCODE) { throw 'Assemblage sous-titré impossible. Vérifier libass et les horaires SRT.' }
& $ffmpeg -hide_banner -i $output -f null NUL 2>&1 | Select-String 'Video:|Duration:' | ForEach-Object { $_.Line }
if ($LASTEXITCODE) { throw 'Vérification FFmpeg échouée.' }
Write-Output "MP4 créé : $output"
