# User Stories
## Smart Attendance System with Face Recognition

---

## Story Organization: By Persona

Stories are organized by user persona (Admin, System, Viewer) for clear role-based understanding.

---

# ADMIN STORIES (System Administrator)

## Story 1: Enroll Face via Manual Image Upload

**As an** admin,  
**I want to** manually add face images to the dataset by placing them in person-named folders,  
**so that** users can be recognized by the system without requiring live webcam enrollment.

### Acceptance Criteria
- **Given** I have face images for a person named "John_Doe"
- **When** I create a folder `dataset/John_Doe/` and place images inside
- **Then** the system loads these images at startup and computes face encodings
- **And** the person "John Doe" can be recognized during attendance sessions

### Additional Scenarios
- **Given** multiple images exist for one person
- **When** the system loads the dataset
- **Then** all images are processed and multiple encodings are stored for better accuracy

- **Given** the dataset folder is empty or missing
- **When** the system starts
- **Then** a warning message is displayed indicating no known faces are loaded

---

## Story 2: Enroll Face via Live Webcam Registration

**As an** admin,  
**I want to** enroll new users by capturing their face images live via webcam,  
**so that** I can quickly register users without needing pre-captured images.

### Acceptance Criteria
- **Given** the system is running in enrollment mode
- **When** I enter a person's name and trigger webcam capture
- **Then** the system captures 5 face images from the webcam
- **And** saves them to `dataset/<person_name>/` automatically
- **And** the new face encodings are added to memory without restarting

### Additional Scenarios
- **Given** I enter an invalid name (special characters, too long)
- **When** I attempt enrollment
- **Then** the system displays an error and prompts for a valid name (alphanumeric + underscore + space, max 50 characters)

- **Given** no face is detected during webcam capture
- **When** enrollment is attempted
- **Then** the system displays an error message and allows retry

---

## Story 3: Configure Recognition Threshold

**As an** admin,  
**I want to** adjust the face recognition confidence threshold via a configuration constant,  
**so that** I can tune recognition accuracy based on system performance.

### Acceptance Criteria
- **Given** the `FACE_RECOGNITION_TOLERANCE` constant is defined in `config.py`
- **When** I change the value (e.g., from 0.5 to 0.6)
- **Then** the system uses the new threshold for all face comparisons
- **And** recognition becomes more or less strict based on the value

### Additional Scenarios
- **Given** the threshold is set too low (e.g., 0.3)
- **When** faces are compared
- **Then** more false positives may occur (unknown faces recognized incorrectly)

- **Given** the threshold is set too high (e.g., 0.7)
- **When** faces are compared
- **Then** more false negatives may occur (known faces not recognized)

---

# SYSTEM STORIES (Automated Attendance System)

## Story 4: Detect Faces in Live Webcam Feed

**As a** system,  
**I want to** continuously detect faces in the live webcam feed,  
**so that** I can identify individuals for attendance marking.

### Acceptance Criteria
- **Given** the webcam is active and streaming video
- **When** a face appears in the frame
- **Then** the system detects the face and extracts its bounding box coordinates
- **And** the face region is prepared for recognition

### Additional Scenarios
- **Given** multiple faces appear in a single frame
- **When** detection runs
- **Then** all faces are detected and processed independently

- **Given** no faces are present in the frame
- **When** detection runs
- **Then** no bounding boxes are drawn and no recognition is attempted

---

## Story 5: Recognize Known Faces

**As a** system,  
**I want to** compare detected faces against the known face dataset,  
**so that** I can identify individuals and mark their attendance.

### Acceptance Criteria
- **Given** a face is detected in the webcam feed
- **When** the face encoding is compared against known encodings
- **Then** if a match is found within the tolerance threshold, the person's name is identified
- **And** the name is displayed as a label on the live video feed

### Additional Scenarios
- **Given** a detected face does not match any known face
- **When** recognition runs
- **Then** the face is silently ignored (no label, no bounding box, no log entry)

- **Given** a face matches multiple known faces (edge case)
- **When** recognition runs
- **Then** the closest match (lowest distance) is selected

---

## Story 6: Mark Attendance Automatically

**As a** system,  
**I want to** automatically record attendance when a recognized face is detected,  
**so that** attendance tracking is hands-free and efficient.

### Acceptance Criteria
- **Given** a face is recognized with a valid name
- **When** the person has not been marked present today
- **Then** an attendance entry is created with Name, Date (YYYY-MM-DD), and Time (HH:MM:SS)
- **And** the entry is appended to `attendance/attendance_YYYY-MM-DD.csv`

### Additional Scenarios
- **Given** the `attendance/` folder does not exist
- **When** attendance is marked for the first time
- **Then** the folder is created automatically

- **Given** today's CSV file does not exist
- **When** the first attendance is marked
- **Then** the CSV file is created with headers (Name, Date, Time)

---

## Story 7: Prevent Duplicate Attendance Entries

**As a** system,  
**I want to** prevent marking attendance multiple times for the same person on the same day,  
**so that** attendance records are accurate and free from duplicates.

### Acceptance Criteria
- **Given** the system starts and today's CSV file exists
- **When** the system loads existing attendance records into memory
- **Then** all names marked present today are stored in a set

- **Given** a recognized face matches a name already marked present today
- **When** attendance marking is attempted
- **Then** the system skips the entry and does not write to the CSV

### Additional Scenarios
- **Given** a person appears on camera multiple times in one day
- **When** recognition occurs
- **Then** their name label is still displayed, but no new CSV entry is created

---

## Story 8: Display Live Video Feed with Face Labels

**As a** system,  
**I want to** overlay recognized names on the live webcam feed,  
**so that** users can see real-time recognition results.

### Acceptance Criteria
- **Given** a face is recognized
- **When** the video frame is displayed
- **Then** a bounding rectangle is drawn around the face
- **And** the person's name is displayed as a text label below the rectangle

### Additional Scenarios
- **Given** an unknown face is detected
- **When** the video frame is displayed
- **Then** no bounding box or label is shown (face is ignored)

---

# VIEWER STORIES (Attendance Viewer / Manager)

## Story 9: View Daily Attendance Records

**As a** viewer,  
**I want to** access daily attendance CSV files,  
**so that** I can review who was present on a specific date.

### Acceptance Criteria
- **Given** attendance has been marked for a specific date
- **When** I open `attendance/attendance_YYYY-MM-DD.csv`
- **Then** I see a list of names with their attendance date and time
- **And** the CSV is formatted with headers: Name, Date, Time

### Additional Scenarios
- **Given** no attendance was marked on a specific date
- **When** I check the `attendance/` folder
- **Then** no CSV file exists for that date

---

## Story 10: Generate Attendance Report

**As a** viewer,  
**I want to** generate a plain-text attendance report when the application closes,  
**so that** I have a summary of today's attendance in an easy-to-read format.

### Acceptance Criteria
- **Given** the application is running and attendance has been marked
- **When** I press the `Q` key to quit
- **Then** a report file `attendance/report_YYYY-MM-DD.txt` is generated
- **And** the report includes: date, total attendees, and a list of names with times

### Additional Scenarios
- **Given** no attendance was marked today
- **When** the application closes
- **Then** the report shows "Total Attendees: 0" with an empty list

---

## Story 11: Export Attendance as CSV

**As a** viewer,  
**I want to** access attendance data in CSV format,  
**so that** I can import it into spreadsheet tools for analysis.

### Acceptance Criteria
- **Given** daily CSV files exist in the `attendance/` folder
- **When** I open any CSV file with Excel, Google Sheets, or a text editor
- **Then** the data is properly formatted with columns: Name, Date, Time
- **And** each row represents one attendance entry

### Additional Scenarios
- **Given** I want to analyze attendance over multiple days
- **When** I open multiple daily CSV files
- **Then** I can combine them manually or use a script for aggregation

---

# CROSS-CUTTING STORIES (Error Handling & System Reliability)

## Story 12: Handle Missing Webcam Gracefully

**As a** system,  
**I want to** detect when no webcam is available and exit gracefully,  
**so that** users receive a clear error message instead of a crash.

### Acceptance Criteria
- **Given** no webcam is connected or accessible
- **When** the system attempts to start
- **Then** an error message is displayed: "No webcam detected. Please connect a webcam and try again."
- **And** the application exits cleanly without crashing

---

## Story 13: Handle File I/O Errors Gracefully

**As a** system,  
**I want to** handle file read/write errors with try/except blocks,  
**so that** the system remains stable even when file operations fail.

### Acceptance Criteria
- **Given** a file operation (CSV write, image save, report generation) fails
- **When** the error occurs
- **Then** the system logs the error with a clear message
- **And** continues operation without crashing

### Additional Scenarios
- **Given** the `dataset/` folder is missing
- **When** the system starts
- **Then** a warning is displayed and the system continues with an empty dataset

---

# Story Summary

| Persona | Story Count | Key Stories |
|---------|-------------|-------------|
| **Admin** | 3 | Manual enrollment, Live webcam enrollment, Configure threshold |
| **System** | 5 | Face detection, Recognition, Attendance marking, Duplicate prevention, Live feed overlay |
| **Viewer** | 3 | View CSV, Generate report, Export data |
| **Cross-Cutting** | 2 | Webcam error handling, File I/O error handling |
| **TOTAL** | **13 stories** | |

---

# Requirements Traceability Matrix

| Requirement ID | User Story | Persona |
|----------------|------------|---------|
| FR-01 | Story 4, Story 8 | System |
| FR-02 | Story 4 | System |
| FR-03 | Story 5, Story 3 | System, Admin |
| FR-04 | Story 1 | Admin |
| FR-05 | Story 2 | Admin |
| FR-06 | Story 6 | System |
| FR-07 | Story 7 | System |
| FR-08 | Story 8 | System |
| FR-09 | Story 10 | Viewer |
| FR-10 | Story 3 | Admin |
| NFR-03 | Story 12, Story 13 | System |

---

# INVEST Criteria Verification

All stories have been verified against INVEST principles:

- ✅ **Independent**: Each story can be implemented separately
- ✅ **Negotiable**: Stories describe goals, not implementation details
- ✅ **Valuable**: Each story delivers value to a specific persona
- ✅ **Estimable**: Stories are clear enough to estimate effort
- ✅ **Small**: Each story represents a complete workflow (medium-grained)
- ✅ **Testable**: All stories have clear acceptance criteria with Given/When/Then format
