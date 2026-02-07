$ErrorActionPreference = "Stop"

$GITHUB_USERNAME = "aurachatgpt1-wq"
$REPO_NAME = "aria-backend"
$BRANCH = "main"

Write-Host "==========================================" -ForegroundColor Green
Write-Host "ARIA - GitHub Deployment" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Green
Write-Host ""

# Find git
Write-Host "[1/5] Cercando git..." -ForegroundColor Yellow
$gitPath = (Get-Command git -ErrorAction SilentlyContinue).Source
if (-not $gitPath) { $gitPath = "git" }
Write-Host "✓ Git: $gitPath" -ForegroundColor Green
Write-Host ""

# Check repo
Write-Host "[2/5] Controllando il repository..." -ForegroundColor Yellow
if ((Test-Path ".git") -eq $false) {
    Write-Host "✗ Errore: Non sei nella cartella del repository!" -ForegroundColor Red
    exit 1
}
Write-Host "✓ Repository trovato" -ForegroundColor Green
Write-Host ""

# Stage and commit
Write-Host "[3/5] Preparando il commit..." -ForegroundColor Yellow
& $gitPath add .
if ($LASTEXITCODE -ne 0) {
    Write-Host "✗ Errore nello staging" -ForegroundColor Red
    exit 1
}
Write-Host "✓ File staged" -ForegroundColor Green

& $gitPath commit -m "Initial commit: AriA v0.0.3 - Production RAG system with stateful conversations"
if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ Commit creato" -ForegroundColor Green
} else {
    Write-Host "⚠ Nessun file nuovo da committare" -ForegroundColor Yellow
}
Write-Host ""

# Configure remote
Write-Host "[4/5] Configurando il remote GitHub..." -ForegroundColor Yellow
$REMOTE_URL = "https://github.com/$GITHUB_USERNAME/$REPO_NAME.git"
$remoteCheck = & $gitPath remote -v 2>$null | Select-String "origin"
if ($remoteCheck) {
    Write-Host "✓ Remote 'origin' già configurato" -ForegroundColor Green
} else {
    & $gitPath remote add origin $REMOTE_URL
    Write-Host "✓ Remote aggiunto: $REMOTE_URL" -ForegroundColor Green
}
Write-Host ""

# Push
Write-Host "[5/5] Pushing su GitHub..." -ForegroundColor Yellow
Write-Host "   (Inserisci token GitHub quando richiesto)" -ForegroundColor Gray
Write-Host ""

& $gitPath branch -M $BRANCH
& $gitPath push -u origin $BRANCH --force

if ($LASTEXITCODE -eq 0) {
    Write-Host ""
    Write-Host "✓ SUCCESSO!" -ForegroundColor Green
    Write-Host ""
    Write-Host "Repository disponibile su:" -ForegroundColor Cyan
    Write-Host "https://github.com/$GITHUB_USERNAME/$REPO_NAME" -ForegroundColor Yellow
} else {
    Write-Host ""
    Write-Host "⚠ Errore durante il push" -ForegroundColor Yellow
    Write-Host "Se è un errore di autenticazione:" -ForegroundColor Gray
    Write-Host "  1. Genera token: https://github.com/settings/tokens" -ForegroundColor Gray
    Write-Host "  2. Usa il token come password" -ForegroundColor Gray
    exit 1
}
