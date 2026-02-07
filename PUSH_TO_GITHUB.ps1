# ============================================
# ARIA - Automatic GitHub Push Script
# ============================================
# Esegui: PowerShell -ExecutionPolicy Bypass -File PUSH_TO_GITHUB.ps1

$ErrorActionPreference = "Stop"

# Configuration
$GITHUB_USERNAME = "aurachatgpt1-wq"
$REPO_NAME = "aria-backend"
$BRANCH = "main"

Write-Host "==========================================" -ForegroundColor Green
Write-Host "ARIA - GitHub Deployment Script" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Green
Write-Host ""

# Step 1: Check git availability
Write-Host "[1/5] Cercando git..." -ForegroundColor Yellow
$gitPath = & {
    $gitExe = @(
        "C:\Program Files\Git\cmd\git.exe",
        "C:\Program Files (x86)\Git\cmd\git.exe",
        "$(Get-Command git -ErrorAction SilentlyContinue | Select-Object -ExpandProperty Source)"
    ) | Where-Object { Test-Path $_ } | Select-Object -First 1
    if ($gitExe) { $gitExe } else { "git" }
}

Write-Host "✓ Git trovato: $gitPath" -ForegroundColor Green
Write-Host ""

# Step 2: Check repository status
Write-Host "[2/5] Controllando lo stato del repository..." -ForegroundColor Yellow
$cd = Get-Location
if ((Test-Path ".git") -eq $false) {
    Write-Host "✗ Errore: Non sei nella cartella del repository!" -ForegroundColor Red
    Write-Host "   Posizionati in: C:\Users\Brahim\Desktop\VisualStudioCode\aria-backend-main" -ForegroundColor Yellow
    exit 1
}
Write-Host "✓ Repository trovato" -ForegroundColor Green
Write-Host ""

# Step 3: Stage and commit
Write-Host "[3/5] Staging dei file e creazione del commit..." -ForegroundColor Yellow
& $gitPath add .
if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ File staged" -ForegroundColor Green
} else {
    Write-Host "✗ Errore nello staging" -ForegroundColor Red
    exit 1
}

$COMMIT_MSG = "Initial commit: AriA v0.0.3 - Production RAG system with stateful conversations"
& $gitPath commit -m $COMMIT_MSG
if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ Commit creato: $COMMIT_MSG" -ForegroundColor Green
} else {
    Write-Host "⚠ Nessun file da committare (probabilmente è già stato fatto)" -ForegroundColor Yellow
}
Write-Host ""

# Step 4: Configure remote
Write-Host "[4/5] Configurando il remote GitHub..." -ForegroundColor Yellow
$REMOTE_URL = "https://github.com/$GITHUB_USERNAME/$REPO_NAME.git"

# Check if remote already exists
$remoteExists = & $gitPath remote -v | Select-String "origin"
if ($remoteExists) {
    Write-Host "✓ Remote 'origin' già configurato" -ForegroundColor Green
    $remoteExists
} else {
    & $gitPath remote add origin $REMOTE_URL
    Write-Host "✓ Remote aggiunto: $REMOTE_URL" -ForegroundColor Green
}
Write-Host ""

# Step 5: Rename branch and push
Write-Host "[5/5] Pushing del codice su GitHub..." -ForegroundColor Yellow

# Check current branch
$currentBranch = & $gitPath rev-parse --abbrev-ref HEAD
Write-Host "   Branch corrente: $currentBranch" -ForegroundColor Gray

if ($currentBranch -ne $BRANCH) {
    Write-Host "   Rinominando branch a: $BRANCH" -ForegroundColor Gray
    & $gitPath branch -M $BRANCH
}

Write-Host "   Pushing... (aspetta qualche minuto se è il primo push)" -ForegroundColor Yellow
& $gitPath push -u origin $BRANCH --force

if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ Push completato!" -ForegroundColor Green
} else {
    Write-Host "⚠ Errore durante il push" -ForegroundColor Yellow
    Write-Host "   Se è un errore di autenticazione:" -ForegroundColor Gray
    Write-Host "   1. Genera un Personal Access Token: https://github.com/settings/tokens" -ForegroundColor Gray
    Write-Host "   2. Usa il token come password quando richiesto" -ForegroundColor Gray
    exit 1
}

Write-Host ""
Write-Host "==========================================" -ForegroundColor Green
Write-Host "✓ FATTO!" -ForegroundColor Green
Write-Host "==========================================" -ForegroundColor Green
Write-Host ""
Write-Host "Prossimi step:" -ForegroundColor Cyan
Write-Host "1. Verifica il repository su:" -ForegroundColor White
Write-Host "   https://github.com/$GITHUB_USERNAME/$REPO_NAME" -ForegroundColor Yellow
Write-Host ""
Write-Host "2. Se non esiste ancora, crea il repo:" -ForegroundColor White
Write-Host "   https://github.com/new" -ForegroundColor Yellow
Write-Host "   - Nome: $REPO_NAME" -ForegroundColor Yellow
Write-Host "   - Visibilità: Private (consigliato)" -ForegroundColor Yellow
Write-Host "   - NON inizializzare con README/gitignore" -ForegroundColor Yellow
Write-Host ""
