# Deployment Guide - Smart Attendance Web Application

Complete guide for deploying the Smart Attendance System to various platforms.

## 📋 Table of Contents

1. [GitHub Setup](#github-setup)
2. [Local Development](#local-development)
3. [Heroku Deployment](#heroku-deployment)
4. [PythonAnywhere Deployment](#pythonanywhere-deployment)
5. [Docker Deployment](#docker-deployment)
6. [AWS Deployment](#aws-deployment)
7. [Render Deployment](#render-deployment)

---

## 🐙 GitHub Setup

### Step 1: Create GitHub Repository

1. Go to [GitHub](https://github.com) and sign in
2. Click **New Repository**
3. Repository name: `smart-attendance-web`
4. Description: `Browser-based face recognition attendance system`
5. Choose **Public** or **Private**
6. **DO NOT** initialize with README (we already have one)
7. Click **Create Repository**

### Step 2: Push Code to GitHub

```bash
# Navigate to web-app directory
cd web-app

# Initialize git (if not already done)
git init

# Add all files
git add .

# Commit
git commit -m "Initial commit: Smart Attendance Web Application"

# Add remote (replace YOUR_USERNAME with your GitHub username)
git remote add origin https://github.com/YOUR_USERNAME/smart-attendance-web.git

# Push to GitHub
git branch -M main
git push -u origin main
```

### Step 3: Verify Upload

1. Go to your GitHub repository
2. Verify all files are uploaded
3. Check that `.gitignore` is working (no `dataset/`, `venv/`, etc.)

---

## 💻 Local Development

### Setup

```bash
# Clone repository
git clone https://github.com/YOUR_USERNAME/smart-attendance-web.git
cd smart-attendance-web

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/macOS:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run application
python app.py
```

### Access Application

Open browser: **http://localhost:5000**

---

## 🚀 Heroku Deployment

### Prerequisites

- Heroku account (free tier available)
- Heroku CLI installed

### Step 1: Install Heroku CLI

**Windows:**
Download from: https://devcenter.heroku.com/articles/heroku-cli

**Linux/macOS:**
```bash
curl https://cli-assets.heroku.com/install.sh | sh
```

### Step 2: Login to Heroku

```bash
heroku login
```

### Step 3: Create Heroku App

```bash
# Create app (replace YOUR_APP_NAME)
heroku create YOUR_APP_NAME

# Or let Heroku generate name
heroku create
```

### Step 4: Configure Buildpacks

```bash
# Add Python buildpack
heroku buildpacks:add --index 1 heroku/python

# Add apt buildpack for system dependencies
heroku buildpacks:add --index 2 https://github.com/heroku/heroku-buildpack-apt
```

### Step 5: Create Aptfile

Create `Aptfile` in root directory:

```
libsm6
libxext6
libxrender-dev
libgomp1
libglib2.0-0
```

### Step 6: Deploy

```bash
# Add and commit Aptfile
git add Aptfile
git commit -m "Add Aptfile for Heroku"

# Push to Heroku
git push heroku main

# Open app
heroku open
```

### Step 7: View Logs

```bash
heroku logs --tail
```

### Troubleshooting Heroku

**Issue: Slug size too large**
- Solution: Use `.slugignore` to exclude unnecessary files

**Issue: dlib installation fails**
- Solution: Use prebuilt wheels or lighter alternatives

**Issue: Timeout errors**
- Solution: Increase timeout in `Procfile`:
  ```
  web: gunicorn app:app --timeout 120
  ```

---

## 🐍 PythonAnywhere Deployment

### Step 1: Create Account

1. Go to [PythonAnywhere](https://www.pythonanywhere.com/)
2. Sign up for free account

### Step 2: Upload Files

**Option A: Git Clone**
```bash
# In PythonAnywhere Bash console
git clone https://github.com/YOUR_USERNAME/smart-attendance-web.git
cd smart-attendance-web
```

**Option B: Upload Files**
- Use Files tab to upload zip file
- Extract in PythonAnywhere

### Step 3: Create Virtual Environment

```bash
# In Bash console
mkvirtualenv --python=/usr/bin/python3.9 attendance-env
workon attendance-env
pip install -r requirements.txt
```

### Step 4: Configure Web App

1. Go to **Web** tab
2. Click **Add a new web app**
3. Choose **Manual configuration**
4. Select **Python 3.9**

### Step 5: Configure WSGI File

Edit `/var/www/YOUR_USERNAME_pythonanywhere_com_wsgi.py`:

```python
import sys
import os

# Add project directory
project_home = '/home/YOUR_USERNAME/smart-attendance-web'
if project_home not in sys.path:
    sys.path.insert(0, project_home)

# Set environment variables
os.environ['FLASK_APP'] = 'app.py'

# Import Flask app
from app import app as application
```

### Step 6: Set Virtual Environment

In Web tab:
- Virtualenv: `/home/YOUR_USERNAME/.virtualenvs/attendance-env`

### Step 7: Reload Web App

Click **Reload** button in Web tab

### Access Application

Your app will be at: `https://YOUR_USERNAME.pythonanywhere.com`

---

## 🐳 Docker Deployment

### Step 1: Create Dockerfile

Create `Dockerfile` in root:

```dockerfile
FROM python:3.9-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    cmake \
    libopencv-dev \
    libsm6 \
    libxext6 \
    libxrender-dev \
    libgomp1 \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy requirements
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .

# Create directories
RUN mkdir -p dataset attendance

# Expose port
EXPOSE 5000

# Run application
CMD ["gunicorn", "-b", "0.0.0.0:5000", "--timeout", "120", "app:app"]
```

### Step 2: Create docker-compose.yml

```yaml
version: '3.8'

services:
  web:
    build: .
    ports:
      - "5000:5000"
    volumes:
      - ./dataset:/app/dataset
      - ./attendance:/app/attendance
      - ./encodings.pkl:/app/encodings.pkl
    environment:
      - FLASK_ENV=production
    restart: unless-stopped
```

### Step 3: Build and Run

```bash
# Build image
docker build -t smart-attendance .

# Run container
docker run -p 5000:5000 smart-attendance

# Or use docker-compose
docker-compose up -d
```

### Step 4: Access Application

Open browser: **http://localhost:5000**

---

## ☁️ AWS Deployment (EC2)

### Step 1: Launch EC2 Instance

1. Go to AWS Console → EC2
2. Launch Instance
3. Choose **Ubuntu Server 22.04 LTS**
4. Instance type: **t2.medium** (minimum)
5. Configure security group:
   - SSH (22) - Your IP
   - HTTP (80) - Anywhere
   - HTTPS (443) - Anywhere
   - Custom TCP (5000) - Anywhere
6. Launch instance

### Step 2: Connect to Instance

```bash
ssh -i your-key.pem ubuntu@your-ec2-ip
```

### Step 3: Install Dependencies

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Python and dependencies
sudo apt install -y python3-pip python3-venv
sudo apt install -y build-essential cmake
sudo apt install -y libopencv-dev libsm6 libxext6 libxrender-dev libgomp1

# Install git
sudo apt install -y git
```

### Step 4: Clone and Setup

```bash
# Clone repository
git clone https://github.com/YOUR_USERNAME/smart-attendance-web.git
cd smart-attendance-web

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Step 5: Run with Gunicorn

```bash
# Install gunicorn
pip install gunicorn

# Run application
gunicorn -b 0.0.0.0:5000 --timeout 120 app:app
```

### Step 6: Setup as Service (Optional)

Create `/etc/systemd/system/attendance.service`:

```ini
[Unit]
Description=Smart Attendance Web Application
After=network.target

[Service]
User=ubuntu
WorkingDirectory=/home/ubuntu/smart-attendance-web
Environment="PATH=/home/ubuntu/smart-attendance-web/venv/bin"
ExecStart=/home/ubuntu/smart-attendance-web/venv/bin/gunicorn -b 0.0.0.0:5000 --timeout 120 app:app

[Install]
WantedBy=multi-user.target
```

Enable and start:

```bash
sudo systemctl enable attendance
sudo systemctl start attendance
sudo systemctl status attendance
```

### Step 7: Setup Nginx (Optional)

```bash
# Install Nginx
sudo apt install -y nginx

# Configure Nginx
sudo nano /etc/nginx/sites-available/attendance
```

Add configuration:

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

Enable site:

```bash
sudo ln -s /etc/nginx/sites-available/attendance /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

---

## 🎨 Render Deployment

### Step 1: Create Account

Go to [Render](https://render.com/) and sign up

### Step 2: Create Web Service

1. Click **New +** → **Web Service**
2. Connect GitHub repository
3. Configure:
   - **Name**: smart-attendance
   - **Environment**: Python 3
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app`
   - **Instance Type**: Free or Starter

### Step 3: Deploy

Click **Create Web Service**

Render will automatically deploy your application.

### Access Application

Your app will be at: `https://smart-attendance.onrender.com`

---

## 🔒 Production Checklist

Before deploying to production:

- [ ] Change `SECRET_KEY` in `app.py`
- [ ] Set `debug=False` in `app.run()`
- [ ] Use environment variables for sensitive data
- [ ] Enable HTTPS
- [ ] Set up proper logging
- [ ] Configure CORS if needed
- [ ] Set up database for persistence (optional)
- [ ] Implement user authentication
- [ ] Set up monitoring and alerts
- [ ] Configure backup for face encodings
- [ ] Test on production environment
- [ ] Set up CI/CD pipeline

---

## 📊 Performance Optimization

### For Production:

1. **Use Redis for caching**
2. **Implement database for attendance records**
3. **Use CDN for static files**
4. **Enable gzip compression**
5. **Optimize face recognition parameters**
6. **Use worker processes**: `gunicorn -w 4 app:app`
7. **Set up load balancer for scaling**

---

## 🆘 Support

For deployment issues:
- Check platform-specific documentation
- Review application logs
- Verify all dependencies are installed
- Ensure sufficient resources (RAM, CPU)
- Test locally before deploying

---

**Good luck with your deployment! 🚀**
