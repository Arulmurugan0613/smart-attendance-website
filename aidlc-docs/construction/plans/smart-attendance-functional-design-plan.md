# Functional Design Plan
## Smart Attendance System with Face Recognition

---

## Design Context

Based on the application design and requirements, this functional design will detail:
- **10 core algorithms**: Face loading, detection, recognition, encoding, attendance marking, duplicate checking, enrollment, validation, report generation
- **Domain entities**: Face encodings, attendance records, enrollment requests
- **Business rules**: Recognition thresholds, duplicate prevention, name validation, CSV format
- **Data structures**: Encoding storage, attendance tracking, file formats

---

## Critical Implementation Requirements (From User Feedback)

The following implementation details MUST be incorporated into the functional design:

### Face Recognition Logic
1. **Compare ALL encodings per person** (not just first encoding)
2. **Use argmin for best match**: `distances = face_distance(known_encodings, new_encoding); best_match_index = argmin(distances)`
3. **Matching logic**: If `distances[best_match_index] < tolerance`, return name; else return None

### Webcam Stability
4. **Add frame read check**: `if not ret: continue` to prevent crashes

### CSV Safety
5. **Check file existence**: Create CSV with headers if missing
6. **CSV format**: Name, Date (YYYY-MM-DD), Time (HH:MM:SS)

### Encoding Storage
7. **Use encodings.pkl format**: `{name: [encoding_vectors]}`
8. **Try/except with fallback**: Load encodings with try/except, use empty dict if missing

### Performance
9. **Resize frame**: `small_frame = cv2.resize(frame, (0,0), fx=0.25, fy=0.25)` for faster processing

### Visual Feedback
10. **Color-coded boxes**: Green for known faces, red for unknown
11. **Name labels**: Use `cv2.putText()` to display names

### Security
12. **Path traversal prevention**: Sanitize names in `validate_person_name()`

---

## Functional Design Questions

### Q1: Face Encoding Storage Strategy

When loading known faces from the dataset, how should face encodings be stored and managed?

**Options:**
- **A)** Load at startup, save to encodings.pkl, reload from pkl on subsequent runs (faster startup after first run)
- **B)** Always recompute encodings from images at startup (slower but always fresh)
- **C)** Hybrid: Load from pkl if exists, otherwise compute and save (best of both worlds)

[Answer]: A

**Rationale for your choice:**
[Answer]: Load at startup and save to encodings.pkl. On subsequent runs, load from pkl for faster startup. This is the most efficient approach for a college project.

---

### Q2: Face Recognition Matching Strategy

When a face is detected, how should it be matched against known faces?

**Options:**
- **A)** Compare against ALL encodings for each person, use minimum distance (argmin) for best match (most accurate)
- **B)** Compare against first encoding only for each person (faster but less accurate)
- **C)** Compare against average encoding for each person (balanced)

[Answer]: A

**Rationale for your choice:**
[Answer]: Compare against ALL encodings per person and use argmin to find the best match. This is the most accurate approach and handles multiple images per person correctly.

---

### Q3: File Locking for CSV Operations

When multiple processes might access the attendance CSV file, how should file access be managed?

**Options:**
- **A)** No file locking (assume single instance, simpler implementation)
- **B)** Use file locking mechanism (fcntl on Linux, msvcrt on Windows)
- **C)** Use database instead of CSV (more complex)

[Answer]: A

**Rationale for your choice:**
[Answer]: No file locking needed. This is a single-instance desktop application. File locking would add unnecessary complexity for a college project.

---

## Functional Design Artifacts to Generate

Based on the answers above, the following artifacts will be created:

### Business Logic Model
- [x] Generate `business-logic-model.md` with detailed algorithms:
  - [x] **Algorithm 1**: Load Known Faces from Dataset
  - [x] **Algorithm 2**: Detect Faces in Frame
  - [x] **Algorithm 3**: Recognize Face
  - [x] **Algorithm 4**: Mark Attendance
  - [x] **Algorithm 5**: Load Today's Attendance
  - [x] **Algorithm 6**: Validate Person Name
  - [x] **Algorithm 7**: Capture Face Images
  - [x] **Algorithm 8**: Save to Dataset
  - [x] **Algorithm 9**: Update Known Faces
  - [x] **Algorithm 10**: Generate Report

### Domain Entities
- [x] Generate `domain-entities.md` with entity definitions:
  - [x] **FaceEncoding**: 128-d vector, person name, source image path
  - [x] **Person**: Name, list of face encodings, enrollment date
  - [x] **AttendanceRecord**: Name, date, time, marked flag
  - [x] **AttendanceSession**: Date, set of marked names, CSV file path
  - [x] **EnrollmentRequest**: Person name, captured images, validation status
  - [x] **AttendanceReport**: Date, total count, list of records

### Business Rules
- [x] Generate `business-rules.md` with validation and business rules:
  - [x] **Recognition Rules**: Tolerance, argmin matching, unknown face handling
  - [x] **Attendance Rules**: One entry per day, CSV format, duplicate prevention
  - [x] **Enrollment Rules**: Name validation, path traversal prevention, immediate recognition
  - [x] **Persistence Rules**: Encoding storage, dataset structure, file naming
  - [x] **Error Handling Rules**: Webcam failure, missing dataset, file I/O errors
  - [x] **UI Rules**: Color-coded boxes, name labels, keyboard controls
  - [x] **Logging Rules**: Structured logging, no PII, appropriate levels

---

## Design Validation

- [x] Verify all 10 functional requirements have detailed algorithms
- [x] Verify all critical implementation requirements are incorporated
- [x] Verify all security requirements (input validation, path sanitization) are detailed
- [x] Verify all error handling scenarios are covered
- [x] Verify performance optimizations (frame resizing, encoding caching) are included
- [x] Verify duplicate prevention logic is O(1) efficient
- [x] Verify all data structures are clearly defined

---

**Plan Status**: Ready for execution  
**Next Step**: Generate all functional design artifacts based on approved answers
