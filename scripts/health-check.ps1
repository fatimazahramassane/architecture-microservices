python -B "$PSScriptRoot/../tests/wait.py"
if ($LASTEXITCODE) { throw 'Services indisponibles' }
