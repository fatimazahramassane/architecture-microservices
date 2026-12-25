& "$PSScriptRoot/../start.ps1" @args
if ($LASTEXITCODE) { throw 'Echec du lancement' }
