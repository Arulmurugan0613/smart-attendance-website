# Business Logic Model
## Smart Attendance System with Face Recognition

---

## Overview

This document defines the detailed algorithms and business logic for all core operations in the Smart Attendance System. Each algorithm includes step-by-step pseudocode and implementation notes.

---

## Algorithm 1: Load Known Faces from Dataset

**Purpose**: Load all known faces from the dataset folder at startup and generate face encodings

**Inputs**:
- `dataset_dir` (str): Path to dataset directory (default: "dataset")

**Outputs**:
- `known_faces` (dict): Dictionary with keys:
  - `"encodings"` (list): Flat list of all face encoding vectors
  - `"names"` (list): Corresponding person names (parallel to encodings list)

**Pseudocode**:
```
FUNCTION load_known_faces(dataset_dir):
    known_encodings = []  # Flat list of all encodings
    known_names = []      # Parallel list of names
    
    # Check if dataset directory exists
    IF NOT exists(dataset_dir):
        LOG warning "Dataset directory not found"
        RETURN {"encodings": [], "names": []}
    
    # Scan for person subfolders
    FOR EACH subfolder IN dataset_dir:
        person_name = subfolder.name
        
        # Load all images for this person
        FOR EACH image_file IN subfolder:
            TRY:
                # Load image
                image = load_image(image_file)
                
                # Generate face encoding
                encodings = face_recognition.face_encodings(image)
                
                # Check if face detected
                IF encodings is not empty:
                    encoding = encodings[0]  # Take first face in image
                    
                    # Add to lists (CRITICAL: Multiple encodings per person)
                    known_encodings.append(encoding)
                    known_names.append(person_name)
                    
                    LOG info "Loaded encoding for {person_name} from {image_file}"
                ELSE:
                    LOG warning "No face detected in {image_file}"
            
            EXCEPT Exception as e:
                LOG error "Failed to load {image_file}: {e}"
                CONTINUE  # Skip this image, continue with others
    
    LOG info "Loaded {len(known_encodings)} face encodings for {unique_count(known_names)} people"
    
    RETURN {"encodings": known_encodings, "names": known_names}
END FUNCTION
```

**Implementation Notes**:
- **Multiple encodings per person**: Each image generates one encoding, all stored in flat lists
- **Parallel lists**: `known_encodings[i]` corresponds to `known_names[i]`
- **Error handling**: Skip images that fail to load, continue with others
- **Performance**: Encodings computed once at startup, cached in memory
- **Future optimization**: Save/load encodings.pkl to avoid recomputing on subsequent runs

**Complexity**: O(N * M) where N = number of people, M = average images per person

---

## Algorithm 2: Detect Faces in Frame

**Purpose**: Detect all faces in a video frame

**Inputs**:
- `frame` (numpy array): OpenCV video frame (BGR format)

**Outputs**:
- `face_locations` (list): List of (top, right, bottom, left) tuples for each detected face

**Pseudocode**:
```
FUNCTION detect_faces(frame):
    # CRITICAL: Resize frame for performance (0.25x scale)
    small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
    
    # Convert BGR (OpenCV) to RGB (face_recognition)
    rgb_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)
    
    # Detect face locations
    face_locations = face_recognition.face_locations(rgb_frame)
    
    # Scale face locations back to original frame size
    scaled_locations = []
    FOR EACH (top, right, bottom, left) IN face_locations:
        scaled_top = top * 4
        scaled_right = right * 4
        scaled_bottom = bottom * 4
        scaled_left = left * 4
        scaled_locations.append((scaled_top, scaled_right, scaled_bottom, scaled_left))
    
    RETURN scaled_locations
END FUNCTION
```

**Implementation Notes**:
- **Frame resizing**: Resize to 0.25x (1/4 width, 1/4 height) for 16x faster processing
- **Color conversion**: face_recognition expects RGB, OpenCV uses BGR
- **Scale back**: Multiply coordinates by 4 to match original frame size
- **Performance**: Target ≥15 FPS on standard laptop

**Complexity**: O(W * H) where W = frame width, H = frame height (after resizing)

---

## Algorithm 3: Recognize Face

**Purpose**: Recognize a detected face by comparing against all known encodings

**Inputs**:
- `face_encoding` (numpy array): 128-d face encoding vector for detected face
- `known_faces` (dict): Dictionary with "encodings" and "names" keys
- `tolerance` (float): Recognition confidence threshold (default: 0.5)

**Outputs**:
- `name` (str): Person's name if recognized
- `None`: If no match found

**Pseudocode**:
```
FUNCTION recognize_face(face_encoding, known_faces, tolerance):
    known_encodings = known_faces["encodings"]
    known_names = known_faces["names"]
    
    # Handle empty dataset
    IF known_encodings is empty:
        RETURN None
    
    # CRITICAL: Compare against ALL known encodings
    distances = face_recognition.face_distance(known_encodings, face_encoding)
    
    # CRITICAL: Use argmin to find best match
    best_match_index = argmin(distances)
    best_distance = distances[best_match_index]
    
    # Check if best match is within tolerance
    IF best_distance < tolerance:
        name = known_names[best_match_index]
        LOG debug "Recognized {name} with distance {best_distance}"
        RETURN name
    ELSE:
        LOG debug "No match found (best distance: {best_distance})"
        RETURN None
END FUNCTION
```

**Implementation Notes**:
- **Compare ALL encodings**: Don't stop at first match, compare against all
- **Use argmin**: Find the encoding with minimum distance (best match)
- **Tolerance check**: Only return name if distance < tolerance
- **Unknown faces**: Return None (silently ignored, no label displayed)
- **Distance metric**: Euclidean distance between 128-d vectors

**Complexity**: O(N) where N = total number of encodings in dataset

**Viva Talking Point**:
> "The recognition algorithm compares the detected face against ALL known encodings using Euclidean distance. We use argmin to find the best match, then check if the distance is below the tolerance threshold. This ensures we always pick the closest match, even when a person has multiple images in the dataset."

---

## Algorithm 4: Mark Attendance

**Purpose**: Mark attendance for a recognized person (with duplicate prevention)

**Inputs**:
- `name` (str): Person's name
- `attendance_dir` (str): Path to attendance directory
- `marked_today` (set): Set of names already marked today

**Outputs**:
- `success` (bool): True if marked successfully, False if already marked or error

**Pseudocode**:
```
FUNCTION mark_attendance(name, attendance_dir, marked_today):
    # CRITICAL: O(1) duplicate check using set
    IF name IN marked_today:
        LOG debug "{name} already marked today"
        RETURN False
    
    # Get today's CSV file path
    today = current_date()  # YYYY-MM-DD format
    csv_path = "{attendance_dir}/attendance_{today}.csv"
    
    # Get current time
    current_time = current_time()  # HH:MM:SS format
    
    TRY:
        # Check if CSV file exists
        IF NOT exists(csv_path):
            # Create CSV with headers
            WITH open(csv_path, 'w') as file:
                file.write("Name,Date,Time\n")
        
        # Append attendance entry
        WITH open(csv_path, 'a') as file:
            file.write("{name},{today},{current_time}\n")
        
        # Add to marked_today set (CRITICAL: Update in-memory set)
        marked_today.add(name)
        
        LOG info "Marked attendance for {name} at {current_time}"
        RETURN True
    
    EXCEPT Exception as e:
        LOG error "Failed to mark attendance for {name}: {e}"
        RETURN False
END FUNCTION
```

**Implementation Notes**:
- **O(1) duplicate check**: Use set membership test (very fast)
- **CSV auto-creation**: Create file with headers if missing
- **Append mode**: Use 'a' mode to append without reading entire file
- **In-memory update**: Add to marked_today set immediately after writing
- **Error handling**: Catch file I/O errors, log and return False
- **Fail closed**: On error, don't mark attendance (better to miss than duplicate)

**Complexity**: O(1) for duplicate check, O(1) for CSV append

**Viva Talking Point**:
> "Duplicate prevention uses a set for O(1) lookup. At startup, we load today's CSV and store all names in a set. When marking attendance, we first check if the name exists in the set. If not, we append to the CSV and add to the set. This is very efficient - even with thousands of people, the check is instant."

---

## Algorithm 5: Load Today's Attendance

**Purpose**: Load existing attendance records from today's CSV file into memory

**Inputs**:
- `attendance_dir` (str): Path to attendance directory

**Outputs**:
- `marked_today` (set): Set of names already marked present today

**Pseudocode**:
```
FUNCTION load_todays_attendance(attendance_dir):
    marked_today = set()  # Empty set
    
    # Get today's CSV file path
    today = current_date()  # YYYY-MM-DD format
    csv_path = "{attendance_dir}/attendance_{today}.csv"
    
    # Check if file exists
    IF NOT exists(csv_path):
        LOG info "No attendance file for today, starting fresh"
        RETURN marked_today  # Return empty set
    
    TRY:
        # Read CSV file
        WITH open(csv_path, 'r') as file:
            reader = csv.reader(file)
            
            # Skip header row
            next(reader)
            
            # Extract names into set
            FOR EACH row IN reader:
                IF row is not empty:
                    name = row[0]  # First column is Name
                    marked_today.add(name)
        
        LOG info "Loaded {len(marked_today)} existing attendance records for today"
    
    EXCEPT Exception as e:
        LOG error "Failed to load today's attendance: {e}"
        # Return empty set on error (fail safe - allow marking)
    
    RETURN marked_today
END FUNCTION
```

**Implementation Notes**:
- **File existence check**: Return empty set if file doesn't exist (first run of the day)
- **CSV parsing**: Use csv.reader for proper parsing (handles commas in names)
- **Skip header**: Use next(reader) to skip "Name,Date,Time" header
- **Set construction**: Add each name to set (automatic deduplication)
- **Error handling**: Return empty set on error (fail safe - allow marking)

**Complexity**: O(N) where N = number of attendance records today

---

## Algorithm 6: Validate Person Name

**Purpose**: Validate and sanitize person name for enrollment (security-critical)

**Inputs**:
- `name` (str): Raw person name input from user

**Outputs**:
- `is_valid` (bool): True if valid, False otherwise
- `sanitized_name` (str): Sanitized name (safe for file system)

**Pseudocode**:
```
FUNCTION validate_person_name(name):
    # Check if empty
    IF name is empty OR name is only whitespace:
        RETURN (False, "")
    
    # Trim whitespace
    name = name.strip()
    
    # CRITICAL: Check length (max 50 characters)
    IF length(name) > 50:
        RETURN (False, "")
    
    # CRITICAL: Validate format (alphanumeric + underscore + space only)
    # Regex: ^[a-zA-Z0-9_ ]+$
    IF NOT matches_pattern(name, "^[a-zA-Z0-9_ ]+$"):
        RETURN (False, "")
    
    # CRITICAL: Path traversal prevention
    # Check for dangerous patterns
    IF ".." IN name OR "/" IN name OR "\\" IN name:
        RETURN (False, "")
    
    # Sanitize: Replace spaces with underscores for folder name
    sanitized_name = name.replace(" ", "_")
    
    # Additional sanitization: Remove any remaining special characters
    sanitized_name = remove_special_chars(sanitized_name)
    
    LOG info "Validated name: '{name}' -> '{sanitized_name}'"
    RETURN (True, sanitized_name)
END FUNCTION
```

**Implementation Notes**:
- **Security-critical**: Prevents path traversal attacks (e.g., "../../../etc/passwd")
- **Length limit**: Max 50 characters to prevent buffer issues
- **Allowed characters**: Alphanumeric + underscore + space only
- **Space handling**: Replace spaces with underscores for folder names
- **Fail closed**: Return False for any suspicious input

**Security Requirements Met**:
- ✅ SECURITY-05: Input validation and sanitization
- ✅ SECURITY-11: Security-critical logic isolated in dedicated function

**Complexity**: O(N) where N = length of name

**Viva Talking Point**:
> "Name validation is security-critical. We check for path traversal patterns like '..' and '/' to prevent attackers from writing files outside the dataset folder. We also limit to alphanumeric characters, underscores, and spaces, with a max length of 50. This prevents injection attacks and file system issues."

---

## Algorithm 7: Capture Face Images

**Purpose**: Capture multiple face images from webcam during enrollment

**Inputs**:
- `video_capture` (cv2.VideoCapture): OpenCV video capture object
- `person_name` (str): Person's name (for display)
- `capture_count` (int): Number of images to capture (default: 5)

**Outputs**:
- `images` (list): List of captured face images (numpy arrays)

**Pseudocode**:
```
FUNCTION capture_face_images(video_capture, person_name, capture_count):
    images = []
    captured = 0
    
    LOG info "Starting image capture for {person_name}"
    
    WHILE captured < capture_count:
        # CRITICAL: Webcam stability check
        ret, frame = video_capture.read()
        IF NOT ret:
            LOG warning "Failed to read frame from webcam"
            CONTINUE  # Skip this iteration, try again
        
        # Detect faces in frame
        face_locations = face_recognition.face_locations(frame)
        
        # Check if face detected
        IF face_locations is not empty:
            # Draw bounding box for visual feedback
            FOR EACH (top, right, bottom, left) IN face_locations:
                cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)
            
            # Display instruction
            cv2.putText(frame, "Press SPACE to capture ({captured}/{capture_count})", 
                       (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            
            # Show frame
            cv2.imshow("Enrollment - {person_name}", frame)
            
            # Wait for key press
            key = cv2.waitKey(1)
            
            # If SPACE pressed, capture image
            IF key == SPACE_KEY:
                images.append(frame.copy())
                captured = captured + 1
                LOG info "Captured image {captured}/{capture_count}"
        
        ELSE:
            # No face detected
            cv2.putText(frame, "No face detected - please face the camera", 
                       (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
            cv2.imshow("Enrollment - {person_name}", frame)
            cv2.waitKey(1)
    
    # Close enrollment window
    cv2.destroyWindow("Enrollment - {person_name}")
    
    LOG info "Captured {len(images)} images for {person_name}"
    RETURN images
END FUNCTION
```

**Implementation Notes**:
- **Webcam stability**: Check `ret` before using frame (prevents crashes)
- **Visual feedback**: Draw green box when face detected, red text when not
- **User control**: User presses SPACE to capture (not automatic)
- **Progress display**: Show "Captured X/Y" counter
- **Error handling**: Continue on frame read failure (don't crash)

**Complexity**: O(N) where N = capture_count

---

## Algorithm 8: Save to Dataset

**Purpose**: Save captured images to dataset folder

**Inputs**:
- `images` (list): List of captured face images
- `person_name` (str): Person's name (sanitized)
- `dataset_dir` (str): Path to dataset directory

**Outputs**:
- `success` (bool): True if all images saved successfully

**Pseudocode**:
```
FUNCTION save_to_dataset(images, person_name, dataset_dir):
    # Create person folder path
    person_folder = "{dataset_dir}/{person_name}"
    
    TRY:
        # Create folder if doesn't exist
        IF NOT exists(person_folder):
            create_directory(person_folder)
            LOG info "Created folder: {person_folder}"
        
        # Save each image with timestamp
        FOR i, image IN enumerate(images):
            timestamp = current_timestamp()  # YYYYMMDD_HHMMSS format
            filename = "{person_folder}/image_{i}_{timestamp}.jpg"
            
            # Save image
            cv2.imwrite(filename, image)
            LOG info "Saved image: {filename}"
        
        LOG info "Saved {len(images)} images for {person_name}"
        RETURN True
    
    EXCEPT Exception as e:
        LOG error "Failed to save images for {person_name}: {e}"
        RETURN False
END FUNCTION
```

**Implementation Notes**:
- **Folder creation**: Auto-create person folder if doesn't exist
- **Timestamp filenames**: Unique filenames prevent overwriting
- **Error handling**: Catch file I/O errors, log and return False
- **Fail closed**: On error, return False (enrollment fails)

**Complexity**: O(N) where N = number of images

---

## Algorithm 9: Update Known Faces

**Purpose**: Update in-memory face encodings with newly enrolled person

**Inputs**:
- `images` (list): List of captured face images
- `person_name` (str): Person's name
- `known_faces` (dict): Dictionary with "encodings" and "names" keys

**Outputs**:
- `success` (bool): True if encodings generated and added successfully

**Pseudocode**:
```
FUNCTION update_known_faces(images, person_name, known_faces):
    new_encodings = []
    
    # Generate encodings for each image
    FOR EACH image IN images:
        TRY:
            # Generate face encoding
            encodings = face_recognition.face_encodings(image)
            
            # Check if face detected
            IF encodings is not empty:
                encoding = encodings[0]
                new_encodings.append(encoding)
            ELSE:
                LOG warning "No face detected in captured image"
        
        EXCEPT Exception as e:
            LOG error "Failed to generate encoding: {e}"
            CONTINUE
    
    # Check if any encodings generated
    IF new_encodings is empty:
        LOG error "No encodings generated for {person_name}"
        RETURN False
    
    # Add to known_faces dictionary (CRITICAL: Multiple encodings per person)
    FOR EACH encoding IN new_encodings:
        known_faces["encodings"].append(encoding)
        known_faces["names"].append(person_name)
    
    LOG info "Added {len(new_encodings)} encodings for {person_name}"
    RETURN True
END FUNCTION
```

**Implementation Notes**:
- **Multiple encodings**: Add all encodings to flat lists (not grouped by person)
- **Parallel lists**: Maintain correspondence between encodings and names
- **Immediate effect**: New person recognizable without restart
- **Error handling**: Skip images that fail encoding generation
- **Validation**: Ensure at least one encoding generated

**Complexity**: O(N) where N = number of images

---

## Algorithm 10: Generate Report

**Purpose**: Generate end-of-day attendance report in plain text format

**Inputs**:
- `attendance_dir` (str): Path to attendance directory

**Outputs**:
- `success` (bool): True if report generated successfully

**Pseudocode**:
```
FUNCTION generate_report(attendance_dir):
    # Get today's date
    today = current_date()  # YYYY-MM-DD format
    csv_path = "{attendance_dir}/attendance_{today}.csv"
    report_path = "{attendance_dir}/report_{today}.txt"
    
    # Check if CSV exists
    IF NOT exists(csv_path):
        LOG info "No attendance for today, skipping report"
        RETURN True
    
    TRY:
        # Read CSV file
        records = []
        WITH open(csv_path, 'r') as file:
            reader = csv.reader(file)
            next(reader)  # Skip header
            
            FOR EACH row IN reader:
                IF row is not empty:
                    name = row[0]
                    date = row[1]
                    time = row[2]
                    records.append((name, date, time))
        
        # Generate report content
        report_content = ""
        report_content += "=" * 50 + "\n"
        report_content += "ATTENDANCE REPORT\n"
        report_content += "=" * 50 + "\n"
        report_content += "Date: {today}\n"
        report_content += "Total Attendees: {len(records)}\n"
        report_content += "=" * 50 + "\n\n"
        
        # Add attendance list
        report_content += "ATTENDANCE LIST:\n"
        report_content += "-" * 50 + "\n"
        FOR EACH (name, date, time) IN records:
            report_content += "{name:<30} {time}\n"
        report_content += "-" * 50 + "\n"
        
        # Write report file
        WITH open(report_path, 'w') as file:
            file.write(report_content)
        
        LOG info "Generated report: {report_path}"
        RETURN True
    
    EXCEPT Exception as e:
        LOG error "Failed to generate report: {e}"
        RETURN False
END FUNCTION
```

**Implementation Notes**:
- **Plain text format**: Simple, readable, no dependencies
- **Formatted output**: Use fixed-width columns for alignment
- **Summary statistics**: Include date and total count
- **Error handling**: Catch file I/O errors, log and return False
- **Optional**: Report generation is non-critical (failure doesn't affect attendance)

**Complexity**: O(N) where N = number of attendance records

---

## Algorithm Summary

| Algorithm | Purpose | Complexity | Critical Features |
|-----------|---------|------------|-------------------|
| 1. Load Known Faces | Load dataset at startup | O(N*M) | Multiple encodings per person |
| 2. Detect Faces | Find faces in frame | O(W*H) | Frame resizing for performance |
| 3. Recognize Face | Identify person | O(N) | Compare ALL encodings, use argmin |
| 4. Mark Attendance | Record attendance | O(1) | Set-based duplicate prevention |
| 5. Load Today's Attendance | Load existing records | O(N) | CSV parsing with error handling |
| 6. Validate Person Name | Sanitize input | O(N) | Path traversal prevention |
| 7. Capture Face Images | Capture from webcam | O(N) | Webcam stability check |
| 8. Save to Dataset | Save images to disk | O(N) | Timestamp filenames |
| 9. Update Known Faces | Add new encodings | O(N) | Immediate recognition |
| 10. Generate Report | Create text report | O(N) | Plain text formatting |

---

## Viva Preparation Summary

**Key Algorithms to Explain**:
1. **Face Recognition**: "Compare against ALL encodings using argmin for best match"
2. **Duplicate Prevention**: "O(1) set lookup for efficiency"
3. **Name Validation**: "Prevent path traversal attacks with input sanitization"
4. **Performance**: "Resize frame to 0.25x for 16x faster processing"

**Complexity Analysis**:
- Most operations are O(N) or better
- Duplicate check is O(1) - very efficient
- Face recognition is O(N) but N is small (typically < 1000 encodings)

**Error Handling**:
- All file I/O operations have try/except blocks
- Webcam stability checks prevent crashes
- Fail closed on errors (better to miss than duplicate)

