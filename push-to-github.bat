@echo off
REM Smart Attendance System - GitHub Deployment Script
REM Repository: https://github.com/Arulmurugan0613/AIDLC

echo ==========================================
echo GitHub Deployment Script
echo ==========================================
echo.
echo Repository: https://github.com/Arulmurugan0613/AIDLC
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

REM Check if git is initialized
if not exist ".git" (
    echo Initializing Git repository...
    git init
    echo √ Git initialized
    echo.
)

REM Configure git user (if not configured)
git config user.name >nul 2>&1
if %errorlevel% neq 0 (
    echo Configuring Git user...
    git config --global user.name "Arulmurugan0613"
    echo Please enter your email:
    set /p email="Email: "
    git config --global user.email "%email%"
    echo √ Git configured
    echo.
)

REM Add all files
echo Adding files to Git...
git add .
echo √ Files added
echo.

REM Commit
echo Committing changes...
git commit -m "Smart Attendance Web Application - Initial Commit"
if %errorlevel% neq 0 (
    echo Note: No changes to commit or already committed
)
echo.

REM Add remote (if not exists)
git remote get-url origin >nul 2>&1
if %errorlevel% neq 0 (
    echo Adding remote repository...
    git remote add origin https://github.com/Arulmurugan0613/AIDLC.git
    echo √ Remote added
    echo.
)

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

git branch -M main
git push -u origin main

if %errorlevel% equ 0 (
    echo.
    echo ==========================================
    echo √ SUCCESS! Code pushed to GitHub
    echo ==========================================
    echo.
    echo View your repository at:
    echo https://github.com/Arulmurugan0613/AIDLC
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
    echo See DEPLOY_TO_GITHUB.md for detailed instructions
    echo.
)

pause
