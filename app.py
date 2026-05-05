"""
Smart Attendance System - Web Application
Flask backend for browser-based face recognition attendance system
"""

from flask import Flask, render_template, request, jsonify, Response, send_file
import cv2
import face_recognition
import numpy as np
import pickle
import os
from datetime import datetime
import csv
from pathlib import Path
import re

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-change-in-production'
app.config['UPLOAD_FOLDER'] = 'dataset'
app.config['ATTENDANCE_FOLDER'] = 'attendance'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Configuration
ENCODINGS_FILE = "encodings.pkl"
FACE_RECOGNITION_TOLERANCE = 0.5
FRAME_RESIZE_SCALE = 0.25

# Global variables
camera = None
known_face_encodings = {}
today_attendance = set()

# ============================================================================
# INITIALIZATION
# ============================================================================

def initialize_app():
    """Initialize application directories and load known faces"""
    # Create directories
    Path(app.config['UPLOAD_FOLDER']).mkdir(exist_ok=True)
    Path(app.config['ATTENDANCE_FOLDER']).mkdir(exist_ok=True)
    
    # Load known faces
    load_known_faces()
    
    # Load today's attendance
    load_today_attendance()

def load_known_faces():
    """Load known face encodings from pickle file"""
    global known_face_encodings
    
    if os.path.exists(ENCODINGS_FILE):
        try:
            with open(ENCODINGS_FILE, 'rb') as f:
                known_face_encodings = pickle.load(f)
            print(f"✓ Loaded {len(known_face_encodings)} known faces")
        except Exception as e:
            print(f"⚠ Error loading encodings: {e}")
            known_face_encodings = {}
    else:
        known_face_encodings = {}
        print("ℹ No existing encodings found")

def load_today_attendance():
    """Load today's attendance records into memory"""
    global today_attendance
    today_attendance = set()
    
    today = datetime.now().strftime("%Y-%m-%d")
    csv_file = os.path.join(app.config['ATTENDANCE_FOLDER'], f"attendance_{today}.csv")
    
    if os.path.exists(csv_file):
        try:
            with open(csv_file, 'r') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    today_attendance.add(row['Name'])
            print(f"✓ Loaded {len(today_attendance)} attendance records for today")
        except Exception as e:
            print(f"⚠ Error loading attendance: {e}")

# ============================================================================
# FACE RECOGNITION FUNCTIONS
# ============================================================================

def detect_and_recognize_faces(frame):
    """
    Detect and recognize faces in a frame
    Returns: List of (name, location) tuples
    """
    # Resize frame for faster processing
    small_frame = cv2.resize(frame, (0, 0), fx=FRAME_RESIZE_SCALE, fy=FRAME_RESIZE_SCALE)
    rgb_small_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)
    
    # Detect faces
    face_locations = face_recognition.face_locations(rgb_small_frame)
    face_encodings = face_recognition.face_encodings(rgb_small_frame, face_locations)
    
    results = []
    
    for face_encoding, face_location in zip(face_encodings, face_locations):
        name = "Unknown"
        
        # Compare with known faces
        if known_face_encodings:
            for person_name, person_encodings in known_face_encodings.items():
                distances = face_recognition.face_distance(person_encodings, face_encoding)
                best_match_distance = np.min(distances)
                
                if best_match_distance < FACE_RECOGNITION_TOLERANCE:
                    name = person_name
                    break
        
        # Scale back face location
        top, right, bottom, left = face_location
        top = int(top / FRAME_RESIZE_SCALE)
        right = int(right / FRAME_RESIZE_SCALE)
        bottom = int(bottom / FRAME_RESIZE_SCALE)
        left = int(left / FRAME_RESIZE_SCALE)
        
        results.append({
            'name': name,
            'location': [top, right, bottom, left]
        })
    
    return results

def mark_attendance(name):
    """Mark attendance for a person"""
    global today_attendance
    
    # Check if already marked
    if name in today_attendance:
        return False, "Already marked today"
    
    # Add to today's set
    today_attendance.add(name)
    
    # Write to CSV
    today = datetime.now().strftime("%Y-%m-%d")
    current_time = datetime.now().strftime("%H:%M:%S")
    csv_file = os.path.join(app.config['ATTENDANCE_FOLDER'], f"attendance_{today}.csv")
    
    # Create file with headers if it doesn't exist
    file_exists = os.path.exists(csv_file)
    
    try:
        with open(csv_file, 'a', newline='') as f:
            writer = csv.writer(f)
            if not file_exists:
                writer.writerow(['Name', 'Date', 'Time'])
            writer.writerow([name, today, current_time])
        
        return True, f"Attendance marked at {current_time}"
    except Exception as e:
        return False, f"Error: {str(e)}"

# ============================================================================
# ENROLLMENT FUNCTIONS
# ============================================================================

def validate_name(name):
    """Validate person name for security"""
    if not name or len(name.strip()) == 0:
        return False, "Name cannot be empty"
    
    if len(name) > 50:
        return False, "Name too long (max 50 characters)"
    
    # Check for path traversal attempts
    if '..' in name or '/' in name or '\\' in name:
        return False, "Name contains invalid characters"
    
    # Allow only alphanumeric, spaces, hyphens, underscores
    if not re.match(r'^[a-zA-Z0-9 _-]+$', name):
        return False, "Name can only contain letters, numbers, spaces, hyphens, and underscores"
    
    return True, "Valid"

def save_enrollment(name, image_data):
    """Save enrollment image and update encodings"""
    global known_face_encodings
    
    # Validate name
    valid, message = validate_name(name)
    if not valid:
        return False, message
    
    # Create person directory
    person_dir = os.path.join(app.config['UPLOAD_FOLDER'], name)
    Path(person_dir).mkdir(exist_ok=True)
    
    # Save image
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    image_path = os.path.join(person_dir, f"{timestamp}.jpg")
    
    try:
        # Decode image
        nparr = np.frombuffer(image_data, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        # Save image
        cv2.imwrite(image_path, img)
        
        # Generate encoding
        rgb_img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        face_locations = face_recognition.face_locations(rgb_img)
        
        if len(face_locations) == 0:
            os.remove(image_path)
            return False, "No face detected in image"
        
        face_encodings = face_recognition.face_encodings(rgb_img, face_locations)
        
        if len(face_encodings) == 0:
            os.remove(image_path)
            return False, "Could not generate face encoding"
        
        # Add to known faces
        if name not in known_face_encodings:
            known_face_encodings[name] = []
        
        known_face_encodings[name].append(face_encodings[0])
        
        # Save encodings
        with open(ENCODINGS_FILE, 'wb') as f:
            pickle.dump(known_face_encodings, f)
        
        return True, f"Enrolled successfully ({len(known_face_encodings[name])} images)"
    
    except Exception as e:
        return False, f"Error: {str(e)}"

# ============================================================================
# ROUTES
# ============================================================================

@app.route('/')
def index():
    """Home page"""
    return render_template('index.html')

@app.route('/enroll')
def enroll_page():
    """Enrollment page"""
    return render_template('enroll.html')

@app.route('/attendance')
def attendance_page():
    """Attendance page"""
    return render_template('attendance.html')

@app.route('/reports')
def reports_page():
    """Reports page"""
    return render_template('reports.html')

# ============================================================================
# API ENDPOINTS
# ============================================================================

@app.route('/api/video_feed')
def video_feed():
    """Video streaming route"""
    def generate():
        camera = cv2.VideoCapture(0)
        
        while True:
            success, frame = camera.read()
            if not success:
                break
            
            # Detect and recognize faces
            faces = detect_and_recognize_faces(frame)
            
            # Draw bounding boxes and labels
            for face in faces:
                name = face['name']
                top, right, bottom, left = face['location']
                
                # Color: green for known, red for unknown
                color = (0, 255, 0) if name != "Unknown" else (0, 0, 255)
                
                # Draw rectangle
                cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
                
                # Draw label
                cv2.rectangle(frame, (left, bottom - 35), (right, bottom), color, cv2.FILLED)
                cv2.putText(frame, name, (left + 6, bottom - 6), 
                           cv2.FONT_HERSHEY_DUPLEX, 0.6, (255, 255, 255), 1)
            
            # Encode frame
            ret, buffer = cv2.imencode('.jpg', frame)
            frame_bytes = buffer.tobytes()
            
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
        
        camera.release()
    
    return Response(generate(), mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/api/mark_attendance', methods=['POST'])
def api_mark_attendance():
    """Mark attendance for a person"""
    data = request.get_json()
    name = data.get('name')
    
    if not name or name == "Unknown":
        return jsonify({'success': False, 'message': 'Invalid name'})
    
    success, message = mark_attendance(name)
    return jsonify({'success': success, 'message': message})

@app.route('/api/enroll', methods=['POST'])
def api_enroll():
    """Enroll a new person"""
    name = request.form.get('name')
    image_file = request.files.get('image')
    
    if not name or not image_file:
        return jsonify({'success': False, 'message': 'Name and image required'})
    
    image_data = image_file.read()
    success, message = save_enrollment(name, image_data)
    
    return jsonify({'success': success, 'message': message})

@app.route('/api/today_attendance')
def api_today_attendance():
    """Get today's attendance list"""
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
    """Get list of known faces"""
    faces = []
    for name, encodings in known_face_encodings.items():
        faces.append({
            'name': name,
            'image_count': len(encodings)
        })
    
    return jsonify({'faces': faces})

@app.route('/api/download_report')
def api_download_report():
    """Download today's attendance report"""
    today = datetime.now().strftime("%Y-%m-%d")
    csv_file = os.path.join(app.config['ATTENDANCE_FOLDER'], f"attendance_{today}.csv")
    
    if os.path.exists(csv_file):
        return send_file(csv_file, as_attachment=True)
    else:
        return jsonify({'error': 'No attendance records for today'}), 404

# ============================================================================
# MAIN
# ============================================================================

if __name__ == '__main__':
    initialize_app()
    print("\n" + "="*50)
    print("SMART ATTENDANCE SYSTEM - WEB APPLICATION")
    print("="*50)
    print(f"Known faces: {len(known_face_encodings)}")
    print(f"Today's attendance: {len(today_attendance)}")
    print("="*50)
    print("\nStarting server at http://localhost:5000")
    print("Press Ctrl+C to stop\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000, threaded=True)
