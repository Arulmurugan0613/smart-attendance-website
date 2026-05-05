# 📸 Smart Attendance System - Web Application

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-2.3.3-green.svg)](https://flask.palletsprojects.com/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

A modern, browser-based face recognition attendance system built with Flask, OpenCV, and face_recognition library. Access from any device with a browser - no installation needed!

![Smart Attendance System](https://via.placeholder.com/800x400/667eea/ffffff?text=Smart+Attendance+System)

---

## ✨ Features

### 🎯 Core Features
- **Real-Time Face Recognition** - Instant face detection via webcam
- **Web-Based Interface** - Access from any browser, any device
- **Easy Enrollment** - Register faces with 5 clicks
- **Automatic Attendance** - Mark attendance automatically
- **Duplicate Prevention** - Smart system prevents double entries
- **CSV Export** - Download records for Excel/Google Sheets

### 📊 Reports & Analytics
- **Live Dashboard** - Real-time statistics
- **Daily Reports** - Present/absent lists
- **Attendance Percentage** - Track rates
- **Historical Data** - Access past records

### 🎨 User Experience
- **Responsive Design** - Works on mobile, tablet, desktop
- **Modern UI** - Clean interface with gradient design
- **Visual Feedback** - Color-coded face detection
- **Real-Time Updates** - Live attendance feed

---

## 🚀 Quick Start

### Option 1: Run Locally

```bash
# Clone repository
git clone https://github.com/Arulmurugan0613/AIDLC.git
cd AIDLC/web-app

# Windows - Use automated script
start.bat

# Linux/macOS - Use shell script
chmod +x start.sh
./start.sh
```

Open browser: **http://localhost:5000**

### Option 2: Deploy to Cloud (Recommended)

**Deploy to Render (Free):**

1. Fork this repository
2. Go to https://render.com
3. Sign up with GitHub
4. Create Web Service → Select this repository
5. Configure:
   - Root Directory: `web-app`
   - Build: `pip install -r requirements.txt`
   - Start: `gunicorn app:app`
6. Deploy!

**Live in 5 minutes!** 🎉

---

## 📱 How to Use

### 1️⃣ Enroll New Person
1. Click **Enroll** → Enter name
2. Click **Start Camera**
3. Click **Capture Image** 5 times
4. Click **Enroll Person** → ✅ Done!

### 2️⃣ Mark Attendance
1. Click **Mark Attendance**
2. Face the camera
3. System detects and recognizes
4. Click **Mark Attendance** → ✅ Done!

### 3️⃣ View Reports
1. Click **Reports**
2. View today's summary
3. Download CSV report

---

## 🗂️ Project Structure

```
web-app/
├── app.py                  # Flask backend
├── app_demo.py            # Demo version (no face recognition)
├── requirements.txt        # Dependencies
├── start.bat              # Windows startup
├── start.sh               # Linux/macOS startup
├── templates/             # HTML pages
│   ├── index.html         # Home
│   ├── enroll.html        # Enrollment
│   ├── attendance.html    # Attendance
│   └── reports.html       # Reports
├── static/css/            # Styling
│   └── style.css
└── docs/                  # Documentation
    ├── README.md
    ├── DEPLOYMENT.md
    └── DEPLOY_TO_GITHUB.md
```

---

## 🔧 Configuration

Edit `app.py` to customize:

```python
# Face recognition tolerance (0.0 - 1.0)
FACE_RECOGNITION_TOLERANCE = 0.5  # Lower = stricter

# Frame processing speed (0.1 - 1.0)
FRAME_RESIZE_SCALE = 0.25  # Lower = faster

# File upload limit
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB
```

---

## 🌐 Deployment Options

| Platform | Difficulty | Cost | Time | URL Format |
|----------|-----------|------|------|------------|
| **Render** | ⭐ Easy | Free | 5 min | `app.onrender.com` |
| **Heroku** | ⭐⭐ Medium | Free | 10 min | `app.herokuapp.com` |
| **PythonAnywhere** | ⭐⭐ Medium | Free | 15 min | `user.pythonanywhere.com` |
| **AWS EC2** | ⭐⭐⭐ Hard | Paid | 30 min | Custom domain |

**Recommended**: Render (easiest, free, fast)

📚 **[Full Deployment Guide](DEPLOYMENT.md)**

---

## 🎯 Use Cases

- **Schools & Universities** - Student attendance tracking
- **Offices** - Employee check-in system
- **Events & Conferences** - Attendee management
- **Gyms & Fitness Centers** - Member entry tracking
- **Coworking Spaces** - Access control
- **Hospitals** - Staff attendance monitoring

---

## 🛠️ Technology Stack

| Technology | Purpose |
|------------|---------|
| **Flask** | Web framework |
| **OpenCV** | Computer vision |
| **face_recognition** | Face detection & recognition |
| **dlib** | Machine learning |
| **NumPy** | Numerical computations |
| **HTML/CSS/JS** | Frontend |

---

## 📊 Performance

- **Face Detection**: ~30 FPS on modern laptop
- **Recognition Time**: <1 second per face
- **Accuracy**: 95%+ with good lighting
- **Scalability**: Handles 100+ enrolled faces

---

## 🐛 Troubleshooting

### Camera Not Working
- Allow camera permissions in browser
- Use HTTPS for production
- Try Chrome/Firefox

### Face Not Detected
- Improve lighting
- Face camera directly
- Move closer to camera

### Slow Performance
- Reduce `FRAME_RESIZE_SCALE` to 0.2
- Close other applications
- Use better hardware

### dlib Installation Fails (Windows)
```bash
# Install Visual C++ Build Tools
# Or use prebuilt wheel
pip install cmake
pip install dlib
```

📚 **[Full Troubleshooting Guide](README.md#troubleshooting)**

---

## 🤝 Contributing

Contributions welcome! Here's how:

1. Fork the repository
2. Create feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Open Pull Request

---

## 📄 License

This project is licensed under the MIT License - see [LICENSE](LICENSE) file.

---

## 🙏 Acknowledgments

- [face_recognition](https://github.com/ageitgey/face_recognition) by Adam Geitgey
- [OpenCV](https://opencv.org/) for computer vision
- [Flask](https://flask.palletsprojects.com/) for web framework
- [dlib](http://dlib.net/) for machine learning

---

## 📞 Support

- 🐛 **Issues**: [GitHub Issues](https://github.com/Arulmurugan0613/AIDLC/issues)
- 💬 **Discussions**: [GitHub Discussions](https://github.com/Arulmurugan0613/AIDLC/discussions)
- 📧 **Email**: arulmurugan0613@gmail.com

---

## 🌟 Star This Repository

If you find this project helpful, please ⭐ star this repository!

---

## 📈 Roadmap

- [ ] Multi-language support
- [ ] Mobile app (React Native)
- [ ] Database integration (PostgreSQL)
- [ ] User authentication & roles
- [ ] Email notifications
- [ ] SMS alerts
- [ ] Advanced analytics
- [ ] API documentation
- [ ] Facial mask detection

---

## 📸 Screenshots

### Home Page
![Home Page](https://via.placeholder.com/600x400/667eea/ffffff?text=Home+Page)

### Enrollment
![Enrollment](https://via.placeholder.com/600x400/667eea/ffffff?text=Enrollment+Page)

### Attendance
![Attendance](https://via.placeholder.com/600x400/667eea/ffffff?text=Attendance+Page)

### Reports
![Reports](https://via.placeholder.com/600x400/667eea/ffffff?text=Reports+Page)

---

<div align="center">

**Made with ❤️ by [Arulmurugan](https://github.com/Arulmurugan0613)**

**⭐ Star this repo if you find it helpful!**

[⬆ Back to Top](#-smart-attendance-system---web-application)

</div>
