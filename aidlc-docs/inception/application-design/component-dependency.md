# Component Dependencies
## Smart Attendance System with Face Recognition

---

## Dependency Matrix

| Module | Depends On | Used By | External Dependencies |
|--------|------------|---------|----------------------|
| `main.py` | config, face_utils, attendance_utils, enrollment | None (entry point) | cv2, logging |
| `config.py` | None | main, face_utils, attendance_utils, enrollment | None |
| `face_utils.py` | config | main, enrollment | face_recognition, cv2, os, logging |
| `attendance_utils.py` | config | main | csv, datetime, os, logging |
| `enrollment.py` | config, face_utils | main | cv2, os, re, logging |

---

## Dependency Graph (ASCII)

```
                    +-------------+
                    |   main.py   |
                    | (Entry Point)|
                    +-------------+
                          |
          +---------------+---------------+---------------+
          |               |               |               |
          v               v               v               v
    +-----------+   +-------------+  +----------------+  +-------------+
    | config.py |   | face_utils  |  | attendance_    |  | enrollment  |
    | (Config)  |   | (Face Ops)  |  | utils (CSV)    |  | (Enroll)    |
    +-----------+   +-------------+  +----------------+  +-------------+
          ^               ^                  ^                  |
          |               |                  |                  |
          +---------------+------------------+------------------+
                          |
                    (All modules read config)
```

---

## Detailed Dependency Analysis

### main.py Dependencies

**Internal Dependencies**:
- `config.py` - Reads all configuration constants
- `face_utils.py` - Calls `load_known_faces()`, `detect_faces()`, `recognize_face()`
- `attendance_utils.py` - Calls `load_todays_attendance()`, `mark_attendance()`, `generate_report()`
- `enrollment.py` - Calls `enroll_new_person()` when user presses 'E'

**External Dependencies**:
- `cv2` (OpenCV) - Webcam capture, video display, frame manipulation
- `logging` - Application logging

**Coupling Level**: High (orchestrator - intentionally depends on all modules)

---

### config.py Dependencies

**Internal Dependencies**: None (pure configuration)

**External Dependencies**: None

**Coupling Level**: None (zero coupling - only provides constants)

---

### face_utils.py Dependencies

**Internal Dependencies**:
- `config.py` - Reads `DATASET_DIR`, `FACE_RECOGNITION_TOLERANCE`

**External Dependencies**:
- `face_recognition` - Face detection, encoding, comparison
- `cv2` (OpenCV) - Image loading and manipulation
- `os` - File system operations (scan dataset folder)
- `logging` - Operation logging

**Coupling Level**: Low (only depends on config)

---

### attendance_utils.py Dependencies

**Internal Dependencies**:
- `config.py` - Reads `ATTENDANCE_DIR`

**External Dependencies**:
- `csv` - CSV file read/write operations
- `datetime` - Timestamp generation (date, time)
- `os` - Directory creation, file path operations
- `logging` - Operation logging

**Coupling Level**: Low (only depends on config)

---

### enrollment.py Dependencies

**Internal Dependencies**:
- `config.py` - Reads `DATASET_DIR`, `REGISTRATION_CAPTURE_COUNT`
- `face_utils.py` - Calls `encode_face()`, `add_face_to_known()` to update encodings

**External Dependencies**:
- `cv2` (OpenCV) - Webcam capture for enrollment
- `os` - Directory creation, file path operations
- `re` - Regular expression for name validation
- `logging` - Operation logging

**Coupling Level**: Medium (depends on config and face_utils)

---

## Data Flow Diagrams

### Startup Flow

```
User starts application
         |
         v
    +----------+
    | main.py  |
    +----------+
         |
         +---> config.py (load constants)
         |
         +---> face_utils.load_known_faces()
         |         |
         |         +---> Scan dataset/ folder
         |         +---> Load images
         |         +---> Generate encodings
         |         +---> Return {encodings, names}
         |
         +---> attendance_utils.load_todays_attendance()
         |         |
         |         +---> Check if today's CSV exists
         |         +---> Read CSV if exists
         |         +---> Return set of marked names
         |
         v
    Main loop ready
```

---

### Face Recognition Flow

```
Webcam captures frame
         |
         v
    +----------+
    | main.py  |
    +----------+
         |
         +---> face_utils.detect_faces(frame)
         |         |
         |         +---> Return face locations
         |
         +---> For each detected face:
                   |
                   +---> face_utils.recognize_face(encoding, known_faces, tolerance)
                   |         |
                   |         +---> Compare with all known encodings
                   |         +---> Return name if match found
                   |
                   +---> If recognized:
                             |
                             +---> attendance_utils.is_already_marked(name, marked_today)
                             |         |
                             |         +---> Check if name in set
                             |
                             +---> If not marked:
                                       |
                                       +---> attendance_utils.mark_attendance(name, dir, set)
                                                 |
                                                 +---> Append to CSV
                                                 +---> Add to marked_today set
```

---

### Enrollment Flow

```
User presses 'E' key
         |
         v
    +----------+
    | main.py  |
    +----------+
         |
         +---> enrollment.enroll_new_person(video_capture, dataset_dir, known_faces, count)
                   |
                   +---> enrollment.validate_person_name(input)
                   |         |
                   |         +---> Validate format (alphanumeric + _ + space, max 50)
                   |         +---> Sanitize (prevent path traversal)
                   |         +---> Return (is_valid, sanitized_name)
                   |
                   +---> enrollment.capture_face_images(video_capture, name, count)
                   |         |
                   |         +---> Capture 5 images from webcam
                   |         +---> Return list of images
                   |
                   +---> enrollment.save_to_dataset(images, name, dataset_dir)
                   |         |
                   |         +---> Create dataset/<name>/ folder
                   |         +---> Save images with timestamps
                   |
                   +---> enrollment.update_known_faces(images, name, known_faces)
                             |
                             +---> face_utils.encode_face(image) for each image
                             +---> face_utils.add_face_to_known(known_faces, name, encoding)
                             +---> Update in-memory encodings
```

---

### Shutdown Flow

```
User presses 'Q' key
         |
         v
    +----------+
    | main.py  |
    +----------+
         |
         +---> attendance_utils.generate_report(attendance_dir)
         |         |
         |         +---> Read today's CSV
         |         +---> Generate plain-text report
         |         +---> Save to report_YYYY-MM-DD.txt
         |
         +---> main.cleanup(video_capture)
                   |
                   +---> Release webcam
                   +---> Close OpenCV windows
                   +---> Exit application
```

---

## Communication Patterns

### Function Call Pattern (Synchronous)
- All module interactions use direct function calls
- No asynchronous operations or callbacks
- Simple, linear execution flow

### Data Passing Pattern
- **Pass by value**: Primitive types (strings, ints, floats)
- **Pass by reference**: Collections (dicts, sets, lists) for efficiency
- **Immutable config**: config.py constants are read-only

### Error Handling Pattern
- Each module handles its own errors with try/except
- Errors are logged and returned as boolean success/failure
- main.py checks return values and handles failures gracefully

---

## Coupling Analysis

### Tight Coupling (Intentional)
- `main.py` → all modules (orchestrator pattern - acceptable)
- `enrollment.py` → `face_utils.py` (enrollment needs to update encodings - acceptable)

### Loose Coupling (Good)
- `face_utils.py` → only `config.py`
- `attendance_utils.py` → only `config.py`
- All modules independent of each other (except enrollment → face_utils)

### Zero Coupling (Excellent)
- `config.py` → no dependencies (pure configuration)

---

## Dependency Injection Points

### Where Dependencies Are Injected

1. **main.py → face_utils.py**
   - `known_faces` dict passed to `recognize_face()`
   - Allows testing with mock face data

2. **main.py → attendance_utils.py**
   - `marked_today` set passed to `mark_attendance()`
   - Allows testing with mock attendance data

3. **main.py → enrollment.py**
   - `video_capture` object passed to `enroll_new_person()`
   - `known_faces` dict passed for updating
   - Allows testing with mock webcam and face data

### Benefits
- **Testability**: Easy to inject mock objects for unit testing
- **Flexibility**: Can swap implementations without changing code
- **Clarity**: Dependencies are explicit in function signatures

---

## Circular Dependency Prevention

### Current State: No Circular Dependencies ✅

**Dependency Chain**:
```
main.py → config.py (one-way)
main.py → face_utils.py → config.py (one-way)
main.py → attendance_utils.py → config.py (one-way)
main.py → enrollment.py → face_utils.py → config.py (one-way)
```

**Why No Circles**:
- `config.py` has zero dependencies (leaf node)
- `face_utils.py` and `attendance_utils.py` don't depend on each other
- `enrollment.py` depends on `face_utils.py` but not vice versa
- `main.py` is the root (depends on all, but nothing depends on it)

---

## Viva Preparation Talking Points

**Q: How are your modules connected?**
> "main.py is the orchestrator that coordinates all other modules. config.py provides constants to everyone. face_utils handles face operations, attendance_utils handles CSV operations, and enrollment handles registration. There are no circular dependencies - the dependency graph is a clean tree structure."

**Q: What happens when a face is recognized?**
> "main.py calls face_utils.detect_faces() to find faces, then face_utils.recognize_face() to identify them. If a name is returned, main.py calls attendance_utils.is_already_marked() to check for duplicates. If not marked, it calls attendance_utils.mark_attendance() to write to the CSV and update the in-memory set."

**Q: How does enrollment work?**
> "When the user presses 'E', main.py calls enrollment.enroll_new_person(). This function validates the name, captures 5 images, saves them to the dataset folder, generates face encodings, and updates the in-memory known_faces dictionary. The system can recognize the new person immediately without restarting."

**Q: Why does enrollment depend on face_utils?**
> "Enrollment needs to generate face encodings for the captured images and add them to the known_faces dictionary. Rather than duplicating the encoding logic, enrollment calls face_utils.encode_face() and face_utils.add_face_to_known(). This follows the DRY principle - Don't Repeat Yourself."

