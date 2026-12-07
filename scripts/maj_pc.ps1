# Tache planifiee Windows : horaires de Toulouse lus depuis ce PC puis envoyes sur GitHub.
# Tourne dans une copie dediee du depot (%LOCALAPPDATA%\Poolette-maj), jamais dans le dossier de travail.
$repo = Split-Path -Parent $PSScriptRoot
$log = Join-Path $env:LOCALAPPDATA 'Poolette-maj.log'
$env:PYTHONIOENCODING = 'utf-8'
$env:GIT_TERMINAL_PROMPT = '0'
$PSDefaultParameterValues['Out-File:Encoding'] = 'utf8'
[Console]::OutputEncoding = [Text.Encoding]::UTF8
Set-Location $repo

function Run($cmd) {
    Invoke-Expression "$cmd *>> `"$log`""
    if ($LASTEXITCODE -ne 0) { Add-Content $log "ECHEC : $cmd"; exit 1 }
}

Set-Content $log "--- $(Get-Date -Format s)"
Run 'git pull --quiet --rebase origin main'
Run 'python scripts/maj_pc.py'
Run 'git add site/data/horaires.json site/data/en_bref.json'
git diff --cached --quiet
if ($LASTEXITCODE -ne 0) {
    Run 'git commit --quiet -m "Horaires de Toulouse (mise a jour depuis le PC)"'
    Run 'git pull --quiet --rebase -X theirs origin main'
    Run 'git push --quiet origin main'
}
Add-Content $log 'OK'
