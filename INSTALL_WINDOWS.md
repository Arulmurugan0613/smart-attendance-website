# Windows Installation Guide
## Smart Attendance System with Face Recognition

This guide provides detailed installation instructions for Windows users, including troubleshooting for common issues.

---

## 📋 Prerequisites

### 1. Python 3.8 or Higher

**Check if Python is installed:**
```cmd
python --version
```

**If not installed, download from:**
- Official Python: https://www.python.org/downloads/
- **IMPORTANT**: Check "Add Python to PATH" during installation

### 2. Visual C++ Build Tools (Required for dlib)

**dlib** requires C++ compiler on Windows.

**Option A: Install Visual Studio Build Tools (Recommended)**
1. Download: https://visualstudio.microsoft.com/downloads/
2. Select "Build Tools for Visual Studio 2022"
3. Install "Desktop development with C++" workload
4. Restart computer after installation

**Option B: Install Visual Studio Community (Full IDE)**
1. Download: https://visualstudio.microsoft.com/vs/community/
2. Install "Desktop development with C++" workload

### 3. Webcam

- Built-in laptop webcam OR
- USB webcam

---

## 🚀 Installation Steps

### Step 1: Download Project

```cmd
# Clone or download the project
cd path\to\smart-attendance-system
```

### Step 2: Create Virtual Environment

```cmd
# Create virtual environment
python -m venv venv

# Activate virtual environment
venv\Scripts\activate

# You should see (venv) in your command prompt
```

### Step 3: Upgrade setuptools and wheel

**⚠️ CRITICAL: This step prevents most installation errors**

```cmd
pip install --upgrade setuptools wheel
```

### Step 4: Install cmake

```cmd
pip install cmake
```

### Step 5: Install Dependencies

```cmd
pip install -r requirements.txt
```

**This will install:**
- opencv-python (computer vision)
- dlib (face detection)
- face-recognition (face recognition)
- numpy (numerical operations)

**Installation may take 5-10 minutes** (dlib compilation is slow)

---

## ✅ Verify Installation

```cmd
# Test imports
python -c "import cv2; import face_recognition; print('Success!')"
```

If you see "Success!", installation is complete!

---

## 🔧 Troubleshooting

### Error 1: `Cannot import 'setuptools.build_meta'`

**Cause**: Outdated setuptools

**Fix**:
```cmd
pip install --upgrade setuptools wheel
pip install -r requirements.txt
```

### Error 2: `error: Microsoft Visual C++ 14.0 or greater is required`

**Cause**: Visual C++ Build Tools not installed

**Fix**:
1. Install Visual Studio Build Tools (see Prerequisites)
2. Restart computer
3. Retry installation

**Alternative Fix (Prebuilt Wheels)**:
```cmd
# Download prebuilt dlib wheel from:
# https://github.com/z-mahmud22/Dlib_Windows_Python3.x

# Install wheel file
pip install dlib-19.24.2-cp38-cp38-win_amd64.whl

# Then install other dependencies
pip install opencv-python face-recognition
```

### Error 3: `CMake must be installed to build dlib`

**Cause**: cmake not installed

**Fix**:
```cmd
pip install cmake
pip install -r requirements.txt
```

### Error 4: Webcam Not Detected

**Symptoms**: "No webcam detected" error when running

**Fixes**:
1. **Check webcam connection**: Ensure webcam is plugged in
2. **Test webcam**: Open Windows Camera app to verify webcam works
3. **Check permissions**: Allow Python to access camera in Windows Settings
4. **Restart**: Restart computer and try again
5. **Try different USB port**: If using USB webcam

### Error 5: `ImportError: DLL load failed`

**Cause**: Missing Visual C++ Redistributable

**Fix**:
1. Download: https://aka.ms/vs/17/release/vc_redist.x64.exe
2. Install and restart computer

### Error 6: Slow Performance

**Symptoms**: Low FPS, laggy video feed

**Fixes**:
1. **Reduce frame size**: In `config.py`, set `FRAME_RESIZE_SCALE = 0.2`
2. **Close other applications**: Free up CPU and memory
3. **Use better webcam**: Higher quality webcam = better performance
4. **Reduce dataset size**: Fewer images per person = faster recognition

---

## 🐍 Alternative: Conda Installation (Easier)

If you have Anaconda or Miniconda installed, this method is often easier:

```cmd
# Create conda environment
conda create -n attendance python=3.9

# Activate environment
conda activate attendance

# Install dlib from conda-forge (precompiled, no build tools needed)
conda install -c conda-forge dlib

# Install other dependencies
pip install opencv-python face-recognition
```

**Advantages**:
- No Visual C++ Build Tools required
- Faster installation (precompiled binaries)
- Fewer errors

**Download Conda**:
- Miniconda (lightweight): https://docs.conda.io/en/latest/miniconda.html
- Anaconda (full): https://www.anaconda.com/products/distribution

---

## 📦 Dependency Versions

Tested and working versions:

| Package | Version | Notes |
|---------|---------|-------|
| Python | 3.8, 3.9, 3.10, 3.11 | Recommended: 3.9 or 3.10 |
| opencv-python | 4.8.1.78 | Computer vision |
| cmake | 3.27.7 | Build tool for dlib |
| dlib | 19.24.2 | Face detection (requires C++ compiler) |
| face-recognition | 1.3.0 | Face recognition wrapper |
| numpy | 1.24.3 | Numerical operations |

---

## 🎯 Quick Start After Installation

```cmd
# 1. Activate virtual environment
venv\Scripts\activate

# 2. Run the application
python main.py

# 3. Press 'E' to enroll faces
# 4. Press 'Q' to quit
```

---

## 💡 Tips for Smooth Installation

1. **Use Python 3.9 or 3.10**: Best compatibility with all dependencies
2. **Install Visual C++ Build Tools first**: Prevents most dlib errors
3. **Use virtual environment**: Keeps dependencies isolated
4. **Upgrade setuptools**: Prevents build errors
5. **Be patient**: dlib compilation takes 5-10 minutes
6. **Try Conda if pip fails**: Often easier on Windows

---

## 🆘 Still Having Issues?

### Check Python Version
```cmd
python --version
# Should be 3.8 or higher
```

### Check pip Version
```cmd
pip --version
# Should be 20.0 or higher
```

### Upgrade pip
```cmd
python -m pip install --upgrade pip
```

### Clear pip Cache
```cmd
pip cache purge
pip install -r requirements.txt
```

### Reinstall Everything
```cmd
# Deactivate and delete virtual environment
deactivate
rmdir /s venv

# Start fresh
python -m venv venv
venv\Scripts\activate
pip install --upgrade setuptools wheel
pip install cmake
pip install -r requirements.txt
```

---

## 📞 Additional Resources

- **Python Downloads**: https://www.python.org/downloads/
- **Visual Studio Build Tools**: https://visualstudio.microsoft.com/downloads/
- **dlib Windows Wheels**: https://github.com/z-mahmud22/Dlib_Windows_Python3.x
- **OpenCV Documentation**: https://docs.opencv.org/
- **face_recognition Documentation**: https://github.com/ageitgey/face_recognition

---

## ✅ Installation Checklist

- [ ] Python 3.8+ installed
- [ ] Visual C++ Build Tools installed (or using Conda)
- [ ] Virtual environment created and activated
- [ ] setuptools and wheel upgraded
- [ ] cmake installed
- [ ] All dependencies installed from requirements.txt
- [ ] Imports verified (`import cv2; import face_recognition`)
- [ ] Webcam connected and working
- [ ] Application runs successfully (`python main.py`)

---

**If you've completed all steps and still have issues, please check the main README.md troubleshooting section or consult your instructor.**
