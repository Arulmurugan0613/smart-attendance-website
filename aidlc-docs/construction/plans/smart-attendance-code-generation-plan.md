# Code Generation Plan
## Smart Attendance System with Face Recognition

---

## Unit Context

**Unit Name**: smart-attendance (single cohesive application)

**Stories Implemented**: All 13 user stories
- Admin Stories (3): Manual enrollment, Live enrollment, Configure threshold
- System Stories (5): Detect faces, Recognize faces, Mark attendance, Prevent duplicates, Display overlay
- Viewer Stories (3): View CSV, Generate report, Export data
- Cross-cutting Stories (2): Webcam error handling, File I/O error handling

**Dependencies**: None (single standalone application)

**Code Location**: Workspace root (greenfield project)

---

## Project Structure

```
smart-attendance-system/
├── main.py                  # Entry point
├── config.py                # Configuration constants
├── face_utils.py            # Face operations
├── attendance_utils.py      # Attendance operations
├── enrollment.py            # Enrollment workflow
├── requirements.txt         # Dependencies
├── README.md                # Setup and usage instructions
├── dataset/                 # Known faces (auto-created)
└── attendance/              # CSV files and reports (auto-created)
```

---

## Code Generation Steps

### Step 1: Generate config.py
- [x] Create `config.py` with all configuration constants
- [ ] Include: FACE_RECOGNITION_TOLERANCE, DATASET_DIR, ATTENDANCE_DIR, REGISTRATION_CAPTURE_COUNT, FRAME_RESIZE_SCALE, VIDEO_WINDOW_NAME, LOG_LEVEL
- [ ] Add docstring explaining configuration purpose
- [ ] **Stories**: Story 3 (Configure threshold)

### Step 2: Generate face_utils.py
- [x] Create `face_utils.py` with face operation functions
- [ ] Implement: `load_known_faces()`, `detect_faces()`, `recognize_face()`, `encode_face()`, `add_face_to_known()`
- [ ] Include all critical implementation requirements:
  - Compare ALL encodings per person
  - Use argmin for best match
  - Frame resizing to 0.25x
  - Error handling with try/except
- [ ] Add comprehensive docstrings for each function
- [ ] **Stories**: Story 1 (Manual enrollment), Story 4 (Detect faces), Story 5 (Recognize faces)

### Step 3: Generate attendance_utils.py
- [x] Create `attendance_utils.py` with attendance operation functions
- [ ] Implement: `load_todays_attendance()`, `is_already_marked()`, `mark_attendance()`, `generate_report()`, `ensure_attendance_dir()`, `get_todays_csv_path()`
- [ ] Include all critical implementation requirements:
  - O(1) duplicate checking with set
  - CSV auto-creation with headers
  - Error handling with try/except
- [ ] Add comprehensive docstrings for each function
- [ ] **Stories**: Story 6 (Mark attendance), Story 7 (Prevent duplicates), Story 9 (View CSV), Story 10 (Generate report), Story 11 (Export CSV)

### Step 4: Generate enrollment.py
- [x] Create `enrollment.py` with enrollment workflow functions
- [ ] Implement: `enroll_new_person()`, `validate_person_name()`, `capture_face_images()`, `save_to_dataset()`, `update_known_faces()`
- [ ] Include all critical implementation requirements:
  - Name validation (alphanumeric + _ + space, max 50 chars)
  - Path traversal prevention
  - Webcam stability check (`if not ret: continue`)
  - Error handling with try/except
- [ ] Add comprehensive docstrings for each function
- [ ] **Stories**: Story 2 (Live enrollment)

### Step 5: Generate main.py
- [x] Create `main.py` with application entry point and main loop
- [ ] Implement: `main()`, `initialize_system()`, `run_main_loop()`, `cleanup()`
- [ ] Include all critical implementation requirements:
  - Webcam stability check (`if not ret: continue`)
  - Color-coded bounding boxes (green for known)
  - cv2.putText() for name labels
  - Keyboard controls (Q=quit, E=enroll)
  - Global error handling with try/finally
- [ ] Add comprehensive docstrings for each function
- [ ] **Stories**: Story 8 (Display overlay), Story 12 (Webcam error handling), Story 13 (File I/O error handling)

### Step 6: Generate requirements.txt
- [x] Create `requirements.txt` with pinned dependencies
- [ ] Include: opencv-python, cmake, dlib, face-recognition with exact versions
- [ ] Add comments for Windows-specific installation notes
- [ ] **Stories**: NFR-06 (Dependency management)

### Step 7: Generate README.md
- [x] Create `README.md` with complete documentation
- [ ] Include sections:
  - Project overview
  - Features list
  - Installation instructions (Windows-specific)
  - Folder structure
  - Usage instructions
  - Troubleshooting guide (dlib installation, webcam issues)
  - Configuration options
- [ ] Add viva preparation notes
- [ ] **Stories**: NFR-06 (Documentation)

### Step 8: Generate INSTALL_WINDOWS.md
- [x] Create `INSTALL_WINDOWS.md` with detailed Windows installation guide
- [ ] Include:
  - Prerequisites (Python 3.8+, pip, Visual C++ Build Tools)
  - Step-by-step installation (venv, setuptools, dependencies)
  - Common errors and solutions (dlib, cmake, setuptools)
  - Alternative installation methods (Conda, prebuilt wheels)
- [ ] **Stories**: NFR-06 (Documentation)

### Step 9: Generate Code Summary
- [x] Create `aidlc-docs/construction/smart-attendance/code/code-summary.md`
- [ ] Include:
  - Module overview with line counts
  - Key functions per module
  - Critical implementation features
  - Story traceability matrix
  - Viva preparation talking points
- [ ] **Stories**: All stories (summary)

---

## Story Traceability Matrix

| Story | Module | Functions | Status |
|-------|--------|-----------|--------|
| Story 1: Manual enrollment | face_utils.py | load_known_faces() | [x] |
| Story 2: Live enrollment | enrollment.py | enroll_new_person(), validate_person_name(), capture_face_images(), save_to_dataset(), update_known_faces() | [x] |
| Story 3: Configure threshold | config.py | FACE_RECOGNITION_TOLERANCE | [x] |
| Story 4: Detect faces | face_utils.py | detect_faces() | [x] |
| Story 5: Recognize faces | face_utils.py | recognize_face() | [x] |
| Story 6: Mark attendance | attendance_utils.py | mark_attendance() | [x] |
| Story 7: Prevent duplicates | attendance_utils.py | is_already_marked(), load_todays_attendance() | [x] |
| Story 8: Display overlay | main.py | run_main_loop() | [x] |
| Story 9: View CSV | attendance_utils.py | CSV file format | [x] |
| Story 10: Generate report | attendance_utils.py | generate_report() | [x] |
| Story 11: Export CSV | attendance_utils.py | CSV file format | [x] |
| Story 12: Webcam error handling | main.py | initialize_system(), run_main_loop() | [x] |
| Story 13: File I/O error handling | All modules | try/except blocks | [x] |

---

## Critical Implementation Requirements Checklist

### Face Recognition Logic
- [ ] Compare ALL encodings per person (not just first)
- [ ] Use argmin for best match: `best_match_index = np.argmin(distances)`
- [ ] Matching logic: If `distances[best_match_index] < tolerance`, return name

### Webcam Stability
- [ ] Add frame read check: `if not ret: continue`

### CSV Safety
- [ ] Check file existence before reading
- [ ] Create CSV with headers if missing
- [ ] CSV format: Name, Date (YYYY-MM-DD), Time (HH:MM:SS)

### Encoding Storage
- [ ] Use parallel lists: `known_faces = {"encodings": [...], "names": [...]}`
- [ ] Try/except with fallback for missing dataset

### Performance
- [ ] Resize frame: `small_frame = cv2.resize(frame, (0,0), fx=0.25, fy=0.25)`

### Visual Feedback
- [ ] Color-coded boxes: Green (0, 255, 0) for known faces
- [ ] Name labels: Use `cv2.putText()` to display names

### Security
- [ ] Path traversal prevention in `validate_person_name()`
- [ ] Input validation: Alphanumeric + _ + space, max 50 chars

### Error Handling
- [ ] All file I/O operations have try/except blocks
- [ ] Webcam failure exits gracefully with error message
- [ ] Missing dataset warns user but continues

### Logging
- [ ] Use Python logging module
- [ ] Format: timestamp, level, message
- [ ] No PII in logs (no face encodings, no raw images)

---

## Estimated Code Size

| Module | Estimated Lines | Purpose |
|--------|----------------|---------|
| config.py | ~30 | Configuration constants |
| face_utils.py | ~150 | Face operations (5 functions) |
| attendance_utils.py | ~120 | Attendance operations (6 functions) |
| enrollment.py | ~180 | Enrollment workflow (5 functions) |
| main.py | ~200 | Entry point and main loop (4 functions) |
| requirements.txt | ~10 | Dependencies |
| README.md | ~100 | Documentation |
| INSTALL_WINDOWS.md | ~80 | Windows installation guide |
| **TOTAL** | **~870 lines** | |

---

## Generation Sequence

1. **Configuration** (Step 1): config.py
2. **Core Logic** (Steps 2-4): face_utils.py, attendance_utils.py, enrollment.py
3. **Application Entry** (Step 5): main.py
4. **Dependencies** (Step 6): requirements.txt
5. **Documentation** (Steps 7-8): README.md, INSTALL_WINDOWS.md
6. **Summary** (Step 9): code-summary.md

---

## Completion Criteria

- [ ] All 9 steps completed and marked [x]
- [ ] All 13 stories implemented and marked [x]
- [ ] All critical implementation requirements met
- [ ] All security requirements implemented
- [ ] All error handling in place
- [ ] Documentation complete
- [ ] Code ready for Build & Test phase

---

**Plan Status**: Ready for approval  
**Next Step**: Get user approval, then execute generation steps sequentially
