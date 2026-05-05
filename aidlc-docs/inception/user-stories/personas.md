# User Personas
## Smart Attendance System with Face Recognition

---

## Persona 1: System Administrator (Admin)

**Name**: Alex Kumar  
**Role**: System Administrator / IT Staff  
**Primary Goal**: Manage the face recognition database and ensure accurate attendance tracking

### Goals
- Enroll new users (students/employees) into the system efficiently
- Maintain the face recognition dataset with high-quality images
- Verify that the system recognizes enrolled users correctly
- Troubleshoot recognition issues when they occur

### Motivations
- Reduce manual attendance tracking workload
- Ensure system reliability and accuracy
- Minimize enrollment errors and duplicate entries
- Maintain organized face dataset for easy management

### Key Characteristics
- Technical proficiency: Medium to High
- Frequency of use: Daily during enrollment periods, occasional maintenance
- Primary interactions: Face enrollment (manual + live webcam), dataset management
- Pain points: Poor quality images, duplicate enrollments, unrecognized faces

---

## Persona 2: Attendance System (Automated System)

**Name**: Attendance System  
**Role**: Automated Face Recognition Engine  
**Primary Goal**: Detect and recognize faces in real-time, mark attendance automatically

### Goals
- Continuously monitor webcam feed for faces
- Accurately match detected faces against the known dataset
- Mark attendance for recognized individuals automatically
- Prevent duplicate attendance entries for the same person on the same day

### Motivations
- Provide seamless, hands-free attendance tracking
- Maintain high recognition accuracy
- Operate reliably without manual intervention
- Handle multiple faces in a single frame

### Key Characteristics
- Technical proficiency: N/A (automated system)
- Frequency of use: Continuous during attendance sessions
- Primary interactions: Face detection, recognition, CSV logging
- Pain points: Low-quality webcam input, poor lighting, similar-looking faces

---

## Persona 3: Attendance Viewer (User/Manager)

**Name**: Priya Sharma  
**Role**: Manager / HR / Teacher  
**Primary Goal**: View and analyze attendance records for reporting and decision-making

### Goals
- Access daily attendance records quickly
- Export attendance data in a usable format (CSV)
- Generate attendance reports for analysis
- Verify attendance accuracy and completeness

### Motivations
- Track attendance trends over time
- Identify attendance issues or patterns
- Generate reports for management or academic purposes
- Ensure attendance data integrity

### Key Characteristics
- Technical proficiency: Low to Medium
- Frequency of use: Daily or weekly for reporting
- Primary interactions: View CSV files, read generated reports
- Pain points: Difficult-to-read data formats, missing entries, unclear reports

---

## Persona Summary

| Persona | Role | Primary Interaction | Key Need |
|---------|------|---------------------|----------|
| **Alex Kumar** | System Administrator | Face enrollment, dataset management | Efficient enrollment, accurate recognition |
| **Attendance System** | Automated Engine | Real-time face detection & recognition | Reliable automation, duplicate prevention |
| **Priya Sharma** | Attendance Viewer | Report viewing, data export | Clear reports, easy data access |

---

## Persona-to-Story Mapping

- **Admin (Alex)**: Enrollment stories, dataset management, system configuration
- **System (Automated)**: Recognition stories, attendance marking, duplicate prevention
- **Viewer (Priya)**: Reporting stories, data export, attendance verification
