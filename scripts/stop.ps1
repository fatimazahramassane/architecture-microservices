Push-Location "$PSScriptRoot/.."
try {
    docker compose --env-file .env --env-file .env.bank --profile telegram stop
    if ($LASTEXITCODE) { throw 'Echec Docker Compose' }
} finally { Pop-Location }
