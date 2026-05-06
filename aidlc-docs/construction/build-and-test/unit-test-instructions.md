# Manual Testing Instructions
## Smart Attendance System with Face Recognition

---

## Overview

This document provides manual testing scenarios for the Smart Attendance System. Since this is a college project, manual testing is sufficient to verify all features work correctly.

**Testing Approach**: Manual functional testing  
**Test Duration**: ~30 minutes  
**Prerequisites**: Build complete, dependencies installed

---

## Test Environment Setup

### 1. Prepare Test Data

Create a test dataset with sample faces:

```bash
# Create dataset directory
mkdir dataset

# Create folders for test persons
mkdir dataset/Test_Person_1
mkdir dataset/Test_Person_2

# Add 3-5 face images per person
# - Use clear, well-lit photos
# - Face should be clearly visible
# - JPG format recommended
```

**Alternative**: Use live webcam enrollment (tested in Scenario 2)

---

### 2. Start Application

```bash
# Activate virtual environment
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/macOS

# Run application
python main.py
```

**Expected Output**:
```
==================================================
SMART ATTENDANCE SYSTEM - READY
==================================================
Controls:
  - Press 'Q' to quit and generate report
  - Press 'E' to enroll a new person
==================================================
```

---

## Test Scenarios

### Scenario 1: System Initialization ✅

**Purpose**: Verify system starts correctly and loads known faces

**Test Steps**:
1. Run `python main.py`
2. Observe console output

**Expected Results**:
- ✅ Webcam initializes successfully
- ✅ Known faces loaded from dataset (if any)
- ✅ Today's attendance loaded (if any)
- ✅ OpenCV window opens showing webcam feed
- ✅ No errors or crashes

**Pass Criteria**: System starts without errors, webcam feed displays

---

### Scenario 2: Live Webcam Enrollment ✅

**Purpose**: Verify new faces can be enrolled via webcam

**Test Steps**:
1. Press **'E'** key
2. Enter name: `John_Doe`
3. Face the camera
4. Press **SPACE** 5 times to capture images
5. Verify enrollment success message

**Expected Results**:
- ✅ Enrollment prompt appears
- ✅ Name validation passes
- ✅ Enrollment window opens
- ✅ Green bounding box appears when face detected
- ✅ Progress counter shows "Captured X/5"
- ✅ Images saved to `dataset/John_Doe/`
- ✅ Success message: "ENROLLMENT SUCCESSFUL"
- ✅ Person immediately recognizable (no restart needed)

**Pass Criteria**: Enrollment completes successfully, person is recognized immediately

---

### Scenario 3: Face Detection ✅

**Purpose**: Verify faces are detected in real-time

**Test Steps**:
1. Face the camera
2. Move around (left, right, closer, farther)
3. Observe bounding boxes

**Expected Results**:
- ✅ Green bounding box appears around recognized face
- ✅ Bounding box follows face movement
- ✅ Multiple faces detected if multiple people present
- ✅ No bounding box for unknown faces (silently ignored)

**Pass Criteria**: Faces are detected and tracked in real-time

---

### Scenario 4: Face Recognition ✅

**Purpose**: Verify enrolled faces are recognized correctly

**Test Steps**:
1. Face the camera (after enrolling in Scenario 2)
2. Observe name label below bounding box
3. Move around and verify recognition persists

**Expected Results**:
- ✅ Name label appears below green bounding box
- ✅ Name matches enrolled person
- ✅ Recognition persists as you move
- ✅ Recognition works from different angles

**Pass Criteria**: Enrolled person is recognized with correct name

---

### Scenario 5: Attendance Marking ✅

**Purpose**: Verify attendance is marked automatically

**Test Steps**:
1. Face the camera (recognized person)
2. Check console output for attendance log
3. Check `attendance/attendance_YYYY-MM-DD.csv`

**Expected Results**:
- ✅ Console shows: "✓ Marked attendance for 'John_Doe'"
- ✅ CSV file created: `attendance/attendance_2026-05-02.csv`
- ✅ CSV contains: `John_Doe,2026-05-02,HH:MM:SS`
- ✅ CSV has headers: `Name,Date,Time`

**Pass Criteria**: Attendance is marked automatically with correct timestamp

---

### Scenario 6: Duplicate Prevention ✅

**Purpose**: Verify attendance is only marked once per day

**Test Steps**:
1. Face the camera (already marked in Scenario 5)
2. Wait a few seconds
3. Check console output
4. Check CSV file

**Expected Results**:
- ✅ Console shows: "'John_Doe' already marked today" (debug log)
- ✅ No new entry added to CSV
- ✅ Name label still displays (recognition works)
- ✅ Only one entry per person in CSV

**Pass Criteria**: No duplicate entries created, person still recognized

---

### Scenario 7: Multiple Faces ✅

**Purpose**: Verify system handles multiple faces simultaneously

**Test Steps**:
1. Have 2-3 people face the camera
2. Observe bounding boxes and name labels
3. Check attendance CSV

**Expected Results**:
- ✅ Multiple green bounding boxes (one per recognized face)
- ✅ Name labels for each recognized person
- ✅ All recognized persons marked in CSV
- ✅ Unknown faces ignored (no bounding box)

**Pass Criteria**: All recognized faces are detected and marked

---

### Scenario 8: Unknown Face Handling ✅

**Purpose**: Verify unknown faces are silently ignored

**Test Steps**:
1. Have an unenrolled person face the camera
2. Observe video feed
3. Check console output
4. Check CSV file

**Expected Results**:
- ✅ No bounding box for unknown face
- ✅ No name label displayed
- ✅ No console log for unknown face
- ✅ No entry in CSV file
- ✅ System continues normally (no errors)

**Pass Criteria**: Unknown faces are ignored without errors

---

### Scenario 9: Name Validation (Security) ✅

**Purpose**: Verify name validation prevents path traversal attacks

**Test Steps**:
1. Press **'E'** to enroll
2. Try invalid names:
   - `../../../etc/passwd`
   - `John@Doe`
   - `A` * 51 (51 characters)
   - Empty string
3. Observe error messages

**Expected Results**:
- ✅ Path traversal rejected: "Name contains dangerous patterns"
- ✅ Special characters rejected: "Name contains invalid characters"
- ✅ Long name rejected: "Name exceeds maximum length"
- ✅ Empty name rejected: "Name is empty"
- ✅ Enrollment cancelled, no files created

**Pass Criteria**: All invalid names are rejected with clear error messages

---

### Scenario 10: Report Generation ✅

**Purpose**: Verify attendance report is generated on exit

**Test Steps**:
1. Press **'Q'** to quit
2. Check `attendance/report_YYYY-MM-DD.txt`
3. Open and review report content

**Expected Results**:
- ✅ Report file created: `attendance/report_2026-05-02.txt`
- ✅ Report contains:
  - Date
  - Total attendees count
  - List of names with times
- ✅ Report is formatted and readable
- ✅ Webcam released, windows closed

**Pass Criteria**: Report is generated with correct data

---

### Scenario 11: Webcam Error Handling ✅

**Purpose**: Verify graceful handling of webcam failures

**Test Steps**:
1. Disconnect webcam (or disable in Device Manager)
2. Run `python main.py`
3. Observe error message

**Expected Results**:
- ✅ Error message: "No webcam detected"
- ✅ Clear instructions: "Please connect a webcam and try again"
- ✅ Application exits gracefully (no crash)
- ✅ No stack trace displayed

**Pass Criteria**: Webcam failure is handled gracefully with clear error

---

### Scenario 12: Performance Test ✅

**Purpose**: Verify system runs smoothly with acceptable FPS

**Test Steps**:
1. Run application with 1-2 enrolled faces
2. Observe video feed smoothness
3. Check CPU usage (Task Manager / Activity Monitor)

**Expected Results**:
- ✅ Video feed is smooth (≥15 FPS)
- ✅ No lag or stuttering
- ✅ CPU usage reasonable (<50% on modern laptop)
- ✅ Recognition happens in real-time (<1 second delay)

**Pass Criteria**: System runs smoothly with acceptable performance

---

## Test Results Summary

| Scenario | Description | Status | Notes |
|----------|-------------|--------|-------|
| 1 | System Initialization | ⏳ | |
| 2 | Live Webcam Enrollment | ⏳ | |
| 3 | Face Detection | ⏳ | |
| 4 | Face Recognition | ⏳ | |
| 5 | Attendance Marking | ⏳ | |
| 6 | Duplicate Prevention | ⏳ | |
| 7 | Multiple Faces | ⏳ | |
| 8 | Unknown Face Handling | ⏳ | |
| 9 | Name Validation (Security) | ⏳ | |
| 10 | Report Generation | ⏳ | |
| 11 | Webcam Error Handling | ⏳ | |
| 12 | Performance Test | ⏳ | |

**Instructions**: Mark each scenario as ✅ (Pass) or ❌ (Fail) after testing

---

## Common Issues and Fixes

### Issue 1: Face Not Detected

**Symptoms**: No bounding box appears

**Fixes**:
- Improve lighting (face the light source)
- Move closer to camera
- Face the camera directly
- Remove glasses/hat if blocking face

---

### Issue 2: Face Not Recognized

**Symptoms**: Bounding box appears but no name label

**Fixes**:
- Enroll more images (5-10 recommended)
- Use clear, well-lit images
- Adjust `FACE_RECOGNITION_TOLERANCE` in config.py (try 0.6)
- Re-enroll with better quality images

---

### Issue 3: Slow Performance

**Symptoms**: Laggy video feed, low FPS

**Fixes**:
- Reduce `FRAME_RESIZE_SCALE` to 0.2 in config.py
- Close other applications
- Use better webcam
- Reduce number of enrolled faces

---

### Issue 4: CSV Not Created

**Symptoms**: No CSV file in attendance folder

**Fixes**:
- Check if face was recognized (name label appeared)
- Check console for error messages
- Verify write permissions on attendance folder
- Check if person already marked today

---

## Testing Checklist

- [ ] All 12 scenarios tested
- [ ] All scenarios passed
- [ ] No crashes or errors
- [ ] Performance is acceptable
- [ ] CSV files created correctly
- [ ] Report generated correctly
- [ ] Security validation works
- [ ] Ready for demonstration

---

## Viva Demonstration Script

**For college viva, demonstrate these key features**:

1. **Start Application**: Show system initialization
2. **Enroll Face**: Live webcam enrollment (press 'E')
3. **Recognition**: Show face detection and recognition
4. **Attendance**: Show automatic attendance marking
5. **Duplicate Prevention**: Show person already marked
6. **Report**: Quit and show generated report
7. **Explain**: Architecture, algorithms, complexity

**Time**: ~5 minutes for complete demo

---

**Testing Status**: ⏳ Ready for manual testing  
**Estimated Testing Time**: 30 minutes  
**Last Updated**: 2026-05-02
