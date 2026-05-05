# Build Instructions
## Smart Attendance System with Face Recognition

---

## Prerequisites

### Required Software
- **Python**: 3.8 or higher
- **pip**: 20.0 or higher (Python package manager)
- **Visual C++ Build Tools**: Required for dlib on Windows
- **Webcam**: Built-in or USB webcam

### System Requirements
- **OS**: Windows (tested), Linux, macOS
- **RAM**: 4GB minimum, 8GB recommended
- **Disk Space**: 500MB for dependencies
- **Webcam**: Any standard webcam (720p or higher recommended)

---

## Build Steps

### Step 1: Verify Python Installation

```bash
# Check Python version
python --version
# Should show Python 3.8 or higher

# Check pip version
pip --version
# Should show pip 20.0 or higher
```

**If Python is not installed**:
- Download from: https://www.python.org/downloads/
- **IMPORTANT**: Check "Add Python to PATH" during installation

---

### Step 2: Create Virtual Environment

```bash
# Navigate to project directory
cd path/to/smart-attendance-system

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate

# Linux/macOS:
source venv/bin/activate

# You should see (venv) in your command prompt
```

**Why virtual environment?**
- Isolates project dependencies
- Prevents conflicts with other Python projects
- Easy to clean up (just delete venv folder)

---

### Step 3: Upgrade Build Tools (Windows Only)

**⚠️ CRITICAL on Windows**: This prevents most installation errors

```bash
pip install --upgrade setuptools wheel
```

---

### Step 4: Install Dependencies

```bash
# Install cmake (required for dlib)
pip install cmake

# Install all dependencies from requirements.txt
pip install -r requirements.txt
```

**Installation Time**: 5-10 minutes (dlib compilation is slow)

**Expected Output**:
```
Successfully installed opencv-python-4.8.1.78
Successfully installed cmake-3.27.7
Successfully installed dlib-19.24.2
Successfully installed face-recognition-1.3.0
Successfully installed numpy-1.24.3
```

---

### Step 5: Verify Installation

```bash
# Test imports
python -c "import cv2; import face_recognition; print('✓ All dependencies installed successfully!')"
```

**Expected Output**: `✓ All dependencies installed successfully!`

**If you see errors**, see Troubleshooting section below.

---

### Step 6: Verify Project Structure

```bash
# List files in project directory
# Windows:
dir

# Linux/macOS:
ls -la
```

**Expected Files**:
```
config.py
face_utils.py
attendance_utils.py
enrollment.py
main.py
requirements.txt
README.md
INSTALL_WINDOWS.md
```

**Auto-created at runtime**:
- `dataset/` - Will be created when you enroll faces
- `attendance/` - Will be created when attendance is marked

---

## Build Artifacts

This is a Python project (interpreted language), so there are no compiled artifacts. The "build" process is:
1. ✅ Virtual environment created
2. ✅ Dependencies installed
3. ✅ Imports verified

**Ready to run**: `python main.py`

---

## Troubleshooting

### Error 1: `Cannot import 'setuptools.build_meta'`

**Cause**: Outdated setuptools

**Solution**:
```bash
pip install --upgrade setuptools wheel
pip install -r requirements.txt
```

---

### Error 2: `error: Microsoft Visual C++ 14.0 or greater is required`

**Cause**: Visual C++ Build Tools not installed (Windows only)

**Solution**:
1. Install Visual Studio Build Tools: https://visualstudio.microsoft.com/downloads/
2. Select "Desktop development with C++" workload
3. Restart computer
4. Retry installation

**Alternative (Easier)**:
```bash
# Use Conda instead of pip
conda create -n attendance python=3.9
conda activate attendance
conda install -c conda-forge dlib
pip install opencv-python face-recognition
```

---

### Error 3: `CMake must be installed to build dlib`

**Cause**: cmake not installed

**Solution**:
```bash
pip install cmake
pip install -r requirements.txt
```

---

### Error 4: `ImportError: DLL load failed`

**Cause**: Missing Visual C++ Redistributable (Windows)

**Solution**:
1. Download: https://aka.ms/vs/17/release/vc_redist.x64.exe
2. Install and restart computer

---

### Error 5: Python not found

**Cause**: Python not in PATH

**Solution**:
1. Reinstall Python with "Add Python to PATH" checked
2. OR manually add Python to PATH:
   - Windows: System Properties → Environment Variables → Path → Add Python directory
   - Linux/macOS: Add to ~/.bashrc or ~/.zshrc

---

## Build Verification Checklist

- [ ] Python 3.8+ installed
- [ ] pip 20.0+ installed
- [ ] Virtual environment created and activated
- [ ] setuptools and wheel upgraded (Windows)
- [ ] cmake installed
- [ ] All dependencies installed from requirements.txt
- [ ] Imports verified (`import cv2; import face_recognition`)
- [ ] Project files present (main.py, config.py, etc.)
- [ ] Webcam connected and working

---

## Next Steps

After successful build:
1. ✅ **Build Complete** - All dependencies installed
2. ⏭️ **Manual Testing** - See `unit-test-instructions.md`
3. ⏭️ **Run Application** - `python main.py`

---

**Build Status**: ✅ Ready for testing  
**Estimated Build Time**: 10-15 minutes (first time)  
**Last Updated**: 2026-05-02
