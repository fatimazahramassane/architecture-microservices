$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot
foreach ($tool in 'docker','java','mvn','npm.cmd','python','git') {
    Get-Command $tool -ErrorAction Stop | Select-Object Name,Source
}
$lines = Get-Content -LiteralPath (Join-Path $root '.env')
foreach ($name in 'AI_PROVIDER','GEMINI_API_KEY','TELEGRAM_BOT_TOKEN','TELEGRAM_BOT_USERNAME') {
    if (!($lines -match "^$name=\S+")) { throw "Variable absente : $name" }
    Write-Output "$name OK"
}
docker info --format '{{.NCPU}} CPU, {{.MemTotal}} octets'
if ($LASTEXITCODE) { throw 'Docker indisponible' }
