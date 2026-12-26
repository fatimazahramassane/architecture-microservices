param([Parameter(Mandatory=$true)][guid]$ReferenceId)
Set-Location $PSScriptRoot
$ref = "EB-$ReferenceId"
$sql = "update outbox set sent=false where reference='$ref' and payload::jsonb->>'eventType'='CreditRequestDecidedEvent' and sent returning payload::jsonb->>'eventId';"
docker compose --env-file .env --env-file .env.bank exec -T db psql -U credit -d credit -c $sql
if($LASTEXITCODE){throw "Échec du rejeu"}