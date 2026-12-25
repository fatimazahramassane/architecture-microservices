$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
if (!(Test-Path .env.bank)) {
    $bytes = New-Object byte[] 32
    [Security.Cryptography.RandomNumberGenerator]::Create().GetBytes($bytes)
    Set-Content .env.bank ("BOT_SECRET="+[Convert]::ToBase64String($bytes)) -Encoding ascii
}
foreach($file in 'bank/target/bank-runtime.jar','config-service/target/config-service-0.0.1-SNAPSHOT.jar','gateway-service/target/gateway-service-0.0.1-SNAPSHOT.jar','discovery-service/target/discovery-service-0.0.1-SNAPSHOT.jar','ecom-client-ang/dist/ecom-client-ang/browser/index.html'){
    if(!(Test-Path -LiteralPath $file -PathType Leaf)){throw "Compiler avec build-bank.ps1 avant le lancement. Fichier absent $file"}
}
docker compose --env-file .env --env-file .env.bank up -d --build @args
exit $LASTEXITCODE
