"""
Configuration Module for Smart Attendance System

This module contains all configurable constants used throughout the application.
Modify these values to customize system behavior without changing code logic.

Author: Smart Attendance System
Date: 2026-05-02
"""

# ============================================================================
# FACE RECOGNITION SETTINGS
# ============================================================================

# Face recognition tolerance threshold (0.0 = strict, 1.0 = lenient)
# Lower values reduce false positives but may increase false negatives
# Recommended range: 0.4 - 0.6
FACE_RECOGNITION_TOLERANCE = 0.5

# ============================================================================
# DIRECTORY PATHS
# ============================================================================

# Directory containing known face images (one subfolder per person)
DATASET_DIR = "dataset"

# Directory for attendance CSV files and reports
ATTENDANCE_DIR = "attendance"

# ============================================================================
# ENROLLMENT SETTINGS
# ============================================================================

# Number of face images to capture during live webcam enrollment
# More images improve recognition accuracy
# Recommended range: 3 - 10
REGISTRATION_CAPTURE_COUNT = 5

# ============================================================================
# PERFORMANCE SETTINGS
# ============================================================================

# Frame resize scale factor for face detection (smaller = faster)
# 0.25 means resize to 1/4 width and 1/4 height (16x faster processing)
# Recommended range: 0.2 - 0.5
FRAME_RESIZE_SCALE = 0.25

# ============================================================================
# UI SETTINGS
# ============================================================================

# OpenCV window title
VIDEO_WINDOW_NAME = "Smart Attendance System"

# Bounding box colors (BGR format)
COLOR_KNOWN_FACE = (0, 255, 0)      # Green for recognized faces
COLOR_UNKNOWN_FACE = (0, 0, 255)    # Red for unknown faces (currently unused)

# Text display settings
FONT = 0  # cv2.FONT_HERSHEY_SIMPLEX
FONT_SCALE = 0.75
FONT_THICKNESS = 2
TEXT_COLOR = (0, 255, 0)  # Green

# Bounding box settings
BOX_THICKNESS = 2

# ============================================================================
# LOGGING SETTINGS
# ============================================================================

# Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
LOG_LEVEL = "INFO"

# Log format
LOG_FORMAT = "%(asctime)s - %(levelname)s - %(message)s"

# ============================================================================
# KEYBOARD CONTROLS
# ============================================================================

# Key codes for user interaction
KEY_QUIT = ord('q')         # Press 'Q' to quit application
KEY_QUIT_UPPER = ord('Q')   # Press 'Q' (uppercase) to quit
KEY_ENROLL = ord('e')       # Press 'E' to start enrollment
KEY_ENROLL_UPPER = ord('E') # Press 'E' (uppercase) to start enrollment
KEY_SPACE = 32              # Press SPACE to capture image during enrollment

# ============================================================================
# FILE FORMATS
# ============================================================================

# Date format for CSV files and reports (YYYY-MM-DD)
DATE_FORMAT = "%Y-%m-%d"

# Time format for attendance records (HH:MM:SS)
TIME_FORMAT = "%H:%M:%S"

# CSV file naming pattern
CSV_FILENAME_PATTERN = "attendance_{date}.csv"

# Report file naming pattern
REPORT_FILENAME_PATTERN = "report_{date}.txt"

# ============================================================================
# VALIDATION SETTINGS
# ============================================================================

# Maximum length for person names during enrollment
MAX_NAME_LENGTH = 50

# Allowed characters in person names (alphanumeric + underscore + space)
NAME_VALIDATION_PATTERN = r'^[a-zA-Z0-9_ ]+$'
