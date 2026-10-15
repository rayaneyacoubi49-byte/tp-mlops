# Rejoue l'integralite du TP MLOps
python donnees.py

if ($LASTEXITCODE -ne 0) {
    throw "Erreur pendant la generation des donnees"
}

$experiments = @(
    @(100, 4),
    @(200, 8),
    @(300, 12),
    @(500, 16),
    @(600, 24)
)

foreach ($p in $experiments) {
    python src/train.py $p[0] $p[1]

    if ($LASTEXITCODE -ne 0) {
        throw "Erreur pendant un entrainement"
    }
}

Write-Host "TP1 termine - consultez http://127.0.0.1:5000"
