Push-Location "$PSScriptRoot/.."
try {
    docker compose --env-file .env --env-file .env.bank up -d --no-deps notification
    if ($LASTEXITCODE) { throw 'Echec Docker Compose' }
} finally { Pop-Location }
