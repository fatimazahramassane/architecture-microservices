$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
if(Test-Path "$HOME/.jdks/openjdk-21.0.2"){ $env:JAVA_HOME="$HOME\.jdks\openjdk-21.0.2" }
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