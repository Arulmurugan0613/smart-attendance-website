# 🚀 Deploy to GitHub - Step by Step Guide

## Your GitHub Repository
**https://github.com/Arulmurugan0613/AIDLC**

---

## 📋 Prerequisites

### 1. Install Git (if not installed)

**Download Git for Windows:**
https://git-scm.com/download/win

**Install with default settings**, then restart your terminal.

---

## 🎯 Deployment Steps

### Step 1: Open Terminal in web-app folder

```bash
cd "C:\Users\Arul Murugan\Downloads\aidlc-workflows (1)\aidlc-workflows\web-app"
```

### Step 2: Initialize Git Repository

```bash
git init
```

### Step 3: Configure Git (First Time Only)

```bash
git config --global user.name "Arulmurugan0613"
git config --global user.email "your-email@example.com"
```

**Replace `your-email@example.com` with your actual email**

### Step 4: Add All Files

```bash
git add .
```

### Step 5: Commit Files

```bash
git commit -m "Smart Attendance Web Application - Initial Commit"
```

### Step 6: Add Remote Repository

```bash
git remote add origin https://github.com/Arulmurugan0613/AIDLC.git
```

### Step 7: Push to GitHub

```bash
git branch -M main
git push -u origin main
```

**You'll be prompted for GitHub credentials:**
- Username: `Arulmurugan0613`
- Password: Use **Personal Access Token** (not your GitHub password)

---

## 🔑 Create GitHub Personal Access Token

If you don't have a token:

1. Go to: https://github.com/settings/tokens
2. Click **"Generate new token"** → **"Generate new token (classic)"**
3. Name: `AIDLC-Deploy`
4. Select scopes: ✅ **repo** (all)
5. Click **"Generate token"**
6. **Copy the token** (you won't see it again!)
7. Use this token as password when pushing

---

## ✅ Verify Upload

After pushing, go to:
**https://github.com/Arulmurugan0613/AIDLC**

You should see all your files!

---

## 🌐 Deploy to Render (Free Hosting)

### Step 1: Go to Render

https://render.com

### Step 2: Sign Up with GitHub

Click **"Get Started"** → **"Sign up with GitHub"**

### Step 3: Create Web Service

1. Click **"New +"** → **"Web Service"**
2. Connect your repository: **AIDLC**
3. Configure:
   - **Name**: `smart-attendance`
   - **Root Directory**: `web-app` (important!)
   - **Environment**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app`
   - **Instance Type**: `Free`
4. Click **"Create Web Service"**

### Step 4: Wait for Deployment (5-10 minutes)

Render will:
- Install dependencies
- Build your application
- Deploy it

### Step 5: Get Your Live URL

Your website will be live at:
**https://smart-attendance.onrender.com**

(or whatever name you chose)

---

## 📝 Update README on GitHub

After uploading, update the README:

1. Go to: https://github.com/Arulmurugan0613/AIDLC
2. Click on `README.md`
3. Click **Edit** (pencil icon)
4. Replace content with content from `GITHUB_README.md`
5. Update:
   - Replace `yourusername` with `Arulmurugan0613`
   - Add your email
   - Add live demo URL
6. Click **"Commit changes"**

---

## 🎉 You're Done!

Your project is now:
- ✅ On GitHub: https://github.com/Arulmurugan0613/AIDLC
- ✅ Live on Render: https://smart-attendance.onrender.com
- ✅ Accessible from anywhere!

---

## 🐛 Troubleshooting

### Git Not Recognized

**Solution**: Install Git from https://git-scm.com/download/win

### Authentication Failed

**Solution**: Use Personal Access Token instead of password

### Push Rejected

**Solution**: 
```bash
git pull origin main --allow-unrelated-histories
git push -u origin main
```

### Render Build Fails

**Solution**: Check that:
- Root Directory is set to `web-app`
- Build command is correct
- requirements.txt exists

---

## 📞 Need Help?

If you encounter issues:
1. Check error messages carefully
2. Verify all commands were typed correctly
3. Ensure you're in the correct directory
4. Make sure Git is installed

---

**Good luck with your deployment! 🚀**
