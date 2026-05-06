# Component Method Signatures
## Smart Attendance System with Face Recognition

---

## Overview

This document defines the method signatures for each module. Detailed business logic and algorithms will be defined later in the Functional Design stage (CONSTRUCTION phase).

---

## 1. main.py (Entry Point & Main Loop)

### `main() -> None`
**Purpose**: Application entry point  
**Parameters**: None  
**Returns**: None  
**Description**: Initializes the system, runs the main loop, handles cleanup

---

### `initialize_system() -> tuple[dict, set]`
**Purpose**: Initialize all system components  
**Parameters**: None  
**Returns**: 
- `known_faces` (dict): Dictionary mapping names to face encodings
- `marked_today` (set): Set of names already marked present today  
**Description**: Loads known faces from dataset, loads today's attendance, sets up logging

---

### `run_main_loop(video_capture, known_faces: dict, marked_today: set) -> None`
**Purpose**: Main video processing loop  
**Parameters**:
- `video_capture`: OpenCV VideoCapture object
- `known_faces` (dict): Known face encodings
- `marked_today` (set): Names already marked today  
**Returns**: None  
**Description**: Captures frames, detects faces, recognizes people, marks attendance, displays video feed

---

### `cleanup(video_capture) -> None`
**Purpose**: Release resources and clean up  
**Parameters**:
- `video_capture`: OpenCV VideoCapture object  
**Returns**: None  
**Description**: Releases webcam, closes OpenCV windows, generates final report

---

## 2. config.py (Configuration Constants)

### Configuration Constants (Module-level)

```python
# Face Recognition
FACE_RECOGNITION_TOLERANCE: float = 0.5

# Directories
DATASET_DIR: str = "dataset"
ATTENDANCE_DIR: str = "attendance"

# Enrollment
REGISTRATION_CAPTURE_COUNT: int = 5

# Performance
FRAME_RESIZE_SCALE: float = 0.25

# UI
VIDEO_WINDOW_NAME: str = "Smart Attendance System"

# Logging
LOG_LEVEL: str = "INFO"
```

---

## 3. face_utils.py (Face Operations)

### `load_known_faces(dataset_dir: str) -> dict`
**Purpose**: Load all known faces from dataset folder  
**Parameters**:
- `dataset_dir` (str): Path to dataset directory  
**Returns**: 
- `known_faces` (dict): Dictionary with keys:
  - `"encodings"` (list): List of face encoding vectors
  - `"names"` (list): List of corresponding person names  
**Description**: Scans dataset folder, loads images, computes face encodings, returns cached encodings

---

### `detect_faces(frame) -> list`
**Purpose**: Detect all faces in a video frame  
**Parameters**:
- `frame`: OpenCV frame (numpy array)  
**Returns**: 
- `face_locations` (list): List of (top, right, bottom, left) tuples  
**Description**: Uses face_recognition library to detect face bounding boxes

---

### `recognize_face(face_encoding, known_faces: dict, tolerance: float) -> str | None`
**Purpose**: Recognize a face by comparing against known encodings  
**Parameters**:
- `face_encoding`: 128-d face encoding vector
- `known_faces` (dict): Dictionary with "encodings" and "names" keys
- `tolerance` (float): Recognition confidence threshold  
**Returns**: 
- `name` (str): Person's name if recognized
- `None`: If no match found  
**Description**: Compares face encoding against all known encodings, returns best match if within tolerance

---

### `encode_face(face_image) -> list | None`
**Purpose**: Generate face encoding from an image  
**Parameters**:
- `face_image`: OpenCV image (numpy array)  
**Returns**: 
- `encoding` (list): 128-d face encoding vector
- `None`: If no face detected  
**Description**: Generates face encoding vector for a single face image

---

### `add_face_to_known(known_faces: dict, name: str, encoding) -> None`
**Purpose**: Add a new face encoding to the known faces dictionary  
**Parameters**:
- `known_faces` (dict): Dictionary with "encodings" and "names" keys
- `name` (str): Person's name
- `encoding`: Face encoding vector  
**Returns**: None  
**Description**: Appends new encoding and name to in-memory cache (used after enrollment)

---

## 4. attendance_utils.py (Attendance Operations)

### `load_todays_attendance(attendance_dir: str) -> set`
**Purpose**: Load today's attendance records from CSV  
**Parameters**:
- `attendance_dir` (str): Path to attendance directory  
**Returns**: 
- `marked_today` (set): Set of names already marked present today  
**Description**: Reads today's CSV file (if exists), extracts names, returns set for O(1) duplicate checking

---

### `is_already_marked(name: str, marked_today: set) -> bool`
**Purpose**: Check if a person is already marked present today  
**Parameters**:
- `name` (str): Person's name
- `marked_today` (set): Set of names marked today  
**Returns**: 
- `True`: If already marked
- `False`: If not marked yet  
**Description**: O(1) set lookup for duplicate prevention

---

### `mark_attendance(name: str, attendance_dir: str, marked_today: set) -> bool`
**Purpose**: Mark attendance for a person  
**Parameters**:
- `name` (str): Person's name
- `attendance_dir` (str): Path to attendance directory
- `marked_today` (set): Set of names marked today  
**Returns**: 
- `True`: If attendance was marked successfully
- `False`: If already marked or error occurred  
**Description**: Checks for duplicates, appends entry to CSV with timestamp, updates marked_today set

---

### `generate_report(attendance_dir: str) -> None`
**Purpose**: Generate end-of-day attendance report  
**Parameters**:
- `attendance_dir` (str): Path to attendance directory  
**Returns**: None  
**Description**: Reads today's CSV, generates plain-text report with date, total count, and name list

---

### `ensure_attendance_dir(attendance_dir: str) -> None`
**Purpose**: Create attendance directory if it doesn't exist  
**Parameters**:
- `attendance_dir` (str): Path to attendance directory  
**Returns**: None  
**Description**: Creates directory using os.makedirs with exist_ok=True

---

### `get_todays_csv_path(attendance_dir: str) -> str`
**Purpose**: Get the file path for today's CSV file  
**Parameters**:
- `attendance_dir` (str): Path to attendance directory  
**Returns**: 
- `csv_path` (str): Full path to today's CSV file (e.g., "attendance/attendance_2026-05-02.csv")  
**Description**: Constructs CSV filename using current date in YYYY-MM-DD format

---

## 5. enrollment.py (Enrollment Workflow)

### `enroll_new_person(video_capture, dataset_dir: str, known_faces: dict, capture_count: int) -> bool`
**Purpose**: Enroll a new person via live webcam  
**Parameters**:
- `video_capture`: OpenCV VideoCapture object
- `dataset_dir` (str): Path to dataset directory
- `known_faces` (dict): Dictionary with "encodings" and "names" keys
- `capture_count` (int): Number of images to capture  
**Returns**: 
- `True`: If enrollment successful
- `False`: If enrollment failed or cancelled  
**Description**: Orchestrates the enrollment workflow (prompt name, validate, capture, save, update encodings)

---

### `validate_person_name(name: str) -> tuple[bool, str]`
**Purpose**: Validate and sanitize person name  
**Parameters**:
- `name` (str): Raw person name input  
**Returns**: 
- `is_valid` (bool): True if valid, False otherwise
- `sanitized_name` (str): Sanitized name (alphanumeric + underscore + space only)  
**Description**: Validates name (max 50 chars, alphanumeric + underscore + space), prevents path traversal

---

### `capture_face_images(video_capture, person_name: str, capture_count: int) -> list`
**Purpose**: Capture multiple face images from webcam  
**Parameters**:
- `video_capture`: OpenCV VideoCapture object
- `person_name` (str): Person's name (for display)
- `capture_count` (int): Number of images to capture  
**Returns**: 
- `images` (list): List of captured face images (OpenCV frames)  
**Description**: Captures specified number of images with visual feedback, detects faces, returns images

---

### `save_to_dataset(images: list, person_name: str, dataset_dir: str) -> bool`
**Purpose**: Save captured images to dataset folder  
**Parameters**:
- `images` (list): List of face images
- `person_name` (str): Person's name (folder name)
- `dataset_dir` (str): Path to dataset directory  
**Returns**: 
- `True`: If save successful
- `False`: If save failed  
**Description**: Creates person folder, saves images with timestamps, handles file I/O errors

---

### `update_known_faces(images: list, person_name: str, known_faces: dict) -> bool`
**Purpose**: Update in-memory face encodings with new person  
**Parameters**:
- `images` (list): List of face images
- `person_name` (str): Person's name
- `known_faces` (dict): Dictionary with "encodings" and "names" keys  
**Returns**: 
- `True`: If update successful
- `False`: If encoding generation failed  
**Description**: Generates encodings for new images, adds to known_faces dictionary

---

## Method Summary by Module

| Module | Method Count | Key Methods |
|--------|--------------|-------------|
| `main.py` | 4 | `main()`, `initialize_system()`, `run_main_loop()`, `cleanup()` |
| `config.py` | 0 (constants only) | Configuration constants |
| `face_utils.py` | 5 | `load_known_faces()`, `detect_faces()`, `recognize_face()`, `encode_face()`, `add_face_to_known()` |
| `attendance_utils.py` | 6 | `load_todays_attendance()`, `is_already_marked()`, `mark_attendance()`, `generate_report()`, `ensure_attendance_dir()`, `get_todays_csv_path()` |
| `enrollment.py` | 5 | `enroll_new_person()`, `validate_person_name()`, `capture_face_images()`, `save_to_dataset()`, `update_known_faces()` |
| **TOTAL** | **20 methods** | |

---

## Design Notes

### Why These Signatures?
- **Clear inputs/outputs**: Each method has well-defined parameters and return types
- **Single responsibility**: Each method does one thing well
- **Composability**: Methods can be combined to build complex workflows
- **Testability**: Clear signatures make unit testing straightforward

### Business Logic Deferred
- Detailed algorithms (face matching logic, duplicate checking, CSV format) will be defined in **Functional Design** (CONSTRUCTION phase)
- This design focuses on **what** each method does, not **how** it does it

### Security Considerations
- `validate_person_name()` enforces input validation (SECURITY-05)
- Path construction uses sanitized names to prevent traversal attacks
- Error handling will be detailed in Functional Design

---

## Viva Preparation Talking Points

**Q: How many functions does your system have?**
> "The system has 20 functions across 5 modules. main.py has 4 functions for initialization and the main loop. face_utils.py has 5 functions for face operations. attendance_utils.py has 6 functions for CSV and reporting. enrollment.py has 5 functions for the enrollment workflow."

**Q: What does the recognize_face function do?**
> "recognize_face takes a face encoding and compares it against all known face encodings. It returns the person's name if a match is found within the tolerance threshold, or None if no match. This is the core recognition logic."

**Q: How do you prevent duplicate attendance?**
> "The is_already_marked function checks if a name exists in the marked_today set. This is an O(1) lookup, so it's very fast. If the person is already marked, mark_attendance returns False and doesn't write to the CSV."

