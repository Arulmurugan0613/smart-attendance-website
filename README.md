<<<<<<< HEAD
# Smart Attendance System with Face Recognition

A Python-based face recognition attendance system that automatically marks attendance using webcam and face detection. Built for college projects with a focus on simplicity, accuracy, and ease of demonstration.

## 🎯 Features

- **Real-time Face Recognition**: Detect and recognize faces in live webcam feed
- **Automatic Attendance Marking**: Mark attendance automatically when a face is recognized
- **Duplicate Prevention**: Ensures one entry per person per day (O(1) efficiency)
- **Live Webcam Enrollment**: Enroll new faces without restarting the application
- **Manual Enrollment**: Add faces by placing images in dataset folders
- **Daily CSV Files**: One CSV file per day for easy archiving
- **Attendance Reports**: Generate plain-text reports at the end of each day
- **Visual Feedback**: Color-coded bounding boxes and name labels on live feed
- **Configurable Threshold**: Adjust recognition accuracy via configuration
- **Error Handling**: Graceful handling of webcam failures and file I/O errors

## 📋 Requirements

- **Python**: 3.8 or higher
- **Operating System**: Windows (tested), Linux, macOS
- **Webcam**: Built-in or USB webcam
- **Dependencies**: See `requirements.txt`

## 🚀 Installation

### Windows Installation

**See `INSTALL_WINDOWS.md` for detailed Windows installation instructions.**

Quick steps:
```bash
# 1. Create virtual environment
python -m venv venv
venv\Scripts\activate

# 2. Upgrade setuptools (IMPORTANT on Windows)
pip install --upgrade setuptools wheel

# 3. Install dependencies
pip install cmake
pip install -r requirements.txt
```

### Linux/macOS Installation

```bash
# 1. Create virtual environment
python3 -m venv venv
source venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt
```

## 📁 Project Structure

```
smart-attendance-system/
├── main.py                  # Entry point - run this file
├── config.py                # Configuration constants
├── face_utils.py            # Face detection and recognition
├── attendance_utils.py      # Attendance tracking and CSV operations
├── enrollment.py            # Live webcam enrollment
├── requirements.txt         # Python dependencies
├── README.md                # This file
├── INSTALL_WINDOWS.md       # Windows installation guide
├── dataset/                 # Known faces (auto-created)
│   └── Person_Name/
│       └── image*.jpg
└── attendance/              # CSV files and reports (auto-created)
    ├── attendance_YYYY-MM-DD.csv
    └── report_YYYY-MM-DD.txt
```

## 🎮 Usage

### 1. Run the Application

```bash
python main.py
```

### 2. Enroll Faces (Two Methods)

#### Method A: Live Webcam Enrollment (Recommended)
1. Press **'E'** key during operation
2. Enter person's name when prompted
3. Face the camera
4. Press **SPACE** to capture each image (5 total)
5. Person is immediately recognizable

#### Method B: Manual Enrollment
1. Create a folder: `dataset/Person_Name/`
2. Add 3-5 face images (JPG format)
3. Restart the application
4. Person will be recognized

### 3. Mark Attendance

- Face the camera
- System automatically detects and recognizes faces
- Attendance is marked automatically (once per day)
- Green bounding box and name label appear on recognized faces

### 4. Quit and Generate Report

- Press **'Q'** key to quit
- Attendance report is generated automatically
- Check `attendance/report_YYYY-MM-DD.txt`

## ⚙️ Configuration

Edit `config.py` to customize:

```python
# Recognition accuracy (0.0 = strict, 1.0 = lenient)
FACE_RECOGNITION_TOLERANCE = 0.5

# Number of images to capture during enrollment
REGISTRATION_CAPTURE_COUNT = 5

# Frame resize scale for performance (0.25 = 4x faster)
FRAME_RESIZE_SCALE = 0.25
```

## 📊 Output Files

### Daily CSV File
**Location**: `attendance/attendance_YYYY-MM-DD.csv`

**Format**:
```csv
Name,Date,Time
John_Doe,2026-05-02,09:15:23
Jane_Smith,2026-05-02,09:16:45
```

### Daily Report
**Location**: `attendance/report_YYYY-MM-DD.txt`

**Format**:
```
==================================================
ATTENDANCE REPORT
==================================================
Date: 2026-05-02
Total Attendees: 2
==================================================

ATTENDANCE LIST:
--------------------------------------------------
John_Doe                       09:15:23
Jane_Smith                     09:16:45
--------------------------------------------------
```

## 🔧 Troubleshooting

### Webcam Not Detected
- **Check**: Is webcam connected and working?
- **Try**: Test with another application (e.g., Camera app)
- **Fix**: Restart computer, reconnect webcam

### dlib Installation Fails (Windows)
- **Error**: `Cannot import 'setuptools.build_meta'`
- **Fix**: `pip install --upgrade setuptools wheel`
- **Alternative**: Use Conda or prebuilt wheels (see `INSTALL_WINDOWS.md`)

### No Face Detected
- **Check**: Is there enough lighting?
- **Try**: Face the camera directly
- **Fix**: Adjust camera angle, improve lighting

### Low Recognition Accuracy
- **Check**: Are images clear and well-lit?
- **Try**: Enroll more images per person (5-10 recommended)
- **Fix**: Adjust `FACE_RECOGNITION_TOLERANCE` in `config.py`

### Slow Performance
- **Check**: Is `FRAME_RESIZE_SCALE` set to 0.25?
- **Try**: Reduce to 0.2 for faster processing
- **Note**: Smaller values = faster but less accurate

## 🎓 Viva Preparation

### Key Talking Points

**Q: How does face recognition work?**
> "The system uses a 4-step pipeline: First, detect faces in the frame using HOG-based detection. Second, encode each face into a 128-dimensional vector. Third, compare the encoding against all known encodings using Euclidean distance. Fourth, return the name if the best match is within the tolerance threshold."

**Q: How do you prevent duplicate attendance?**
> "We use a set data structure for O(1) duplicate checking. At startup, we load today's CSV and store all names in a set. When marking attendance, we check if the name exists in the set. This is very efficient - even with thousands of people, the check is instant."

**Q: How does enrollment work?**
> "When the user presses 'E', we validate the name to prevent path traversal attacks. Then we capture 5 images from the webcam. We save the images to the dataset folder and generate face encodings. The encodings are added to the in-memory cache, so the person is immediately recognizable without restarting."

**Q: What's the time complexity of your algorithms?**
> "Face recognition is O(N) where N is the number of encodings. Duplicate checking is O(1) using set lookup. CSV append is O(1). Overall, the system is very efficient."

### Architecture Overview

```
5 Modules:
- main.py: Entry point, main loop, user interaction
- config.py: All configuration constants
- face_utils.py: Face detection and recognition (5 functions)
- attendance_utils.py: Attendance tracking (6 functions)
- enrollment.py: Live enrollment (5 functions)

Total: ~680 lines of code
```

### Critical Features

- ✅ Compare ALL encodings per person (not just first)
- ✅ Use argmin for best match selection
- ✅ Webcam stability check (`if not ret: continue`)
- ✅ CSV auto-creation with headers
- ✅ Frame resizing to 0.25x for performance
- ✅ O(1) duplicate prevention with set
- ✅ Color-coded bounding boxes
- ✅ Path traversal prevention in name validation

## 📝 License

This project is created for educational purposes (college project).

## 👥 Author

Smart Attendance System - College Project

## 🙏 Acknowledgments

- **face_recognition** library by Adam Geitgey
- **dlib** library by Davis King
- **OpenCV** for computer vision operations

---

**For detailed Windows installation instructions, see `INSTALL_WINDOWS.md`**
=======
# Smart-Attendence-System

Browser-based face recognition attendance system built with Flask, OpenCV, and face_recognition library.

## 🌟 Features

- **Real-Time Face Recognition** - Instant face detection via webcam
- **Web-Based Interface** - Access from any browser, any device
- **Automatic Attendance** - Mark attendance automatically when face is recognized
- **Reports & Analytics** - Daily reports with present/absent lists
- **CSV Export** - Download attendance records for Excel/Google Sheets
- **Responsive Design** - Works on desktop, tablet, and mobile

## 🚀 Quick Start

### Windows
```bash
start.bat
```

### Linux/macOS
```bash
chmod +x start.sh
./start.sh
```

Open browser: **http://localhost:5000**

## 👥 Demo Users

- Arul
- Kavin
- Murugan

## 📱 How to Use

### 1. Enroll New Person
1. Click **Enroll** → Enter name
2. Click **Start Camera**
3. Capture 5 images
4. Click **Enroll Person**

### 2. Mark Attendance
1. Click **Mark Attendance**
2. Face the camera
3. System detects and recognizes
4. Click **Mark Attendance**

### 3. View Reports
1. Click **Reports**
2. View today's summary
3. Download CSV report

## 🛠️ Technology Stack

- **Flask** - Web framework
- **OpenCV** - Computer vision
- **face_recognition** - Face detection & recognition
- **dlib** - Machine learning
- **NumPy** - Numerical computations
- **HTML/CSS/JS** - Frontend

## 🌐 Deployment

### Deploy to Render (Free)

1. Push code to GitHub
2. Go to https://render.com
3. Sign up with GitHub
4. Create Web Service → Select this repository
5. Configure:
   - Root Directory: `web-app`
   - Build: `pip install -r requirements.txt`
   - Start: `gunicorn app:app`
6. Deploy!

**Live in 5 minutes!** 🎉

## 📊 Project Structure

```
web-app/
├── app.py              # Flask backend
├── app_demo.py         # Demo version
├── templates/          # HTML pages
├── static/css/         # Styling
├── requirements.txt    # Dependencies
└── start.bat          # Windows startup
```

## 🐛 Troubleshooting

### Camera Not Working
- Allow camera permissions in browser
- Use HTTPS for production
- Try Chrome/Firefox

### Face Not Detected
- Improve lighting
- Face camera directly
- Move closer to camera

### dlib Installation Fails (Windows)
```bash
pip install cmake
pip install dlib
```

## 📄 License

MIT License

## 👨‍💻 Author

**Arulmurugan**
- GitHub: [@Arulmurugan0613](https://github.com/Arulmurugan0613)

## 🌟 Star This Repository

If you find this project helpful, please ⭐ star this repository!

---

**Made with ❤️ by Arulmurugan**
>>>>>>> b7db2e54a4acbabcf0c9168b1c53ba4559f67046
