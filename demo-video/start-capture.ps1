param(
    [Parameter(Mandatory=$true)][ValidatePattern('^\d{2}_[a-z0-9_-]+$')][string]$Name,
    [switch]$Telegram
)
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot
$env:PYTHONPATH = "$(Join-Path $root 'target/qa-python');$env:PYTHONPATH"
$ffmpeg = (& python -c 'import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())').Trim()
if (!(Test-Path $ffmpeg)) { throw 'FFmpeg portable introuvable dans target/qa-python' }
$dir = Join-Path $PSScriptRoot 'sequences'
New-Item -ItemType Directory -Force -Path $dir | Out-Null
$output = Join-Path $dir "$Name.ts"
$pidFile = Join-Path $root 'target/demo-video-capture.pid'
if (Test-Path $output) { throw 'Cette séquence existe déjà.' }
if (Test-Path $pidFile) { throw 'Une capture précédente est encore déclarée. Lancer stop-capture.ps1.' }
if ($Telegram) {
    Add-Type -TypeDefinition 'using System; using System.Runtime.InteropServices; public static class ForegroundWindow { [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow(); [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr hWnd, out uint processId); }'
    [uint32]$foregroundId = 0
    [void][ForegroundWindow]::GetWindowThreadProcessId([ForegroundWindow]::GetForegroundWindow(), [ref]$foregroundId)
    $foregroundProcess = Get-Process -Id $foregroundId -ErrorAction SilentlyContinue
    if (!$foregroundProcess -or $foregroundProcess.ProcessName -ne 'Telegram') { throw 'Ouvrir Telegram Desktop et le chat E-Bank Assistant au premier plan, puis relancer la capture.' }
    $ffmpegArgs = @('-hide_banner','-loglevel','error','-f','gdigrab','-framerate','20','-draw_mouse','1','-offset_x','480','-offset_y','25','-video_size','600x700','-i','desktop','-vf','scale=900:1050:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,setsar=1','-c:v','libx264','-preset','ultrafast','-crf','23','-pix_fmt','yuv420p','-f','mpegts',$output)
} else {
    Write-Output 'La capture du bureau entier n’est pas utilisée pour les séquences sensibles.'
    throw 'Utiliser Chrome via record_browser.py pour une capture sans bureau.'
}
$stderr = Join-Path $root 'target/demo-video-capture.stderr.log'
$stdout = Join-Path $root 'target/demo-video-capture.stdout.log'
$process = Start-Process -FilePath $ffmpeg -ArgumentList $ffmpegArgs -WindowStyle Hidden -RedirectStandardError $stderr -RedirectStandardOutput $stdout -PassThru
Set-Content -LiteralPath $pidFile -Value $process.Id -Encoding ascii
Write-Output "Capture Telegram démarrée en arrière-plan (PID $($process.Id))."
Write-Output "Fichier local : $output"
