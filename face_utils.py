"""
Face Utilities Module for Smart Attendance System

This module provides functions for face detection, recognition, and encoding.
It handles loading known faces from the dataset, detecting faces in video frames,
and recognizing individuals by comparing face encodings.

Author: Smart Attendance System
Date: 2026-05-02
"""

import os
import logging
import cv2
import face_recognition
import numpy as np
from config import DATASET_DIR, FACE_RECOGNITION_TOLERANCE, FRAME_RESIZE_SCALE

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')


def load_known_faces(dataset_dir=DATASET_DIR):
    """
    Load all known faces from the dataset directory and generate face encodings.
    
    This function scans the dataset directory for person subfolders, loads all images
    from each subfolder, generates face encodings, and returns them in a dictionary.
    Multiple images per person are supported for improved recognition accuracy.
    
    Args:
        dataset_dir (str): Path to the dataset directory containing person subfolders.
                          Default: DATASET_DIR from config.
    
    Returns:
        dict: Dictionary with two keys:
            - "encodings" (list): Flat list of all face encoding vectors (128-d numpy arrays)
            - "names" (list): Parallel list of person names corresponding to each encoding
    
    Example:
        known_faces = load_known_faces()
        # known_faces = {
        #     "encodings": [enc1, enc2, enc3, enc4],
        #     "names": ["John_Doe", "John_Doe", "Jane_Smith", "Jane_Smith"]
        # }
    
    Notes:
        - Each person can have multiple encodings (one per image)
        - Encodings and names are stored in parallel lists for efficient comparison
        - Images that fail to load or have no detectable faces are skipped with warnings
    """
    known_encodings = []
    known_names = []
    
    # Check if dataset directory exists
    if not os.path.exists(dataset_dir):
        logging.warning(f"Dataset directory '{dataset_dir}' not found. Starting with empty dataset.")
        return {"encodings": known_encodings, "names": known_names}
    
    # Get list of person subfolders
    person_folders = [f for f in os.listdir(dataset_dir) 
                     if os.path.isdir(os.path.join(dataset_dir, f))]
    
    if not person_folders:
        logging.warning(f"No person folders found in '{dataset_dir}'. Please add face images.")
        return {"encodings": known_encodings, "names": known_names}
    
    logging.info(f"Loading known faces from '{dataset_dir}'...")
    
    # Scan each person's folder
    for person_name in person_folders:
        person_path = os.path.join(dataset_dir, person_name)
        
        # Get all image files in person's folder
        image_files = [f for f in os.listdir(person_path) 
                      if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
        
        if not image_files:
            logging.warning(f"No images found for '{person_name}'")
            continue
        
        # Load each image and generate encoding
        for image_file in image_files:
            image_path = os.path.join(person_path, image_file)
            
            try:
                # Load image
                image = face_recognition.load_image_file(image_path)
                
                # Generate face encodings (may return multiple if multiple faces in image)
                encodings = face_recognition.face_encodings(image)
                
                if encodings:
                    # Take first face encoding (assume one face per image)
                    encoding = encodings[0]
                    
                    # CRITICAL: Add to parallel lists (multiple encodings per person)
                    known_encodings.append(encoding)
                    known_names.append(person_name)
                    
                    logging.debug(f"Loaded encoding for '{person_name}' from '{image_file}'")
                else:
                    logging.warning(f"No face detected in '{image_path}'")
            
            except Exception as e:
                logging.error(f"Failed to load '{image_path}': {e}")
                continue
    
    # Count unique people
    unique_people = len(set(known_names))
    logging.info(f"Loaded {len(known_encodings)} face encodings for {unique_people} people")
    
    return {"encodings": known_encodings, "names": known_names}


def detect_faces(frame):
    """
    Detect all faces in a video frame.
    
    This function resizes the frame for performance, detects face locations,
    and scales the coordinates back to the original frame size.
    
    Args:
        frame (numpy.ndarray): OpenCV video frame (BGR format)
    
    Returns:
        list: List of face locations as (top, right, bottom, left) tuples.
              Coordinates are in the original frame's coordinate system.
    
    Example:
        face_locations = detect_faces(frame)
        # face_locations = [(50, 200, 150, 100), (300, 450, 400, 350)]
    
    Notes:
        - Frame is resized to FRAME_RESIZE_SCALE (default 0.25x) for faster processing
        - Coordinates are scaled back to original frame size for drawing
        - Uses face_recognition library's HOG-based face detection
    """
    # CRITICAL: Resize frame for performance (0.25x = 16x faster)
    small_frame = cv2.resize(frame, (0, 0), fx=FRAME_RESIZE_SCALE, fy=FRAME_RESIZE_SCALE)
    
    # Convert BGR (OpenCV) to RGB (face_recognition)
    rgb_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)
    
    # Detect face locations
    face_locations = face_recognition.face_locations(rgb_frame)
    
    # Scale face locations back to original frame size
    scale_factor = int(1 / FRAME_RESIZE_SCALE)
    scaled_locations = []
    
    for (top, right, bottom, left) in face_locations:
        scaled_top = top * scale_factor
        scaled_right = right * scale_factor
        scaled_bottom = bottom * scale_factor
        scaled_left = left * scale_factor
        scaled_locations.append((scaled_top, scaled_right, scaled_bottom, scaled_left))
    
    return scaled_locations


def recognize_face(face_encoding, known_faces, tolerance=FACE_RECOGNITION_TOLERANCE):
    """
    Recognize a detected face by comparing against all known encodings.
    
    This function compares the detected face encoding against ALL known encodings
    and returns the name of the best match if within the tolerance threshold.
    
    Args:
        face_encoding (numpy.ndarray): 128-d face encoding vector for detected face
        known_faces (dict): Dictionary with "encodings" and "names" keys
        tolerance (float): Recognition confidence threshold (default: FACE_RECOGNITION_TOLERANCE)
                          Lower values = stricter matching
    
    Returns:
        str or None: Person's name if recognized, None if no match found
    
    Example:
        name = recognize_face(face_encoding, known_faces, tolerance=0.5)
        if name:
            print(f"Recognized: {name}")
        else:
            print("Unknown face")
    
    Notes:
        - CRITICAL: Compares against ALL known encodings (not just first per person)
        - Uses argmin to find the encoding with minimum distance (best match)
        - Returns None for unknown faces (distance >= tolerance)
        - Distance metric is Euclidean distance between 128-d vectors
    """
    known_encodings = known_faces["encodings"]
    known_names = known_faces["names"]
    
    # Handle empty dataset
    if not known_encodings:
        return None
    
    # CRITICAL: Compare against ALL known encodings
    distances = face_recognition.face_distance(known_encodings, face_encoding)
    
    # CRITICAL: Use argmin to find best match
    best_match_index = np.argmin(distances)
    best_distance = distances[best_match_index]
    
    # Check if best match is within tolerance
    if best_distance < tolerance:
        name = known_names[best_match_index]
        logging.debug(f"Recognized '{name}' with distance {best_distance:.4f}")
        return name
    else:
        logging.debug(f"No match found (best distance: {best_distance:.4f})")
        return None


def encode_face(face_image):
    """
    Generate face encoding from an image.
    
    This function generates a 128-dimensional face encoding vector for a single face image.
    
    Args:
        face_image (numpy.ndarray): OpenCV image (BGR or RGB format)
    
    Returns:
        numpy.ndarray or None: 128-d face encoding vector if face detected, None otherwise
    
    Example:
        encoding = encode_face(image)
        if encoding is not None:
            print("Face encoding generated successfully")
    
    Notes:
        - Returns None if no face is detected in the image
        - If multiple faces are detected, only the first encoding is returned
    """
    try:
        # Generate face encodings
        encodings = face_recognition.face_encodings(face_image)
        
        if encodings:
            return encodings[0]  # Return first encoding
        else:
            return None
    
    except Exception as e:
        logging.error(f"Failed to generate face encoding: {e}")
        return None


def add_face_to_known(known_faces, name, encoding):
    """
    Add a new face encoding to the known faces dictionary.
    
    This function appends a new encoding and name to the in-memory cache.
    Used after enrollment to make newly enrolled persons immediately recognizable.
    
    Args:
        known_faces (dict): Dictionary with "encodings" and "names" keys
        name (str): Person's name
        encoding (numpy.ndarray): 128-d face encoding vector
    
    Returns:
        None
    
    Example:
        add_face_to_known(known_faces, "John_Doe", encoding)
        # Now "John_Doe" can be recognized immediately
    
    Notes:
        - Modifies known_faces dictionary in-place
        - Maintains parallel lists structure (encodings and names)
        - No restart required - changes take effect immediately
    """
    known_faces["encodings"].append(encoding)
    known_faces["names"].append(name)
    logging.info(f"Added face encoding for '{name}' to known faces")
