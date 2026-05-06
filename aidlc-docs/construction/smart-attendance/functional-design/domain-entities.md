# Domain Entities
## Smart Attendance System with Face Recognition

---

## Overview

This document defines the domain entities (data structures) used throughout the Smart Attendance System. Each entity represents a core business concept with clearly defined attributes and relationships.

---

## Entity 1: FaceEncoding

**Purpose**: Represents a single face encoding vector for a person

**Attributes**:
| Attribute | Type | Description | Constraints |
|-----------|------|-------------|-------------|
| `encoding` | numpy.ndarray | 128-dimensional face encoding vector | Shape: (128,), dtype: float64 |
| `person_name` | str | Name of the person this encoding belongs to | Max 50 chars, alphanumeric + _ + space |
| `source_image_path` | str | Path to the source image file | Relative to workspace root |
| `created_at` | datetime | Timestamp when encoding was generated | ISO 8601 format |

**Storage Format**:
```python
# In-memory (during runtime)
encoding = numpy.array([0.123, -0.456, ...])  # 128 floats

# On disk (encodings.pkl) - Future optimization
{
    "John_Doe": [
        encoding_vector_1,  # From image1.jpg
        encoding_vector_2,  # From image2.jpg
        encoding_vector_3   # From image3.jpg
    ],
    "Jane_Smith": [
        encoding_vector_1,
        encoding_vector_2
    ]
}
```

**Relationships**:
- **Belongs to**: One Person (many-to-one)
- **Used by**: Face recognition algorithm

**Business Rules**:
- Each encoding is exactly 128 dimensions
- Multiple encodings per person are supported (improves accuracy)
- Encodings are immutable once generated

---

## Entity 2: Person

**Purpose**: Represents an individual enrolled in the system

**Attributes**:
| Attribute | Type | Description | Constraints |
|-----------|------|-------------|-------------|
| `name` | str | Person's name (sanitized) | Max 50 chars, alphanumeric + _ + space, unique |
| `face_encodings` | list[numpy.ndarray] | List of face encoding vectors | Min 1, typically 5 |
| `enrollment_date` | datetime | Date when person was enrolled | ISO 8601 format |
| `dataset_folder` | str | Path to person's image folder | `dataset/<name>/` |
| `image_count` | int | Number of images in dataset | Min 1 |

**Storage Format**:
```python
# In-memory representation (implicit)
# Person data is distributed across:
# - known_faces["encodings"] - list of all encodings
# - known_faces["names"] - parallel list of names
# - dataset/<name>/ folder - images on disk

# Example:
known_faces = {
    "encodings": [enc1, enc2, enc3, enc4, enc5, enc6],
    "names": ["John_Doe", "John_Doe", "John_Doe", "Jane_Smith", "Jane_Smith", "Jane_Smith"]
}
```

**Relationships**:
- **Has many**: FaceEncodings (one-to-many)
- **Has many**: AttendanceRecords (one-to-many)

**Business Rules**:
- Name must be unique (one person per name)
- At least one face encoding required
- Multiple images per person recommended (5 is default)
- Name is sanitized before storage (spaces → underscores)

---

## Entity 3: AttendanceRecord

**Purpose**: Represents a single attendance entry for a person on a specific date

**Attributes**:
| Attribute | Type | Description | Constraints |
|-----------|------|-------------|-------------|
| `name` | str | Person's name | Must match enrolled person |
| `date` | str | Date of attendance | Format: YYYY-MM-DD |
| `time` | str | Time of attendance | Format: HH:MM:SS |
| `marked` | bool | Whether attendance was marked | Always True in CSV |

**Storage Format**:
```csv
# CSV file: attendance/attendance_2026-05-02.csv
Name,Date,Time
John_Doe,2026-05-02,09:15:23
Jane_Smith,2026-05-02,09:16:45
Bob_Johnson,2026-05-02,09:18:12
```

**Relationships**:
- **Belongs to**: One Person (many-to-one)
- **Belongs to**: One AttendanceSession (many-to-one)

**Business Rules**:
- One record per person per day (duplicate prevention)
- Date and time are immutable once recorded
- Records are append-only (no updates or deletes)
- CSV format for easy export and analysis

---

## Entity 4: AttendanceSession

**Purpose**: Represents all attendance records for a single day

**Attributes**:
| Attribute | Type | Description | Constraints |
|-----------|------|-------------|-------------|
| `date` | str | Session date | Format: YYYY-MM-DD |
| `marked_names` | set[str] | Set of names marked present today | Unique names only |
| `csv_file_path` | str | Path to CSV file | `attendance/attendance_YYYY-MM-DD.csv` |
| `record_count` | int | Number of attendance records | Min 0 |
| `report_generated` | bool | Whether report was generated | Set on application exit |

**Storage Format**:
```python
# In-memory representation
marked_today = {"John_Doe", "Jane_Smith", "Bob_Johnson"}

# On disk
# - CSV file: attendance/attendance_2026-05-02.csv
# - Report file: attendance/report_2026-05-02.txt
```

**Relationships**:
- **Has many**: AttendanceRecords (one-to-many)

**Business Rules**:
- One session per day
- Session starts when application starts
- Session ends when application exits (report generated)
- marked_names set is loaded from CSV at startup
- New records are added to both CSV and set

---

## Entity 5: EnrollmentRequest

**Purpose**: Represents a request to enroll a new person in the system

**Attributes**:
| Attribute | Type | Description | Constraints |
|-----------|------|-------------|-------------|
| `person_name` | str | Raw person name input | Max 50 chars |
| `sanitized_name` | str | Sanitized name (safe for file system) | Alphanumeric + _ only |
| `captured_images` | list[numpy.ndarray] | List of captured face images | Typically 5 images |
| `validation_status` | bool | Whether name passed validation | True/False |
| `enrollment_status` | str | Current status | "pending", "capturing", "saving", "complete", "failed" |
| `error_message` | str | Error message if failed | Empty if successful |

**Lifecycle**:
```
1. User presses 'E' key
2. EnrollmentRequest created with status="pending"
3. User enters name → validation_status set
4. If valid: status="capturing", capture images
5. If images captured: status="saving", save to dataset
6. If saved: status="complete", update known_faces
7. If any step fails: status="failed", error_message set
```

**Relationships**:
- **Creates**: One Person (one-to-one)
- **Creates**: Multiple FaceEncodings (one-to-many)

**Business Rules**:
- Name must pass validation before capturing images
- At least one image must be captured
- All images must be saved before updating known_faces
- Enrollment is atomic: either all steps succeed or none
- Failed enrollments don't affect existing data

---

## Entity 6: AttendanceReport

**Purpose**: Represents a generated attendance report for a specific date

**Attributes**:
| Attribute | Type | Description | Constraints |
|-----------|------|-------------|-------------|
| `date` | str | Report date | Format: YYYY-MM-DD |
| `total_attendees` | int | Total number of attendees | Min 0 |
| `records` | list[tuple] | List of (name, date, time) tuples | Sorted by time |
| `report_file_path` | str | Path to report file | `attendance/report_YYYY-MM-DD.txt` |
| `generated_at` | datetime | Timestamp when report was generated | ISO 8601 format |

**Storage Format**:
```text
# Plain text file: attendance/report_2026-05-02.txt
==================================================
ATTENDANCE REPORT
==================================================
Date: 2026-05-02
Total Attendees: 3
==================================================

ATTENDANCE LIST:
--------------------------------------------------
John_Doe                       09:15:23
Jane_Smith                     09:16:45
Bob_Johnson                    09:18:12
--------------------------------------------------
```

**Relationships**:
- **Summarizes**: One AttendanceSession (one-to-one)
- **Includes**: Multiple AttendanceRecords (one-to-many)

**Business Rules**:
- Generated when application exits (user presses 'Q')
- One report per day
- Report is read-only (no updates after generation)
- If no attendance for the day, report shows "Total Attendees: 0"

---

## Entity Relationship Diagram (ASCII)

```
+----------------+       +------------------+       +-------------------+
|    Person      |       |  FaceEncoding    |       | AttendanceRecord  |
+----------------+       +------------------+       +-------------------+
| - name         |<----->| - encoding       |       | - name            |
| - encodings[]  |  1:N  | - person_name    |       | - date            |
| - enroll_date  |       | - source_path    |       | - time            |
| - folder       |       | - created_at     |       | - marked          |
| - image_count  |       +------------------+       +-------------------+
+----------------+                                           |
       |                                                     |
       | 1:N                                                 | N:1
       |                                                     |
       v                                                     v
+-------------------+                              +--------------------+
| EnrollmentRequest |                              | AttendanceSession  |
+-------------------+                              +--------------------+
| - person_name     |                              | - date             |
| - sanitized_name  |                              | - marked_names{}   |
| - images[]        |                              | - csv_path         |
| - validation      |                              | - record_count     |
| - status          |                              | - report_generated |
| - error_message   |                              +--------------------+
+-------------------+                                       |
                                                            | 1:1
                                                            |
                                                            v
                                                   +-------------------+
                                                   | AttendanceReport  |
                                                   +-------------------+
                                                   | - date            |
                                                   | - total_attendees |
                                                   | - records[]       |
                                                   | - report_path     |
                                                   | - generated_at    |
                                                   +-------------------+
```

---

## Data Flow Between Entities

### Startup Flow
```
1. Load Person data from dataset/ folder
2. Generate FaceEncoding for each image
3. Load AttendanceSession from today's CSV
4. Populate marked_names set with existing AttendanceRecords
```

### Recognition Flow
```
1. Detect face in frame
2. Generate FaceEncoding for detected face
3. Compare against all Person.face_encodings
4. If match found:
   a. Check if Person.name in AttendanceSession.marked_names
   b. If not marked: Create AttendanceRecord
   c. Add to AttendanceSession.marked_names
```

### Enrollment Flow
```
1. Create EnrollmentRequest with user input
2. Validate EnrollmentRequest.person_name
3. Capture images → EnrollmentRequest.captured_images
4. Create new Person with sanitized name
5. Generate FaceEncodings from images
6. Save images to Person.dataset_folder
7. Add FaceEncodings to in-memory cache
```

### Shutdown Flow
```
1. Read AttendanceSession.csv_file_path
2. Create AttendanceReport with all AttendanceRecords
3. Generate plain text report
4. Save to AttendanceReport.report_file_path
```

---

## Data Persistence Strategy

| Entity | In-Memory | On-Disk | Format |
|--------|-----------|---------|--------|
| **FaceEncoding** | ✅ (runtime) | ⏳ (future: encodings.pkl) | Pickle |
| **Person** | ✅ (implicit in known_faces dict) | ✅ (dataset/<name>/ folder) | Images (JPG) |
| **AttendanceRecord** | ✅ (marked_names set) | ✅ (CSV file) | CSV |
| **AttendanceSession** | ✅ (marked_names set) | ✅ (CSV file) | CSV |
| **EnrollmentRequest** | ✅ (temporary during enrollment) | ❌ | N/A |
| **AttendanceReport** | ❌ | ✅ (report file) | Plain text |

**Key Points**:
- **FaceEncoding**: Computed at startup, cached in memory, future optimization to save/load from pkl
- **Person**: Images stored on disk, encodings in memory
- **AttendanceRecord**: Dual storage (set for fast lookup, CSV for persistence)
- **EnrollmentRequest**: Temporary, discarded after enrollment completes
- **AttendanceReport**: Generated once at shutdown, stored as plain text

---

## Viva Preparation Talking Points

**Q: What are the main entities in your system?**
> "The system has 6 main entities: Person (enrolled individuals), FaceEncoding (128-d vectors), AttendanceRecord (name, date, time), AttendanceSession (daily attendance), EnrollmentRequest (temporary during enrollment), and AttendanceReport (end-of-day summary)."

**Q: How do you store face encodings?**
> "Face encodings are 128-dimensional vectors generated by the face_recognition library. At runtime, they're stored in memory in two parallel lists: one for encodings, one for names. Each person can have multiple encodings (typically 5) for better accuracy. In the future, we could save them to encodings.pkl to avoid recomputing on startup."

**Q: How do you prevent duplicate attendance?**
> "We use an AttendanceSession entity that maintains a set of marked names. At startup, we load today's CSV and populate the set. When marking attendance, we check if the name exists in the set (O(1) lookup). If not, we write to the CSV and add to the set. This ensures one entry per person per day."

**Q: What's the relationship between Person and FaceEncoding?**
> "It's a one-to-many relationship. Each Person has multiple FaceEncodings (typically 5, one per image). This improves recognition accuracy because the system can compare against all encodings and pick the best match using argmin."

