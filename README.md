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
