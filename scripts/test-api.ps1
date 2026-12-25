Push-Location "$PSScriptRoot/.."
try {
    $env:PYTHONPATH="$PWD/target/qa-python;$env:PYTHONPATH"
    python -B tests/browser.py
    if ($LASTEXITCODE) { throw 'Echec du parcours Angular' }
} finally { Pop-Location }
