# Requirements Clarification Questions

Please answer the following questions by filling in the letter choice after each `[Answer]:` tag.
If none of the options match your needs, choose the last option (Other/X) and describe your preference.

---

## Question 1
Which face recognition library should be used?

A) `face_recognition` (dlib-based, high accuracy, beginner-friendly)
B) `DeepFace` (deep learning-based, multiple model backends)
C) OpenCV's built-in LBPH (Local Binary Pattern Histogram) face recognizer (no extra library, lightweight)
D) Other (please describe after [Answer]: tag below)

[Answer]: A

---

## Question 2
How should new faces (employees/students) be enrolled into the system?

A) Place pre-captured images manually into a `dataset/` folder (one subfolder per person named after them)
B) Capture face images live via webcam during a registration step in the app
C) Both — support manual image placement AND live webcam registration
D) Other (please describe after [Answer]: tag below)

[Answer]: C

---

## Question 3
What should happen when an unknown (unrecognized) face is detected?

A) Display "Unknown" label on the video feed and do nothing else
B) Display "Unknown" label and log it to a separate unknown-faces log
C) Ignore unknown faces entirely (no label shown)
D) Other (please describe after [Answer]: tag below)

[Answer]: C

---

## Question 4
What is the target environment / operating system for this project?

A) Windows
B) macOS
C) Linux
D) Cross-platform (should work on all three)
E) Other (please describe after [Answer]: tag below)

[Answer]: A

---

## Question 5
Should the attendance CSV file be organized per day (one file per day) or as a single cumulative file?

A) One CSV file per day (e.g., `attendance_2026-05-01.csv`)
B) Single cumulative CSV file with a date column (e.g., `attendance.csv`)
C) Other (please describe after [Answer]: tag below)

[Answer]: A

---

## Question 6
Should the project include a simple way to view/report attendance records (beyond just the raw CSV)?

A) No — raw CSV is sufficient
B) Yes — print a summary to the terminal when the app closes
C) Yes — generate a simple HTML or text report file
D) Other (please describe after [Answer]: tag below)

[Answer]: C

---

## Question 7
What confidence/tolerance threshold behavior is preferred for face recognition?

A) Use the library's default threshold (simplest, beginner-friendly)
B) Make the threshold configurable via a config file or constant at the top of the script
C) Other (please describe after [Answer]: tag below)

[Answer]: B

---

## Question 8
Should the project include a `requirements.txt` for easy dependency installation?

A) Yes — include `requirements.txt` with pinned versions
B) Yes — include `requirements.txt` with unpinned versions (latest)
C) No — just document dependencies in the README
D) Other (please describe after [Answer]: tag below)

[Answer]: A

---

## Question 9 (Security Extension)
Should security extension rules be enforced for this project?

A) Yes — enforce all SECURITY rules as blocking constraints (recommended for production-grade applications)
B) No — skip all SECURITY rules (suitable for PoCs, prototypes, and experimental projects)
X) Other (please describe after [Answer]: tag below)

[Answer]: A

---

## Question 10 (Property-Based Testing Extension)
Should property-based testing (PBT) rules be enforced for this project?

A) Yes — enforce all PBT rules as blocking constraints (recommended for projects with business logic, data transformations, serialization, or stateful components)
B) Partial — enforce PBT rules only for pure functions and serialization round-trips
C) No — skip all PBT rules (suitable for simple CRUD applications, UI-only projects, or thin integration layers with no significant business logic)
X) Other (please describe after [Answer]: tag below)

[Answer]: A
