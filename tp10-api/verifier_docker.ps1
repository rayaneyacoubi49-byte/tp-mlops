# A lancer depuis tp10-api, apres la construction de l'image.
$ErrorActionPreference = "Stop"

$image = "fraude-api:securisee"
$python = "..\.venv\Scripts\python.exe"
# Python du Microsoft Store peut rediriger LOCALAPPDATA dans son cache prive.
$secrets = & $python -c "from init_local import DOSSIER; print(DOSSIER.resolve(strict=True))"
if ($LASTEXITCODE -ne 0 -or !(Test-Path -LiteralPath "$secrets\.env")) { throw "Executer init_local.py" }
$nom = "tp10-verification-" + [guid]::NewGuid().ToString("N").Substring(0, 8)

$historique = docker history --no-trunc $image
if ($LASTEXITCODE -ne 0 -or $historique -match "API_KEY") {
    throw "Historique absent ou mention de la cle"
}
$utilisateur = docker image inspect --format '{{.Config.User}}' $image
if ($LASTEXITCODE -ne 0 -or $utilisateur -ne "app") { throw "USER incorrect" }
docker run --rm --network none --cap-drop ALL $image sh -c '! printenv API_KEY >/dev/null && test ! -e /app/.env && test ! -e /app/certs && test ! -e /certs && test ! -e /app/api/main_lent.py && test ! -e /app/api/brouillon.py && python -m pip check'
if ($LASTEXITCODE -ne 0) { throw "Controle de l'image en echec" }
Write-Output "Image sans API_KEY, .env, certificats ni variantes de test"

# Temoin ephemere sans serveur, secret, reseau ni montage hote.
Write-Output "Temoin isole"
docker run --rm --network none --cap-drop ALL --security-opt no-new-privileges python:3.13-slim sh -c 'whoami && mkdir /models && touch /models/temoin && ls -l /models'
if ($LASTEXITCODE -ne 0) { throw "Echec du temoin" }

$cid = docker run -d --rm --name $nom --cap-drop ALL --security-opt no-new-privileges `
    --env-file "$secrets\.env" --mount "type=bind,source=$secrets\certs,target=/certs,readonly" `
    -p 127.0.0.1:8082:8000 $image
if ($LASTEXITCODE -ne 0 -or $cid -notmatch '^[a-f0-9]{64}$') { throw "Echec du lancement" }
try {
    Write-Output "Service securise"
    docker exec $cid whoami
    if ($LASTEXITCODE -ne 0) { throw "whoami en echec" }
    docker exec $cid id
    docker exec $cid sh -c 'if touch models/temoin 2>&1; then exit 1; fi; test ! -e models/temoin && test ! -w models/model.pkl && ls -l models'
    if ($LASTEXITCODE -ne 0) { throw "Le modele ou son repertoire est modifiable" }
    $empreinte = docker exec $cid sha256sum models/model.pkl
    if ($LASTEXITCODE -ne 0 -or ($empreinte -split ' ')[0] -ne (Get-FileHash models/model.pkl).Hash) {
        throw "Modele different"
    }
    Write-Output $empreinte
    & $python verifier_https.py --port 8082
    if ($LASTEXITCODE -ne 0) { throw "Verification HTTPS en echec" }
    # Uvicorn et le journal Python utilisent stderr sous PowerShell 5.1.
    $ErrorActionPreference = "Continue"
    $journal = docker logs $cid 2>&1 | ForEach-Object { "$_" }
    $ErrorActionPreference = "Stop"
    if ($LASTEXITCODE -ne 0) { throw "Lecture des journaux impossible" }
    $cle = (Get-Content -LiteralPath "$secrets\.env" | Where-Object { $_ -like 'API_KEY=*' }) -replace '^API_KEY=', ''
    if (-not $cle -or $journal -match [regex]::Escape($cle) -or $journal -match 'montant|anciennete|X-API-Key') {
        throw "Verifier la confidentialite du journal"
    }
    $evenements = $journal | Where-Object { $_ -like '{*' } | ForEach-Object { $_ | ConvertFrom-Json }
    if ($evenements.Count -ne 11) { throw "Nombre de lignes JSON inattendu" }
    $evenements | Group-Object statut | Select-Object Name, Count | Format-Table
    $evenements | Where-Object { $_.probabilite } | ConvertTo-Json -Compress
} finally {
    docker stop --time 10 $cid | Out-Null
}
