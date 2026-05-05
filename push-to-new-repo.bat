@echo off
REM Push Smart Attendance System to GitHub
REM Repository: https://github.com/Arulmurugan0613/Smart-Attendence-System.git

echo ==========================================
echo Smart Attendance System - GitHub Push
echo ==========================================
echo.
echo Repository: Smart-Attendence-System
echo.

REM Check if git is installed
git --version >nul 2>&1
if %errorlevel% neq 0 (
    echo X Git is not installed!
    echo.
    echo Please install Git from: https://git-scm.com/download/win
    echo.
    pause
    exit /b 1
)

echo √ Git is installed
echo.

REM Remove existing .git if present
if exist ".git" (
    echo Removing old git repository...
    rmdir /s /q .git
    echo √ Old repository removed
    echo.
)

REM Initialize new repository
echo Initializing Git repository...
git init
echo √ Git initialized
echo.

REM Configure git user
echo Configuring Git user...
git config user.name "Arulmurugan0613"
git config user.email "arulmurugan0613@gmail.com"
echo √ Git configured
echo.

REM Create README.md
echo Creating README.md...
echo # Smart-Attendence-System > README.md
echo. >> README.md
echo Browser-based face recognition attendance system built with Flask, OpenCV, and face_recognition library. >> README.md
echo. >> README.md
echo ## Features >> README.md
echo - Real-time face recognition >> README.md
echo - Web-based interface >> README.md
echo - Automatic attendance marking >> README.md
echo - Reports and analytics >> README.md
echo - CSV export >> README.md
echo. >> README.md
echo ## Quick Start >> README.md
echo ```bash >> README.md
echo # Windows >> README.md
echo start.bat >> README.md
echo ``` >> README.md
echo. >> README.md
echo Open browser: http://localhost:5000 >> README.md
echo. >> README.md
echo ## Demo Users >> README.md
echo - Arul >> README.md
echo - Kavin >> README.md
echo - Murugan >> README.md
echo √ README.md created
echo.

REM Add all files
echo Adding files to Git...
git add .
echo √ Files added
echo.

REM Commit
echo Committing changes...
git commit -m "first commit"
if %errorlevel% neq 0 (
    echo Note: Commit may have failed or no changes to commit
)
echo.

REM Rename branch to main
echo Renaming branch to main...
git branch -M main
echo √ Branch renamed
echo.

REM Add remote
echo Adding remote repository...
git remote add origin https://github.com/Arulmurugan0613/Smart-Attendence-System.git
echo √ Remote added
echo.

REM Push to GitHub
echo ==========================================
echo Pushing to GitHub...
echo ==========================================
echo.
echo You will be prompted for credentials:
echo Username: Arulmurugan0613
echo Password: Use your Personal Access Token
echo.
echo Don't have a token? Create one at:
echo https://github.com/settings/tokens
echo.

git push -u origin main

if %errorlevel% equ 0 (
    echo.
    echo ==========================================
    echo √ SUCCESS! Code pushed to GitHub
    echo ==========================================
    echo.
    echo View your repository at:
    echo https://github.com/Arulmurugan0613/Smart-Attendence-System
    echo.
    echo Next steps:
    echo 1. Go to https://render.com
    echo 2. Sign up with GitHub
    echo 3. Create Web Service from your repository
    echo 4. Your app will be live in 5-10 minutes!
    echo.
) else (
    echo.
    echo ==========================================
    echo X Push failed
    echo ==========================================
    echo.
    echo Common issues:
    echo 1. Authentication failed - Use Personal Access Token
    echo 2. Repository doesn't exist - Create it on GitHub first
    echo 3. Network issues - Check your internet connection
    echo.
    echo To create the repository:
    echo 1. Go to https://github.com/new
    echo 2. Repository name: Smart-Attendence-System
    echo 3. Click "Create repository"
    echo 4. Run this script again
    echo.
)

pause
