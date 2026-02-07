$ErrorActionPreference = "Stop"
$GITHUB_USERNAME = "aurachatgpt1-wq"
$REPO_NAME = "aria-backend"
$BRANCH = "main"

Write-Host "Pushing AriA to GitHub..." -ForegroundColor Green

# Stage
git add .

# Commit
git commit -m "Initial commit: AriA v0.0.3"

# Remote
$remote = git remote -v 2>$null
if ($remote -like "*origin*") {
    Write-Host "Remote already configured" -ForegroundColor Green
} else {
    git remote add origin "https://github.com/$GITHUB_USERNAME/$REPO_NAME.git"
    Write-Host "Remote added" -ForegroundColor Green
}

# Branch & Push
git branch -M $BRANCH
Write-Host "Pushing to GitHub (may ask for credentials)..." -ForegroundColor Yellow
git push -u origin $BRANCH --force

Write-Host ""
Write-Host "Done! Check: https://github.com/$GITHUB_USERNAME/$REPO_NAME" -ForegroundColor Green
