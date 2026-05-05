# Application Design Plan
## Smart Attendance System with Face Recognition

---

## Design Context

Based on the requirements and user stories, this application needs:
- **5 core functional areas**: Webcam capture, face detection/recognition, enrollment, attendance tracking, reporting
- **Data management**: Face encodings, daily CSV files, dataset folder structure
- **User interactions**: Live video feed, enrollment mode, configuration
- **Error handling**: Webcam failures, file I/O errors, missing dataset

---

## Design Questions

### Q1: Module Organization Strategy

The application has several functional areas (face recognition, attendance tracking, enrollment, configuration). How should these be organized into modules?

**Options:**
- **A)** Single monolithic `main.py` with all logic (simplest for beginners)
- **B)** Separate modules by functional area: `face_utils.py`, `attendance_utils.py`, `enrollment.py`, `config.py`, `main.py` (clean separation)
- **C)** Object-oriented design with classes: `FaceRecognizer`, `AttendanceManager`, `EnrollmentService` (more advanced)

[Answer]: B

**Rationale for your choice:**
[Answer]: Clean separation of concerns makes code easier to understand and maintain. Each module has a clear responsibility. Good for college project explanation in viva.

---

### Q2: Configuration Management

The system has several configurable constants (tolerance threshold, directory paths, capture count). How should these be managed?

**Options:**
- **A)** Define all constants at the top of `main.py` (simple, all in one place)
- **B)** Create a dedicated `config.py` module with all constants (clean separation, easy to find)
- **C)** Use a JSON/YAML configuration file (more flexible, but adds complexity)

[Answer]: B

**Rationale for your choice:**
[Answer]: Dedicated config module is clean and professional. Easy to explain in viva. No need for JSON/YAML complexity for a college project.

---

### Q3: Error Handling Strategy

The system needs to handle various errors (webcam failures, file I/O errors, missing dataset). What error handling approach should be used?

**Options:**
- **A)** Try/except blocks in each function with logging (defensive, explicit)
- **B)** Global exception handler at the top level (centralized, but less granular)
- **C)** Mix of both: critical operations have try/except, plus global handler for unexpected errors (comprehensive)

[Answer]: C

**Rationale for your choice:**
[Answer]: Best of both worlds. Critical operations (file I/O, webcam) have explicit error handling. Global handler catches unexpected errors. Meets NFR-03 requirements.

---

## Design Artifacts to Generate

Based on the answers above, the following artifacts will be created:

### Component Design
- [x] Generate `components.md` with 5 modules:
  - [x] `main.py` - Entry point, main loop, webcam management
  - [x] `config.py` - All configuration constants
  - [x] `face_utils.py` - Face loading, encoding, detection, recognition
  - [x] `attendance_utils.py` - CSV operations, duplicate checking, report generation
  - [x] `enrollment.py` - Live webcam enrollment workflow

### Method Signatures
- [x] Generate `component-methods.md` with method signatures for each module:
  - [x] `main.py` methods: `main()`, `initialize_system()`, `run_main_loop()`, `cleanup()`
  - [x] `config.py` constants: All configuration values
  - [x] `face_utils.py` methods: `load_known_faces()`, `detect_faces()`, `recognize_face()`, `encode_face()`
  - [x] `attendance_utils.py` methods: `load_todays_attendance()`, `mark_attendance()`, `is_already_marked()`, `generate_report()`
  - [x] `enrollment.py` methods: `enroll_new_person()`, `capture_face_images()`, `validate_person_name()`, `save_to_dataset()`

### Service Layer Assessment
- [x] Generate `services.md` with service layer analysis:
  - [x] Determine if service layer is needed (N/A - not needed for this application)
  - [x] Document rationale for decision

### Component Dependencies
- [x] Generate `component-dependency.md` with:
  - [x] Dependency matrix showing which modules depend on which
  - [x] Data flow diagrams (ASCII art)
  - [x] Communication patterns between modules

### Consolidated Design Document
- [x] Generate `application-design.md` consolidating all design artifacts:
  - [x] Architecture overview with ASCII diagram
  - [x] Module responsibilities summary
  - [x] Key design decisions
  - [x] Viva preparation talking points

---

## Design Validation

- [x] Verify all functional requirements are covered by components
- [x] Verify all user stories are supported by the design
- [x] Verify error handling strategy meets NFR-03
- [x] Verify security requirements (input validation, path sanitization) are addressed
- [x] Verify design is beginner-friendly and explainable for viva

---

**Plan Status**: Ready for execution  
**Next Step**: Generate all design artifacts based on approved answers
