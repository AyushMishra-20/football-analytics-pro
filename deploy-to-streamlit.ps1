# PowerShell script to deploy to Streamlit Cloud
# Run this script from the project directory

Write-Host "🚀 Streamlit Cloud Deployment Script" -ForegroundColor Cyan
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host ""

# Check if git is installed
try {
    $gitVersion = git --version
    Write-Host "✅ Git is installed: $gitVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ Git is not installed. Please install Git first." -ForegroundColor Red
    Write-Host "Download from: https://git-scm.com/download/win" -ForegroundColor Yellow
    exit 1
}

Write-Host ""
Write-Host "Current directory: $(Get-Location)" -ForegroundColor Yellow
Write-Host ""

# Check if already a git repository
if (Test-Path .git) {
    Write-Host "✅ Git repository already initialized" -ForegroundColor Green
} else {
    Write-Host "📦 Initializing Git repository..." -ForegroundColor Yellow
    git init
    Write-Host "✅ Git repository initialized" -ForegroundColor Green
}

Write-Host ""
Write-Host "📝 Adding all files..." -ForegroundColor Yellow
git add .

Write-Host ""
Write-Host "💾 Committing changes..." -ForegroundColor Yellow
git commit -m "Ready for Streamlit Cloud deployment" 2>&1 | Out-Null

if ($LASTEXITCODE -eq 0) {
    Write-Host "✅ Files committed successfully" -ForegroundColor Green
} else {
    Write-Host "⚠️  No changes to commit (or already committed)" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host "Next Steps:" -ForegroundColor Cyan
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "1. Create a GitHub repository:" -ForegroundColor White
Write-Host "   - Go to: https://github.com/new" -ForegroundColor Yellow
Write-Host "   - Name it: football-analytics-pro" -ForegroundColor Yellow
Write-Host "   - Make it PUBLIC (required for free Streamlit Cloud)" -ForegroundColor Yellow
Write-Host "   - Click 'Create repository'" -ForegroundColor Yellow
Write-Host ""
Write-Host "2. Push to GitHub (replace YOUR_USERNAME with your GitHub username):" -ForegroundColor White
Write-Host "   git remote add origin https://github.com/YOUR_USERNAME/football-analytics-pro.git" -ForegroundColor Cyan
Write-Host "   git branch -M main" -ForegroundColor Cyan
Write-Host "   git push -u origin main" -ForegroundColor Cyan
Write-Host ""
Write-Host "3. Deploy on Streamlit Cloud:" -ForegroundColor White
Write-Host "   - Go to: https://share.streamlit.io" -ForegroundColor Yellow
Write-Host "   - Sign in with GitHub" -ForegroundColor Yellow
Write-Host "   - Click 'New app'" -ForegroundColor Yellow
Write-Host "   - Select your repository" -ForegroundColor Yellow
Write-Host "   - Main file: dashboard/enhanced_app.py" -ForegroundColor Yellow
Write-Host "   - Click 'Deploy'" -ForegroundColor Yellow
Write-Host ""
Write-Host "4. Add API keys (optional):" -ForegroundColor White
Write-Host "   - Click '⋮' → 'Settings' → 'Secrets'" -ForegroundColor Yellow
Write-Host "   - Add FOOTBALL_DATA_API_KEY and RAPID_API_KEY" -ForegroundColor Yellow
Write-Host ""
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host "✅ Ready to deploy!" -ForegroundColor Green
Write-Host ""
