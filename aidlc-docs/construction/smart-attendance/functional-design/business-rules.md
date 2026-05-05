# Business Rules
## Smart Attendance System with Face Recognition

---

## Overview

This document defines all business rules, validation logic, and constraints for the Smart Attendance System. Business rules are organized by functional area.

---

## 1. Recognition Rules

### Rule 1.1: Face Recognition Tolerance
**Rule**: Face recognition uses a configurable tolerance threshold to determine matches

**Details**:
- **Default tolerance**: 0.5
- **Range**: 0.0 (very strict) to 1.0 (very lenient)
- **Interpretation**: Lower values = fewer false positives, more false negatives
- **Configuration**: Defined in `config.py` as `FACE_RECOGNITION_TOLERANCE`

**Rationale**: Configurable threshold allows tuning for different environments and accuracy requirements

---

### Rule 1.2: Best Match Strategy
**Rule**: When comparing a detected face against known encodings, use the encoding with minimum distance (argmin)

**Details**:
- **Algorithm**: `distances = face_distance(known_encodings, new_encoding); best_match_index = argmin(distances)`
- **Comparison**: Compare against ALL encodings (not just first per person)
- **Decision**: If `distances[best_match_index] < tolerance`, return name; else return None

**Rationale**: Ensures the closest match is always selected, even when a person has multiple images

**Viva Talking Point**:
> "We compare the detected face against ALL known encodings and use argmin to find the best match. This is more accurate than stopping at the first match, especially when people have multiple images in the dataset."

---

### Rule 1.3: Unknown Face Handling
**Rule**: Unknown faces (distance ≥ tolerance) are silently ignored

**Details**:
- **No bounding box**: Unknown faces have no visual annotation
- **No label**: No name displayed
- **No log entry**: No attendance record created
- **No error**: System continues normally

**Rationale**: Cleaner UI, avoids noise from random faces in background

---

### Rule 1.4: Multiple Faces in Frame
**Rule**: All detected faces in a frame are processed independently

**Details**:
- **Detection**: face_recognition.face_locations() returns all faces
- **Recognition**: Each face is recognized separately
- **Attendance**: Each recognized person is marked independently
- **Display**: All recognized faces get bounding boxes and labels

**Rationale**: Supports scenarios where multiple people appear on camera simultaneously

---

## 2. Attendance Rules

### Rule 2.1: One Entry Per Person Per Day
**Rule**: A person's attendance can only be marked once per day

**Details**:
- **Duplicate check**: O(1) set lookup using `marked_today` set
- **Enforcement**: Before writing to CSV, check if name in set
- **Persistence**: Set is loaded from CSV at startup
- **Update**: After marking, add name to set immediately

**Rationale**: Prevents duplicate entries, ensures accurate attendance records

**Viva Talking Point**:
> "Duplicate prevention uses a set for O(1) lookup. At startup, we load today's CSV and store all names in a set. When marking attendance, we first check if the name exists in the set. This is very efficient - even with thousands of people, the check is instant."

---

### Rule 2.2: CSV File Format
**Rule**: Attendance records are stored in CSV format with specific structure

**Details**:
- **Filename**: `attendance_YYYY-MM-DD.csv` (one file per day)
- **Location**: `attendance/` folder (auto-created if missing)
- **Headers**: `Name,Date,Time`
- **Date format**: YYYY-MM-DD (e.g., 2026-05-02)
- **Time format**: HH:MM:SS (e.g., 09:15:23)
- **Encoding**: UTF-8

**Example**:
```csv
Name,Date,Time
John_Doe,2026-05-02,09:15:23
Jane_Smith,2026-05-02,09:16:45
Bob_Johnson,2026-05-02,09:18:12
```

**Rationale**: CSV is simple, human-readable, and easily imported into spreadsheet tools

---

### Rule 2.3: CSV File Creation
**Rule**: CSV file is created automatically with headers if it doesn't exist

**Details**:
- **Check**: Before first write, check if file exists
- **Create**: If not exists, create file and write header row
- **Append**: All subsequent writes use append mode
- **Error handling**: If creation fails, log error and return False

**Rationale**: Simplifies first-run experience, no manual file creation needed

---

### Rule 2.4: Attendance Directory Management
**Rule**: The attendance directory is created automatically if it doesn't exist

**Details**:
- **Location**: `attendance/` at workspace root
- **Creation**: Use `os.makedirs(attendance_dir, exist_ok=True)`
- **Timing**: Created at startup or first attendance marking
- **Permissions**: Default system permissions

**Rationale**: Simplifies setup, no manual directory creation needed

---

### Rule 2.5: Attendance Timestamp
**Rule**: Attendance timestamp is captured at the moment of recognition

**Details**:
- **Date**: Current date in YYYY-MM-DD format
- **Time**: Current time in HH:MM:SS format
- **Timezone**: System local time (no timezone conversion)
- **Precision**: Second-level precision (no milliseconds)

**Rationale**: Simple, sufficient for attendance tracking, no timezone complexity

---

## 3. Enrollment Rules

### Rule 3.1: Name Validation
**Rule**: Person names must pass strict validation before enrollment

**Details**:
- **Allowed characters**: Alphanumeric (a-z, A-Z, 0-9) + underscore (_) + space ( )
- **Max length**: 50 characters
- **Min length**: 1 character (after trimming whitespace)
- **Regex pattern**: `^[a-zA-Z0-9_ ]+$`
- **Trimming**: Leading/trailing whitespace removed

**Invalid Examples**:
- `"John@Doe"` - Contains @ (special character)
- `"../../../etc/passwd"` - Contains path traversal
- `"A" * 51` - Exceeds max length
- `""` - Empty string
- `"   "` - Only whitespace

**Rationale**: Prevents path traversal attacks, file system issues, and injection attacks

**Security Requirement**: SECURITY-05 (Input validation and sanitization)

---

### Rule 3.2: Path Traversal Prevention
**Rule**: Names are sanitized to prevent directory traversal attacks

**Details**:
- **Blocked patterns**: `".."`, `"/"`, `"\\"`
- **Sanitization**: Replace spaces with underscores for folder names
- **Validation**: Check for dangerous patterns before creating folders
- **Fail closed**: Reject any suspicious input

**Attack Examples Prevented**:
- `"../../../etc/passwd"` - Rejected (contains ..)
- `"John/../Admin"` - Rejected (contains ..)
- `"C:/Windows/System32"` - Rejected (contains /)

**Rationale**: Prevents attackers from writing files outside the dataset folder

**Security Requirement**: SECURITY-05, SECURITY-11

---

### Rule 3.3: Image Capture Count
**Rule**: Enrollment captures a configurable number of face images

**Details**:
- **Default count**: 5 images
- **Configuration**: Defined in `config.py` as `REGISTRATION_CAPTURE_COUNT`
- **Range**: 1 to 10 (recommended)
- **User control**: User presses SPACE to capture each image
- **Validation**: At least one image must be captured

**Rationale**: Multiple images improve recognition accuracy, user control ensures quality

---

### Rule 3.4: Immediate Recognition
**Rule**: Newly enrolled persons are immediately recognizable without restart

**Details**:
- **In-memory update**: New encodings added to `known_faces` dictionary
- **No restart**: System continues running, no need to reload
- **Persistence**: Images saved to dataset folder for future runs
- **Verification**: New person can be recognized in next frame

**Rationale**: Better user experience, no downtime for enrollment

---

### Rule 3.5: Enrollment Atomicity
**Rule**: Enrollment is atomic - either all steps succeed or none

**Details**:
- **Steps**: Validate name → Capture images → Save to dataset → Update encodings
- **Failure handling**: If any step fails, enrollment fails (no partial enrollment)
- **Rollback**: Failed enrollments don't affect existing data
- **Error reporting**: Clear error message displayed to user

**Rationale**: Prevents inconsistent state, ensures data integrity

---

## 4. Persistence Rules

### Rule 4.1: Encoding Storage Format
**Rule**: Face encodings are stored in memory during runtime, optionally saved to encodings.pkl

**Details**:
- **Runtime format**: Two parallel lists (encodings, names)
- **Disk format** (future): Pickle file with dict structure `{name: [encodings]}`
- **Location**: `encodings.pkl` at workspace root
- **Loading**: Try to load from pkl, fallback to computing from images
- **Saving**: Save after loading dataset or enrollment

**Rationale**: In-memory for performance, pkl for faster startup on subsequent runs

---

### Rule 4.2: Dataset Folder Structure
**Rule**: Known faces are stored in a specific folder structure

**Details**:
- **Root**: `dataset/` at workspace root
- **Person folders**: `dataset/<Person_Name>/`
- **Images**: `dataset/<Person_Name>/image*.jpg`
- **Naming**: Spaces in names replaced with underscores for folder names
- **Format**: JPEG images (other formats may work but not guaranteed)

**Example**:
```
dataset/
├── John_Doe/
│   ├── image_0_20260502_091523.jpg
│   ├── image_1_20260502_091524.jpg
│   └── image_2_20260502_091525.jpg
├── Jane_Smith/
│   ├── image_0_20260502_091630.jpg
│   └── image_1_20260502_091631.jpg
```

**Rationale**: Simple, human-readable, easy to manage manually

---

### Rule 4.3: CSV File Naming
**Rule**: Attendance CSV files use date-based naming

**Details**:
- **Pattern**: `attendance_YYYY-MM-DD.csv`
- **Location**: `attendance/` folder
- **One file per day**: Each day gets a new file
- **No overwriting**: Files are append-only

**Examples**:
- `attendance_2026-05-02.csv`
- `attendance_2026-05-03.csv`

**Rationale**: Easy to archive, simple to query per day, no file size issues

---

### Rule 4.4: Report File Naming
**Rule**: Attendance reports use date-based naming

**Details**:
- **Pattern**: `report_YYYY-MM-DD.txt`
- **Location**: `attendance/` folder
- **One file per day**: Each day gets a new report
- **Overwriting**: Report is regenerated on each application exit

**Examples**:
- `report_2026-05-02.txt`
- `report_2026-05-03.txt`

**Rationale**: Consistent with CSV naming, easy to find

---

## 5. Error Handling Rules

### Rule 5.1: Webcam Failure Handling
**Rule**: System exits gracefully if webcam is not detected or fails

**Details**:
- **Detection**: Check if `cv2.VideoCapture(0)` succeeds
- **Error message**: "No webcam detected. Please connect a webcam and try again."
- **Exit**: Clean exit with error code
- **No crash**: No stack trace displayed to user

**Rationale**: Better user experience, clear error message

**Security Requirement**: SECURITY-09 (Generic error messages)

---

### Rule 5.2: Missing Dataset Handling
**Rule**: System warns user if dataset folder is empty or missing

**Details**:
- **Detection**: Check if dataset folder exists and has subfolders
- **Warning**: "No known faces loaded. Please add images to the dataset folder."
- **Continue**: System continues with empty dataset (allows enrollment)
- **No crash**: System remains functional

**Rationale**: Allows first-time setup, enrollment can populate dataset

---

### Rule 5.3: File I/O Error Handling
**Rule**: All file I/O operations use try/except blocks with informative error messages

**Details**:
- **Operations**: CSV read/write, image save, report write, folder creation
- **Error handling**: Catch exceptions, log error, return False
- **Fail closed**: On error, halt operation (don't continue in undefined state)
- **User feedback**: Generic error message (no stack traces)

**Example**:
```python
try:
    with open(csv_path, 'a') as file:
        file.write(f"{name},{date},{time}\n")
except Exception as e:
    logging.error(f"Failed to mark attendance: {e}")
    return False
```

**Rationale**: Defensive programming, prevents crashes, maintains data integrity

**Security Requirement**: SECURITY-15 (Fail closed on errors)

---

### Rule 5.4: No Face Detected During Enrollment
**Rule**: If no face is detected during enrollment, display error and allow retry

**Details**:
- **Detection**: Check if `face_recognition.face_locations()` returns empty list
- **Error message**: "No face detected - please face the camera"
- **Visual feedback**: Red text on video feed
- **Retry**: User can adjust position and try again
- **No crash**: System continues enrollment process

**Rationale**: User-friendly, allows correction without restarting enrollment

---

### Rule 5.5: Frame Read Failure Handling
**Rule**: If webcam frame read fails, skip frame and continue

**Details**:
- **Check**: `ret, frame = video_capture.read(); if not ret: continue`
- **Action**: Skip this iteration, try next frame
- **No crash**: System remains stable
- **Logging**: Log warning for debugging

**Rationale**: Webcam stability, prevents crashes from temporary failures

**Critical Implementation**: This is a MUST-HAVE for demo stability

---

## 6. UI Rules

### Rule 6.1: Bounding Box Colors
**Rule**: Bounding boxes use color coding to indicate recognition status

**Details**:
- **Green (0, 255, 0)**: Known face (recognized)
- **Red (0, 0, 255)**: Unknown face (not recognized) - **Note**: Currently unknown faces are silently ignored, so red boxes not used
- **Line thickness**: 2 pixels
- **Rectangle**: Drawn using `cv2.rectangle()`

**Rationale**: Visual feedback for recognition status

---

### Rule 6.2: Name Label Display
**Rule**: Recognized person's name is displayed below the bounding box

**Details**:
- **Position**: Below bounding box, left-aligned
- **Font**: `cv2.FONT_HERSHEY_SIMPLEX`
- **Font scale**: 0.75
- **Color**: Green (0, 255, 0) for known faces
- **Thickness**: 2 pixels
- **Function**: `cv2.putText()`

**Rationale**: Clear identification of recognized individuals

---

### Rule 6.3: Window Title
**Rule**: OpenCV window has a descriptive title

**Details**:
- **Title**: "Smart Attendance System"
- **Configuration**: Defined in `config.py` as `VIDEO_WINDOW_NAME`
- **Display**: Set using `cv2.imshow(VIDEO_WINDOW_NAME, frame)`

**Rationale**: Professional appearance, easy to identify window

---

### Rule 6.4: Keyboard Controls
**Rule**: System responds to specific keyboard inputs

**Details**:
- **Q key**: Quit application (generate report and exit)
- **E key**: Enter enrollment mode
- **SPACE key**: Capture image during enrollment (not in main loop)
- **Case**: Keys are case-insensitive (Q or q both work)

**Rationale**: Simple, intuitive controls

---

## 7. Logging Rules

### Rule 7.1: Structured Logging
**Rule**: All logging uses Python's logging module with structured format

**Details**:
- **Module**: Python `logging` module
- **Format**: `%(asctime)s - %(levelname)s - %(message)s`
- **Timestamp**: ISO 8601 format
- **Levels**: DEBUG, INFO, WARNING, ERROR, CRITICAL
- **Default level**: INFO (configurable in `config.py`)

**Example**:
```
2026-05-02 09:15:23 - INFO - Loaded 15 face encodings for 3 people
2026-05-02 09:15:45 - INFO - Marked attendance for John_Doe at 09:15:45
2026-05-02 09:16:12 - WARNING - No face detected in image_3.jpg
```

**Rationale**: Consistent, parseable, professional logging

**Security Requirement**: SECURITY-03 (Structured logging)

---

### Rule 7.2: No PII in Logs
**Rule**: Logs must not contain personally identifiable information

**Details**:
- **Allowed**: Names (as identifiers), timestamps, file paths
- **Forbidden**: Face encodings (128-d vectors), raw images, biometric data
- **Rationale**: Privacy protection, compliance

**Example**:
```
✅ GOOD: "Loaded encoding for John_Doe from image1.jpg"
❌ BAD: "Loaded encoding [0.123, -0.456, ...] for John_Doe"
```

**Security Requirement**: SECURITY-03 (No PII in logs)

---

### Rule 7.3: Log Levels
**Rule**: Use appropriate log levels for different message types

**Details**:
- **DEBUG**: Detailed diagnostic information (e.g., face distances, encoding details)
- **INFO**: General informational messages (e.g., attendance marked, system started)
- **WARNING**: Warning messages (e.g., no face detected, missing dataset)
- **ERROR**: Error messages (e.g., file I/O failure, webcam failure)
- **CRITICAL**: Critical errors (e.g., system cannot start)

**Rationale**: Enables filtering, easier debugging

---

## Business Rules Summary

| Category | Rule Count | Key Rules |
|----------|------------|-----------|
| **Recognition** | 4 | Tolerance threshold, argmin matching, unknown face handling |
| **Attendance** | 5 | One entry per day, CSV format, duplicate prevention |
| **Enrollment** | 5 | Name validation, path traversal prevention, immediate recognition |
| **Persistence** | 4 | Encoding storage, dataset structure, file naming |
| **Error Handling** | 5 | Webcam failure, missing dataset, file I/O errors, fail closed |
| **UI** | 4 | Color-coded boxes, name labels, keyboard controls |
| **Logging** | 3 | Structured logging, no PII, appropriate levels |
| **TOTAL** | **30 rules** | |

---

## Viva Preparation Summary

**Key Business Rules to Explain**:
1. **Duplicate Prevention**: "One entry per person per day using O(1) set lookup"
2. **Name Validation**: "Alphanumeric + underscore + space, max 50 chars, prevents path traversal"
3. **Best Match Strategy**: "Compare ALL encodings, use argmin for best match"
4. **Error Handling**: "Fail closed - on error, halt operation rather than continue in undefined state"

**Security Rules**:
- Input validation (SECURITY-05)
- Path traversal prevention (SECURITY-05, SECURITY-11)
- Structured logging with no PII (SECURITY-03)
- Generic error messages (SECURITY-09)
- Fail closed on errors (SECURITY-15)

**Performance Rules**:
- Frame resizing (0.25x) for faster processing
- Encoding caching (compute once at startup)
- O(1) duplicate checking (set-based)

