# Requirements Document
## Smart Attendance System with Face Recognition

---

## Intent Analysis Summary

| Field | Value |
|---|---|
| **User Request** | Build a Python-based smart attendance system using face recognition |
| **Request Type** | New Project (Greenfield) |
| **Scope Estimate** | Single Application — multiple components (webcam capture, face detection/recognition, enrollment, attendance logging, report generation) |
| **Complexity Estimate** | Moderate — computer vision pipeline, file I/O, dataset management, dual enrollment modes |
| **Target OS** | Windows |
| **Primary Language** | Python |

---

## Functional Requirements

### FR-01: Webcam Video Capture
- The system MUST capture live video from the default system webcam using OpenCV.
- The system MUST display a live video feed window with real-time face annotations.
- The user MUST be able to quit the application by pressing the `Q` key.

### FR-02: Face Detection
- The system MUST detect faces in each video frame in real time.
- Face detection MUST use the `face_recognition` library (dlib-based HOG or CNN model).
- Detection MUST handle multiple faces in a single frame simultaneously.

### FR-03: Face Recognition
- The system MUST compare detected faces against a dataset of known faces.
- Recognition MUST use the `face_recognition` library's face encoding comparison.
- A configurable tolerance/confidence threshold MUST be defined as a named constant at the top of the main script (default: `0.5`).
- Unknown faces (below confidence threshold) MUST be silently ignored — no label displayed, no log entry created.

### FR-04: Known Face Dataset Management — Manual Enrollment
- The system MUST support loading known faces from a `dataset/` folder at the workspace root.
- Each person's images MUST be stored in a subfolder named after that person (e.g., `dataset/John_Doe/`).
- The system MUST load all images from all subfolders at startup and compute face encodings.
- Multiple images per person MUST be supported to improve recognition accuracy.

### FR-05: Known Face Dataset Management — Live Webcam Enrollment
- The system MUST provide a live webcam registration mode to enroll new faces.
- During registration, the user MUST be prompted to enter the person's name.
- The system MUST capture a configurable number of face images from the webcam (default: 5 images).
- Captured images MUST be saved to `dataset/<person_name>/` automatically.
- After capture, the new face encodings MUST be added to the in-memory dataset without restarting.

### FR-06: Attendance Marking
- When a recognized face is detected, the system MUST record an attendance entry.
- Each attendance entry MUST include: Name, Date (YYYY-MM-DD), Time (HH:MM:SS).
- Attendance MUST be saved to a daily CSV file named `attendance/attendance_YYYY-MM-DD.csv`.
- The `attendance/` folder MUST be created automatically if it does not exist.

### FR-07: Duplicate Entry Prevention
- The system MUST prevent duplicate attendance entries for the same person on the same day.
- On startup, the system MUST load existing entries from today's CSV file (if it exists) into memory.
- A person's attendance MUST only be recorded once per day regardless of how many times they appear on camera.

### FR-08: Live Video Overlay
- The system MUST draw a bounding rectangle around each detected face in the live feed.
- For recognized faces, the person's name MUST be displayed as a label below the bounding box.
- Unknown/unrecognized faces MUST have no bounding box or label displayed.

### FR-09: Attendance Report Generation
- When the application closes (user presses `Q`), the system MUST generate a report.
- The report MUST be a plain-text `.txt` file saved to `attendance/report_YYYY-MM-DD.txt`.
- The report MUST include: date, total number of attendees, and a list of names with their recorded times.

### FR-10: Configuration
- The following values MUST be defined as named constants at the top of the main script:
  - `FACE_RECOGNITION_TOLERANCE` (default: `0.5`)
  - `DATASET_DIR` (default: `"dataset"`)
  - `ATTENDANCE_DIR` (default: `"attendance"`)
  - `REGISTRATION_CAPTURE_COUNT` (default: `5`)

---

## Non-Functional Requirements

### NFR-01: Code Quality
- All code MUST be clean, well-commented, and beginner-friendly.
- Each function MUST have a docstring explaining its purpose, parameters, and return value.
- Inline comments MUST explain non-obvious logic.
- Code MUST follow PEP 8 style guidelines.

### NFR-02: Performance
- Face detection and recognition MUST process frames fast enough for a smooth live feed (target: ≥15 FPS on a standard Windows laptop with integrated webcam).
- Face encodings for the dataset MUST be computed once at startup and cached in memory — NOT recomputed per frame.

### NFR-03: Reliability & Error Handling
- The system MUST handle the case where no webcam is detected and exit gracefully with a clear error message.
- The system MUST handle the case where the `dataset/` folder is empty or missing and warn the user.
- All file I/O operations (CSV read/write, image save, report write) MUST use try/except blocks with informative error messages.
- The application MUST release the webcam and close all OpenCV windows on exit, even if an error occurs (use try/finally).

### NFR-04: Security (SECURITY EXTENSION — ENABLED)
- **SECURITY-03**: Structured logging MUST be used (Python `logging` module). Log output MUST include timestamp, log level, and message. No PII (face encodings, raw images) MUST appear in log output.
- **SECURITY-09**: Error messages shown to the user MUST be generic and informative — no internal stack traces displayed in the UI or video feed.
- **SECURITY-10**: All dependencies MUST use exact pinned versions in `requirements.txt`. A `pip-audit` or `safety` check MUST be documented in build instructions.
- **SECURITY-15**: All external calls (file I/O, webcam access, CSV operations) MUST have explicit error handling. The application MUST fail closed — on error, halt the operation and log it rather than continuing in an undefined state.
- **SECURITY-11**: Security-critical logic (file path construction, input validation for person names) MUST be isolated in dedicated utility functions.
- **SECURITY-05**: Person name input during enrollment MUST be validated and sanitized (alphanumeric + underscore + space only, max 50 characters) to prevent path traversal attacks.

### NFR-05: Property-Based Testing (PBT EXTENSION — ENABLED)
- The `Hypothesis` framework MUST be used for property-based testing.
- PBT MUST be applied to: attendance deduplication logic, name sanitization, CSV read/write round-trips, and report generation.
- PBT tests MUST complement (not replace) example-based unit tests.
- See PBT rules PBT-01 through PBT-10 for full enforcement details.

### NFR-06: Dependency Management
- A `requirements.txt` with exact pinned versions MUST be provided.
- A `README.md` MUST document installation steps, folder structure, and usage instructions.

### NFR-07: Project Structure
- The project MUST follow a clean, beginner-friendly folder structure (see Project Structure section below).

---

## Project Structure

```
smart-attendance-system/
├── main.py                  # Entry point — webcam loop, attendance marking
├── face_utils.py            # Face loading, encoding, recognition helpers
├── attendance_utils.py      # CSV read/write, duplicate check, report generation
├── enrollment.py            # Live webcam enrollment mode
├── config.py                # All configurable constants
├── dataset/                 # Known faces (one subfolder per person)
│   └── <Person_Name>/
│       └── image1.jpg
├── attendance/              # Daily CSV files and reports (auto-created)
├── tests/
│   ├── test_attendance_utils.py   # Example-based + PBT tests
│   ├── test_face_utils.py         # Example-based tests
│   └── conftest.py                # Shared fixtures
├── requirements.txt
└── README.md
```

---

## Extension Configuration

| Extension | Enabled | Decided At |
|---|---|---|
| Security Baseline | Yes (Full) | Requirements Analysis |
| Property-Based Testing | Yes (Full) | Requirements Analysis |

---

## Key Decisions

| Decision | Choice | Rationale |
|---|---|---|
| Face recognition library | `face_recognition` (dlib) | High accuracy, beginner-friendly API, well-documented |
| Enrollment modes | Both manual + live webcam | Maximum flexibility for users |
| Unknown face handling | Silently ignore | Cleaner UI, avoids noise |
| CSV structure | One file per day | Easy to archive, simple to query per day |
| Reporting | Plain-text `.txt` report | Simple, no extra dependencies |
| Threshold | Configurable constant | Beginner-friendly, easy to tune |
| Target OS | Windows | User's environment |
| Dependencies | Pinned `requirements.txt` | Reproducibility and security |
