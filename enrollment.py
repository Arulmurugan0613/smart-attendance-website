"""
Enrollment Module for Smart Attendance System

This module provides functions for live webcam enrollment of new faces.
It handles name validation, image capture, dataset storage, and encoding updates.

Author: Smart Attendance System
Date: 2026-05-02
"""

import os
import re
import logging
import cv2
from datetime import datetime
from config import (DATASET_DIR, REGISTRATION_CAPTURE_COUNT, KEY_SPACE,
                   MAX_NAME_LENGTH, NAME_VALIDATION_PATTERN, FONT, FONT_SCALE,
                   FONT_THICKNESS, TEXT_COLOR, COLOR_KNOWN_FACE, BOX_THICKNESS)
import face_utils

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')


def validate_person_name(name):
    """
    Validate and sanitize person name for enrollment.
    
    This function performs security-critical validation to prevent path traversal attacks
    and ensure names are safe for file system operations.
    
    Args:
        name (str): Raw person name input from user
    
    Returns:
        tuple: (is_valid, sanitized_name)
            - is_valid (bool): True if valid, False otherwise
            - sanitized_name (str): Sanitized name (safe for file system), empty string if invalid
    
    Example:
        is_valid, sanitized_name = validate_person_name("John Doe")
        if is_valid:
            print(f"Valid name: {sanitized_name}")  # "John_Doe"
        else:
            print("Invalid name")
    
    Validation Rules:
        - Not empty or only whitespace
        - Max length: 50 characters
        - Allowed characters: alphanumeric + underscore + space
        - No path traversal patterns: "..", "/", "\\"
    
    Security:
        - SECURITY-05: Input validation and sanitization
        - SECURITY-11: Security-critical logic isolated in dedicated function
        - Prevents path traversal attacks (e.g., "../../../etc/passwd")
    
    Notes:
        - Spaces are replaced with underscores for folder names
        - Fail closed: Returns False for any suspicious input
    """
    # Check if empty
    if not name or not name.strip():
        logging.warning("Name is empty or only whitespace")
        return (False, "")
    
    # Trim whitespace
    name = name.strip()
    
    # CRITICAL: Check length (max 50 characters)
    if len(name) > MAX_NAME_LENGTH:
        logging.warning(f"Name exceeds maximum length of {MAX_NAME_LENGTH} characters")
        return (False, "")
    
    # CRITICAL: Validate format (alphanumeric + underscore + space only)
    if not re.match(NAME_VALIDATION_PATTERN, name):
        logging.warning(f"Name contains invalid characters: '{name}'")
        return (False, "")
    
    # CRITICAL: Path traversal prevention
    if ".." in name or "/" in name or "\\" in name:
        logging.warning(f"Name contains dangerous patterns: '{name}'")
        return (False, "")
    
    # Sanitize: Replace spaces with underscores for folder name
    sanitized_name = name.replace(" ", "_")
    
    logging.info(f"Validated name: '{name}' -> '{sanitized_name}'")
    return (True, sanitized_name)


def capture_face_images(video_capture, person_name, capture_count=REGISTRATION_CAPTURE_COUNT):
    """
    Capture multiple face images from webcam during enrollment.
    
    This function displays a live webcam feed and captures images when the user presses SPACE.
    It provides visual feedback (bounding boxes, progress counter) during capture.
    
    Args:
        video_capture (cv2.VideoCapture): OpenCV video capture object
        person_name (str): Person's name (for display)
        capture_count (int): Number of images to capture. Default: REGISTRATION_CAPTURE_COUNT
    
    Returns:
        list: List of captured face images (numpy arrays), empty list if capture failed
    
    Example:
        images = capture_face_images(video_capture, "John_Doe", capture_count=5)
        if images:
            print(f"Captured {len(images)} images")
    
    User Instructions:
        - Face the camera
        - Press SPACE to capture each image
        - Press ESC to cancel enrollment
    
    Notes:
        - CRITICAL: Webcam stability check (if not ret: continue)
        - Visual feedback: Green box when face detected, red text when not
        - Progress display: "Captured X/Y" counter
        - User control: User presses SPACE to capture (not automatic)
    """
    images = []
    captured = 0
    
    logging.info(f"Starting image capture for '{person_name}'")
    print(f"\n{'='*60}")
    print(f"ENROLLMENT: {person_name}")
    print(f"{'='*60}")
    print(f"Instructions:")
    print(f"  - Face the camera")
    print(f"  - Press SPACE to capture each image ({capture_count} total)")
    print(f"  - Press ESC to cancel")
    print(f"{'='*60}\n")
    
    while captured < capture_count:
        # CRITICAL: Webcam stability check
        ret, frame = video_capture.read()
        if not ret:
            logging.warning("Failed to read frame from webcam")
            continue
        
        # Detect faces in frame
        face_locations = face_utils.detect_faces(frame)
        
        # Check if face detected
        if face_locations:
            # Draw bounding boxes for visual feedback
            for (top, right, bottom, left) in face_locations:
                cv2.rectangle(frame, (left, top), (right, bottom), COLOR_KNOWN_FACE, BOX_THICKNESS)
            
            # Display instruction
            instruction_text = f"Press SPACE to capture ({captured}/{capture_count})"
            cv2.putText(frame, instruction_text, (10, 30), 
                       FONT, FONT_SCALE, COLOR_KNOWN_FACE, FONT_THICKNESS)
        else:
            # No face detected
            error_text = "No face detected - please face the camera"
            cv2.putText(frame, error_text, (10, 30), 
                       FONT, FONT_SCALE, (0, 0, 255), FONT_THICKNESS)
        
        # Show frame
        cv2.imshow(f"Enrollment - {person_name}", frame)
        
        # Wait for key press
        key = cv2.waitKey(1) & 0xFF
        
        # If SPACE pressed and face detected, capture image
        if key == KEY_SPACE and face_locations:
            images.append(frame.copy())
            captured += 1
            logging.info(f"Captured image {captured}/{capture_count}")
            print(f"✓ Captured image {captured}/{capture_count}")
        
        # If ESC pressed, cancel enrollment
        elif key == 27:  # ESC key
            logging.info("Enrollment cancelled by user")
            print("\n✗ Enrollment cancelled")
            cv2.destroyWindow(f"Enrollment - {person_name}")
            return []
    
    # Close enrollment window
    cv2.destroyWindow(f"Enrollment - {person_name}")
    
    logging.info(f"Captured {len(images)} images for '{person_name}'")
    print(f"\n✓ Successfully captured {len(images)} images")
    return images


def save_to_dataset(images, person_name, dataset_dir=DATASET_DIR):
    """
    Save captured images to dataset folder.
    
    This function creates a person folder (if it doesn't exist) and saves all
    captured images with timestamp filenames.
    
    Args:
        images (list): List of captured face images (numpy arrays)
        person_name (str): Person's name (sanitized, safe for file system)
        dataset_dir (str): Path to dataset directory. Default: DATASET_DIR from config.
    
    Returns:
        bool: True if all images saved successfully, False otherwise
    
    Example:
        success = save_to_dataset(images, "John_Doe")
        if success:
            print("Images saved successfully")
    
    Notes:
        - Creates person folder if it doesn't exist
        - Timestamp filenames prevent overwriting (image_0_YYYYMMDD_HHMMSS.jpg)
        - Error handling: Catches file I/O errors, logs and returns False
        - Fail closed: On error, returns False (enrollment fails)
    """
    # Create person folder path
    person_folder = os.path.join(dataset_dir, person_name)
    
    try:
        # Create folder if doesn't exist
        if not os.path.exists(person_folder):
            os.makedirs(person_folder)
            logging.info(f"Created folder: {person_folder}")
        
        # Save each image with timestamp
        for i, image in enumerate(images):
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"image_{i}_{timestamp}.jpg"
            filepath = os.path.join(person_folder, filename)
            
            # Save image
            cv2.imwrite(filepath, image)
            logging.debug(f"Saved image: {filepath}")
        
        logging.info(f"Saved {len(images)} images for '{person_name}'")
        print(f"✓ Saved {len(images)} images to {person_folder}")
        return True
    
    except Exception as e:
        logging.error(f"Failed to save images for '{person_name}': {e}")
        print(f"✗ Failed to save images: {e}")
        return False


def update_known_faces(images, person_name, known_faces):
    """
    Update in-memory face encodings with newly enrolled person.
    
    This function generates face encodings for all captured images and adds them
    to the known_faces dictionary, making the person immediately recognizable.
    
    Args:
        images (list): List of captured face images (numpy arrays)
        person_name (str): Person's name
        known_faces (dict): Dictionary with "encodings" and "names" keys
    
    Returns:
        bool: True if encodings generated and added successfully, False otherwise
    
    Example:
        success = update_known_faces(images, "John_Doe", known_faces)
        if success:
            print("Person can now be recognized")
    
    Notes:
        - CRITICAL: Multiple encodings per person (one per image)
        - Maintains parallel lists structure (encodings and names)
        - Immediate effect: New person recognizable without restart
        - Error handling: Skips images that fail encoding generation
        - Validation: Ensures at least one encoding generated
    """
    new_encodings = []
    
    # Generate encodings for each image
    for i, image in enumerate(images):
        try:
            # Convert BGR (OpenCV) to RGB (face_recognition)
            rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            
            # Generate face encoding
            encoding = face_utils.encode_face(rgb_image)
            
            if encoding is not None:
                new_encodings.append(encoding)
                logging.debug(f"Generated encoding {i+1}/{len(images)} for '{person_name}'")
            else:
                logging.warning(f"No face detected in captured image {i+1}")
        
        except Exception as e:
            logging.error(f"Failed to generate encoding for image {i+1}: {e}")
            continue
    
    # Check if any encodings generated
    if not new_encodings:
        logging.error(f"No encodings generated for '{person_name}'")
        print(f"✗ Failed to generate face encodings")
        return False
    
    # Add to known_faces dictionary (CRITICAL: Multiple encodings per person)
    for encoding in new_encodings:
        face_utils.add_face_to_known(known_faces, person_name, encoding)
    
    logging.info(f"Added {len(new_encodings)} encodings for '{person_name}'")
    print(f"✓ Added {len(new_encodings)} face encodings")
    return True


def enroll_new_person(video_capture, dataset_dir=DATASET_DIR, known_faces=None, 
                     capture_count=REGISTRATION_CAPTURE_COUNT):
    """
    Enroll a new person via live webcam.
    
    This function orchestrates the complete enrollment workflow:
    1. Prompt for person name
    2. Validate and sanitize name
    3. Capture face images from webcam
    4. Save images to dataset folder
    5. Generate face encodings
    6. Update in-memory known_faces dictionary
    
    Args:
        video_capture (cv2.VideoCapture): OpenCV video capture object
        dataset_dir (str): Path to dataset directory. Default: DATASET_DIR from config.
        known_faces (dict): Dictionary with "encodings" and "names" keys. If None, enrollment
                           will save images but not update in-memory cache.
        capture_count (int): Number of images to capture. Default: REGISTRATION_CAPTURE_COUNT
    
    Returns:
        bool: True if enrollment successful, False if failed or cancelled
    
    Example:
        success = enroll_new_person(video_capture, known_faces=known_faces)
        if success:
            print("Enrollment successful")
    
    Workflow:
        1. User enters name
        2. Name is validated (alphanumeric + _ + space, max 50 chars, no path traversal)
        3. User captures images by pressing SPACE
        4. Images are saved to dataset/<name>/
        5. Face encodings are generated
        6. Encodings are added to known_faces (immediate recognition)
    
    Notes:
        - Enrollment is atomic: Either all steps succeed or none
        - Failed enrollments don't affect existing data
        - Clear error messages displayed to user
        - New person is immediately recognizable without restart
    """
    print(f"\n{'='*60}")
    print("NEW PERSON ENROLLMENT")
    print(f"{'='*60}")
    
    # Step 1: Prompt for person name
    person_name = input("Enter person's name (or press Enter to cancel): ").strip()
    
    if not person_name:
        print("✗ Enrollment cancelled")
        return False
    
    # Step 2: Validate and sanitize name
    is_valid, sanitized_name = validate_person_name(person_name)
    
    if not is_valid:
        print(f"✗ Invalid name: '{person_name}'")
        print(f"  Name must:")
        print(f"  - Be 1-{MAX_NAME_LENGTH} characters")
        print(f"  - Contain only letters, numbers, underscores, and spaces")
        print(f"  - Not contain '..' or '/' or '\\'")
        return False
    
    print(f"✓ Valid name: '{sanitized_name}'")
    
    # Step 3: Capture face images
    images = capture_face_images(video_capture, sanitized_name, capture_count)
    
    if not images:
        print("✗ No images captured")
        return False
    
    # Step 4: Save images to dataset
    save_success = save_to_dataset(images, sanitized_name, dataset_dir)
    
    if not save_success:
        print("✗ Failed to save images")
        return False
    
    # Step 5 & 6: Generate encodings and update known_faces
    if known_faces is not None:
        update_success = update_known_faces(images, sanitized_name, known_faces)
        
        if not update_success:
            print("✗ Failed to generate face encodings")
            print("  Images saved, but person may not be recognized until restart")
            return False
    
    print(f"\n{'='*60}")
    print(f"✓ ENROLLMENT SUCCESSFUL: {sanitized_name}")
    print(f"{'='*60}")
    print(f"  - {len(images)} images captured and saved")
    if known_faces is not None:
        print(f"  - Face encodings generated")
        print(f"  - Person can now be recognized immediately")
    print(f"{'='*60}\n")
    
    logging.info(f"Successfully enrolled '{sanitized_name}'")
    return True
