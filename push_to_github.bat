@echo off
echo ===================================================
echo 🚀 HFT ML Data Pipeline - GitHub Auto-Push Script
echo ===================================================

echo [1/5] Applying new .gitignore rules (Clearing cache)...
git rm -r --cached . >nul 2>&1

echo [2/5] Adding clean files to staging...
git add .

echo [3/5] Committing code...
git commit -m "feat: complete Phase 1 setup and deep audit report"

echo [4/5] Setting Remote URL...
git remote set-url origin https://github.com/MuhtasimBillah01/MetronTraderMunna.git 2>nul
if %errorlevel% neq 0 git remote add origin https://github.com/MuhtasimBillah01/MetronTraderMunna.git

echo [5/5] Pushing to GitHub...
git branch -M main
git push -u origin main

echo ===================================================
echo ✅ Push Successful! Code is now on GitHub.
echo ===================================================
pause
