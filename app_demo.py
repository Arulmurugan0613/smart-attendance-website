"""
Smart Attendance System - Demo Version (Without Face Recognition)
This version shows the web interface without requiring dlib installation
"""

from flask import Flask, render_template, request, jsonify, send_file
import cv2
import numpy as np
import pickle
import os
from datetime import datetime
import csv
from pathlib import Path
import re

app = Flask(__name__)
app.config['SECRET_KEY'] = 'demo-secret-key'
app.config['UPLOAD_FOLDER'] = 'dataset'
app.config['ATTENDANCE_FOLDER'] = 'attendance'

# Demo data
known_faces = ['Arul', 'Kavin', 'Murugan']
today_attendance = set()

def initialize_app():
    """Initialize application directories"""
    Path(app.config['UPLOAD_FOLDER']).mkdir(exist_ok=True)
    Path(app.config['ATTENDANCE_FOLDER']).mkdir(exist_ok=True)
    print("✓ Demo mode initialized")

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/enroll')
def enroll_page():
    return render_template('enroll.html')

@app.route('/attendance')
def attendance_page():
    return render_template('attendance.html')

@app.route('/reports')
def reports_page():
    return render_template('reports.html')

@app.route('/api/mark_attendance', methods=['POST'])
def api_mark_attendance():
    data = request.get_json()
    name = data.get('name')
    
    if not name or name == "Unknown":
        return jsonify({'success': False, 'message': 'Invalid name'})
    
    if name in today_attendance:
        return jsonify({'success': False, 'message': 'Already marked today'})
    
    today_attendance.add(name)
    
    today = datetime.now().strftime("%Y-%m-%d")
    current_time = datetime.now().strftime("%H:%M:%S")
    csv_file = os.path.join(app.config['ATTENDANCE_FOLDER'], f"attendance_{today}.csv")
    
    file_exists = os.path.exists(csv_file)
    
    with open(csv_file, 'a', newline='') as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(['Name', 'Date', 'Time'])
        writer.writerow([name, today, current_time])
    
    return jsonify({'success': True, 'message': f'Attendance marked at {current_time}'})

@app.route('/api/enroll', methods=['POST'])
def api_enroll():
    name = request.form.get('name')
    
    if not name:
        return jsonify({'success': False, 'message': 'Name required'})
    
    if name not in known_faces:
        known_faces.append(name)
    
    return jsonify({'success': True, 'message': f'Enrolled {name} successfully (Demo mode)'})

@app.route('/api/today_attendance')
def api_today_attendance():
    today = datetime.now().strftime("%Y-%m-%d")
    csv_file = os.path.join(app.config['ATTENDANCE_FOLDER'], f"attendance_{today}.csv")
    
    records = []
    if os.path.exists(csv_file):
        with open(csv_file, 'r') as f:
            reader = csv.DictReader(f)
            records = list(reader)
    
    return jsonify({
        'date': today,
        'count': len(records),
        'records': records
    })

@app.route('/api/known_faces')
def api_known_faces():
    faces = [{'name': name, 'image_count': 5} for name in known_faces]
    return jsonify({'faces': faces})

@app.route('/api/download_report')
def api_download_report():
    today = datetime.now().strftime("%Y-%m-%d")
    csv_file = os.path.join(app.config['ATTENDANCE_FOLDER'], f"attendance_{today}.csv")
    
    if os.path.exists(csv_file):
        return send_file(csv_file, as_attachment=True)
    else:
        return jsonify({'error': 'No attendance records for today'}), 404

if __name__ == '__main__':
    initialize_app()
    print("\n" + "="*60)
    print("SMART ATTENDANCE SYSTEM - DEMO MODE")
    print("="*60)
    print("⚠️  Running in DEMO mode (no face recognition)")
    print("✓  Web interface fully functional")
    print("✓  You can test all features except live face detection")
    print("="*60)
    print("\n🌐 Open your browser and go to:")
    print("   http://localhost:5000")
    print("\n📝 Demo users: Arul, Kavin, Murugan")
    print("\n⏹️  Press Ctrl+C to stop\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000, threaded=True)
