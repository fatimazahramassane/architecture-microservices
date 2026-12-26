$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
if(Test-Path "$HOME/.jdks/openjdk-21.0.2"){ $env:JAVA_HOME="$HOME\.jdks\openjdk-21.0.2" }
# Les JVM lisent les JAR montes pendant toute leur execution.
if (Test-Path .env.bank) {
    $active = docker compose --env-file .env --env-file .env.bank ps --status running --services
    if ($LASTEXITCODE) { throw 'Verification Docker impossible' }
    $mounted = @($active | Where-Object { $_ -in 'credit','audit','notification','gateway','config','discovery','web' })
    if ($mounted.Count) {
        docker compose --env-file .env --env-file .env.bank stop @mounted
        if ($LASTEXITCODE) { throw 'Arret des composants E-Bank impossible' }
    }
}
foreach($module in 'bank','gateway-service','config-service','discovery-service'){
    mvn -B -ntp -f $module package "-DskipTests=$($module -ne 'bank')"
    if($LASTEXITCODE){throw "Échec Maven $module"}
}
Push-Location ecom-client-ang
try {
    npm.cmd ci
    if($LASTEXITCODE){throw "Échec npm"}
    npm.cmd run build
    if($LASTEXITCODE){throw "Échec Angular"}
} finally { Pop-Location }