"""
Smart Attendance System with Face Recognition

This is the main entry point for the Smart Attendance System. It initializes the system,
runs the main webcam loop for face detection and recognition, handles user interactions,
and manages attendance marking.

Features:
- Real-time face detection and recognition
- Automatic attendance marking with duplicate prevention
- Live webcam enrollment for new faces
- Daily CSV attendance files
- End-of-day attendance reports
- Color-coded visual feedback (green boxes for known faces)

Controls:
- Press 'Q' to quit and generate report
- Press 'E' to enroll a new person

Author: Smart Attendance System
Date: 2026-05-02
"""

import sys
import logging
import cv2
from config import (VIDEO_WINDOW_NAME, KEY_QUIT, KEY_QUIT_UPPER, KEY_ENROLL, 
                   KEY_ENROLL_UPPER, COLOR_KNOWN_FACE, BOX_THICKNESS, FONT, 
                   FONT_SCALE, FONT_THICKNESS, TEXT_COLOR, LOG_LEVEL, LOG_FORMAT)
import face_utils
import attendance_utils
import enrollment

# Configure logging
logging.basicConfig(level=getattr(logging, LOG_LEVEL), format=LOG_FORMAT)


def initialize_system():
    """
    Initialize the Smart Attendance System.
    
    This function performs all startup tasks:
    1. Load known faces from dataset
    2. Load today's attendance records
    3. Setup logging
    4. Validate webcam access
    
    Returns:
        tuple: (video_capture, known_faces, marked_today)
            - video_capture (cv2.VideoCapture): OpenCV video capture object
            - known_faces (dict): Dictionary with "encodings" and "names" keys
            - marked_today (set): Set of names already marked present today
            Returns (None, None, None) if initialization fails
    
    Example:
        video_capture, known_faces, marked_today = initialize_system()
        if video_capture is None:
            print("Initialization failed")
            sys.exit(1)
    
    Notes:
        - Exits gracefully if webcam is not detected
        - Warns if dataset is empty but continues (allows enrollment)
        - Loads existing attendance to prevent duplicates
    """
    logging.info("=" * 70)
    logging.info("SMART ATTENDANCE SYSTEM - INITIALIZING")
    logging.info("=" * 70)
    
    # Step 1: Initialize webcam
    logging.info("Initializing webcam...")
    video_capture = cv2.VideoCapture(0)
    
    if not video_capture.isOpened():
        logging.error("No webcam detected. Please connect a webcam and try again.")
        print("\n" + "=" * 70)
        print("ERROR: No webcam detected")
        print("=" * 70)
        print("Please connect a webcam and try again.")
        print("=" * 70 + "\n")
        return (None, None, None)
    
    logging.info("✓ Webcam initialized successfully")
    
    # Step 2: Load known faces from dataset
    logging.info("Loading known faces from dataset...")
    known_faces = face_utils.load_known_faces()
    
    if not known_faces["encodings"]:
        logging.warning("No known faces loaded. You can enroll faces by pressing 'E'.")
        print("\n" + "=" * 70)
        print("WARNING: No known faces in dataset")
        print("=" * 70)
        print("Press 'E' during operation to enroll new faces.")
        print("=" * 70 + "\n")
    else:
        unique_people = len(set(known_faces["names"]))
        logging.info(f"✓ Loaded {len(known_faces['encodings'])} encodings for {unique_people} people")
    
    # Step 3: Load today's attendance
    logging.info("Loading today's attendance records...")
    marked_today = attendance_utils.load_todays_attendance()
    
    if marked_today:
        logging.info(f"✓ Loaded {len(marked_today)} existing attendance records")
    else:
        logging.info("✓ No existing attendance for today (starting fresh)")
    
    logging.info("=" * 70)
    logging.info("INITIALIZATION COMPLETE")
    logging.info("=" * 70)
    logging.info("Controls:")
    logging.info("  - Press 'Q' to quit and generate report")
    logging.info("  - Press 'E' to enroll a new person")
    logging.info("=" * 70)
    
    print("\n" + "=" * 70)
    print("SMART ATTENDANCE SYSTEM - READY")
    print("=" * 70)
    print("Controls:")
    print("  - Press 'Q' to quit and generate report")
    print("  - Press 'E' to enroll a new person")
    print("=" * 70 + "\n")
    
    return (video_capture, known_faces, marked_today)


def run_main_loop(video_capture, known_faces, marked_today):
    """
    Run the main video processing loop.
    
    This function captures frames from the webcam, detects faces, recognizes people,
    marks attendance, and displays the live video feed with annotations.
    
    Args:
        video_capture (cv2.VideoCapture): OpenCV video capture object
        known_faces (dict): Dictionary with "encodings" and "names" keys
        marked_today (set): Set of names already marked present today
    
    Returns:
        None
    
    Main Loop:
        1. Capture frame from webcam
        2. Detect faces in frame
        3. For each detected face:
           a. Generate face encoding
           b. Recognize face (compare against known encodings)
           c. If recognized and not marked today: Mark attendance
           d. Draw bounding box and name label
        4. Display annotated frame
        5. Check for keyboard input (Q=quit, E=enroll)
    
    Notes:
        - CRITICAL: Webcam stability check (if not ret: continue)
        - Color-coded bounding boxes: Green for known faces
        - Name labels displayed below bounding boxes
        - Attendance marked automatically on first recognition
        - Duplicate prevention: Only mark once per day
    """
    logging.info("Starting main loop...")
    
    while True:
        # CRITICAL: Webcam stability check
        ret, frame = video_capture.read()
        if not ret:
            logging.warning("Failed to read frame from webcam")
            continue
        
        # Detect faces in frame
        face_locations = face_utils.detect_faces(frame)
        
        # Process each detected face
        for (top, right, bottom, left) in face_locations:
            # Extract face region for encoding
            face_region = frame[top:bottom, left:right]
            
            # Convert BGR (OpenCV) to RGB (face_recognition)
            rgb_face = cv2.cvtColor(face_region, cv2.COLOR_BGR2RGB)
            
            # Generate face encoding
            face_encoding = face_utils.encode_face(rgb_face)
            
            if face_encoding is not None:
                # Recognize face
                name = face_utils.recognize_face(face_encoding, known_faces)
                
                if name:
                    # Known face recognized
                    # Mark attendance if not already marked today
                    if not attendance_utils.is_already_marked(name, marked_today):
                        success = attendance_utils.mark_attendance(name, marked_today=marked_today)
                        if success:
                            logging.info(f"✓ Marked attendance for '{name}'")
                    
                    # Draw green bounding box
                    cv2.rectangle(frame, (left, top), (right, bottom), COLOR_KNOWN_FACE, BOX_THICKNESS)
                    
                    # Draw name label below bounding box
                    label_y = bottom + 25
                    cv2.putText(frame, name, (left, label_y), FONT, FONT_SCALE, TEXT_COLOR, FONT_THICKNESS)
        
        # Display instructions on frame
        instructions = "Press 'Q' to quit | Press 'E' to enroll"
        cv2.putText(frame, instructions, (10, frame.shape[0] - 10), 
                   FONT, 0.5, (255, 255, 255), 1)
        
        # Show frame
        cv2.imshow(VIDEO_WINDOW_NAME, frame)
        
        # Check for keyboard input
        key = cv2.waitKey(1) & 0xFF
        
        # Quit application
        if key == KEY_QUIT or key == KEY_QUIT_UPPER:
            logging.info("Quit key pressed. Exiting...")
            break
        
        # Enroll new person
        elif key == KEY_ENROLL or key == KEY_ENROLL_UPPER:
            logging.info("Enroll key pressed. Starting enrollment...")
            enrollment.enroll_new_person(video_capture, known_faces=known_faces)
            logging.info("Returning to main loop...")


def cleanup(video_capture):
    """
    Clean up resources and generate final report.
    
    This function releases the webcam, closes all OpenCV windows, and generates
    the end-of-day attendance report.
    
    Args:
        video_capture (cv2.VideoCapture): OpenCV video capture object
    
    Returns:
        None
    
    Cleanup Tasks:
        1. Generate attendance report
        2. Release webcam
        3. Close all OpenCV windows
    
    Notes:
        - Called automatically on exit (even if error occurs)
        - Report generation is non-critical (failure doesn't prevent exit)
        - Ensures webcam is released properly
    """
    logging.info("=" * 70)
    logging.info("SHUTTING DOWN")
    logging.info("=" * 70)
    
    # Generate attendance report
    logging.info("Generating attendance report...")
    report_success = attendance_utils.generate_report()
    
    if report_success:
        logging.info("✓ Attendance report generated successfully")
    else:
        logging.warning("✗ Failed to generate attendance report")
    
    # Release webcam
    if video_capture is not None:
        video_capture.release()
        logging.info("✓ Webcam released")
    
    # Close all OpenCV windows
    cv2.destroyAllWindows()
    logging.info("✓ All windows closed")
    
    logging.info("=" * 70)
    logging.info("SHUTDOWN COMPLETE")
    logging.info("=" * 70)
    
    print("\n" + "=" * 70)
    print("SMART ATTENDANCE SYSTEM - SHUTDOWN COMPLETE")
    print("=" * 70)
    print("Thank you for using Smart Attendance System!")
    print("=" * 70 + "\n")


def main():
    """
    Main entry point for the Smart Attendance System.
    
    This function orchestrates the entire application lifecycle:
    1. Initialize system (load faces, load attendance, setup webcam)
    2. Run main loop (detect, recognize, mark attendance, display)
    3. Clean up (generate report, release resources)
    
    Returns:
        None
    
    Error Handling:
        - Global try/finally ensures cleanup always runs
        - Graceful exit on initialization failure
        - Keyboard interrupt (Ctrl+C) handled gracefully
    
    Notes:
        - Entry point: Run with `python main.py`
        - Logs all operations to console
        - Generates daily CSV files and reports
    """
    video_capture = None
    
    try:
        # Initialize system
        video_capture, known_faces, marked_today = initialize_system()
        
        # Check if initialization succeeded
        if video_capture is None:
            sys.exit(1)
        
        # Run main loop
        run_main_loop(video_capture, known_faces, marked_today)
    
    except KeyboardInterrupt:
        logging.info("\nKeyboard interrupt received. Shutting down...")
        print("\n\nShutting down...")
    
    except Exception as e:
        logging.error(f"Unexpected error: {e}", exc_info=True)
        print(f"\n\nERROR: {e}")
        print("Check logs for details.")
    
    finally:
        # Always clean up, even if error occurred
        cleanup(video_capture)


if __name__ == "__main__":
    main()
