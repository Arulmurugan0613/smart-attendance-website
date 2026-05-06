"""
Attendance Utilities Module for Smart Attendance System

This module provides functions for attendance tracking, duplicate prevention,
CSV file management, and report generation.

Author: Smart Attendance System
Date: 2026-05-02
"""

import os
import csv
import logging
from datetime import datetime
from config import (ATTENDANCE_DIR, DATE_FORMAT, TIME_FORMAT, 
                   CSV_FILENAME_PATTERN, REPORT_FILENAME_PATTERN)

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')


def ensure_attendance_dir(attendance_dir=ATTENDANCE_DIR):
    """
    Create attendance directory if it doesn't exist.
    
    Args:
        attendance_dir (str): Path to attendance directory. Default: ATTENDANCE_DIR from config.
    
    Returns:
        None
    
    Example:
        ensure_attendance_dir()
        # Creates 'attendance/' folder if it doesn't exist
    
    Notes:
        - Uses os.makedirs with exist_ok=True (no error if directory exists)
        - Called automatically by other functions when needed
    """
    try:
        os.makedirs(attendance_dir, exist_ok=True)
    except Exception as e:
        logging.error(f"Failed to create attendance directory '{attendance_dir}': {e}")


def get_todays_csv_path(attendance_dir=ATTENDANCE_DIR):
    """
    Get the file path for today's attendance CSV file.
    
    Args:
        attendance_dir (str): Path to attendance directory. Default: ATTENDANCE_DIR from config.
    
    Returns:
        str: Full path to today's CSV file (e.g., "attendance/attendance_2026-05-02.csv")
    
    Example:
        csv_path = get_todays_csv_path()
        # Returns: "attendance/attendance_2026-05-02.csv"
    
    Notes:
        - Filename format: attendance_YYYY-MM-DD.csv
        - One file per day for easy archiving
    """
    today = datetime.now().strftime(DATE_FORMAT)
    filename = CSV_FILENAME_PATTERN.format(date=today)
    return os.path.join(attendance_dir, filename)


def load_todays_attendance(attendance_dir=ATTENDANCE_DIR):
    """
    Load existing attendance records from today's CSV file into memory.
    
    This function reads today's CSV file (if it exists) and extracts all names
    into a set for O(1) duplicate checking.
    
    Args:
        attendance_dir (str): Path to attendance directory. Default: ATTENDANCE_DIR from config.
    
    Returns:
        set: Set of names already marked present today
    
    Example:
        marked_today = load_todays_attendance()
        # marked_today = {"John_Doe", "Jane_Smith", "Bob_Johnson"}
    
    Notes:
        - Returns empty set if today's CSV file doesn't exist (first run of the day)
        - Uses set for O(1) duplicate checking (very efficient)
        - Handles file read errors gracefully (returns empty set)
    """
    marked_today = set()
    csv_path = get_todays_csv_path(attendance_dir)
    
    # Check if file exists
    if not os.path.exists(csv_path):
        logging.info("No attendance file for today. Starting fresh.")
        return marked_today
    
    try:
        # Read CSV file
        with open(csv_path, 'r', encoding='utf-8') as file:
            reader = csv.reader(file)
            
            # Skip header row
            next(reader, None)
            
            # Extract names into set
            for row in reader:
                if row:  # Skip empty rows
                    name = row[0]  # First column is Name
                    marked_today.add(name)
        
        logging.info(f"Loaded {len(marked_today)} existing attendance records for today")
    
    except Exception as e:
        logging.error(f"Failed to load today's attendance: {e}")
        # Return empty set on error (fail safe - allow marking)
    
    return marked_today


def is_already_marked(name, marked_today):
    """
    Check if a person is already marked present today.
    
    This function performs an O(1) set lookup to check for duplicates.
    
    Args:
        name (str): Person's name
        marked_today (set): Set of names already marked today
    
    Returns:
        bool: True if already marked, False otherwise
    
    Example:
        if is_already_marked("John_Doe", marked_today):
            print("Already marked today")
        else:
            print("Not marked yet")
    
    Notes:
        - O(1) complexity (instant lookup, even with thousands of people)
        - Used for duplicate prevention
    """
    return name in marked_today


def mark_attendance(name, attendance_dir=ATTENDANCE_DIR, marked_today=None):
    """
    Mark attendance for a person.
    
    This function checks for duplicates, appends an entry to today's CSV file,
    and updates the in-memory set.
    
    Args:
        name (str): Person's name
        attendance_dir (str): Path to attendance directory. Default: ATTENDANCE_DIR from config.
        marked_today (set): Set of names already marked today. If None, will load from CSV.
    
    Returns:
        bool: True if attendance was marked successfully, False if already marked or error occurred
    
    Example:
        success = mark_attendance("John_Doe", marked_today=marked_today)
        if success:
            print("Attendance marked successfully")
        else:
            print("Already marked or error occurred")
    
    Notes:
        - CRITICAL: O(1) duplicate check using set
        - Creates CSV with headers if file doesn't exist
        - Appends to CSV in append mode (efficient, no full file read)
        - Updates marked_today set immediately after writing
        - Fail closed: On error, returns False (better to miss than duplicate)
    """
    # Load marked_today if not provided
    if marked_today is None:
        marked_today = load_todays_attendance(attendance_dir)
    
    # CRITICAL: O(1) duplicate check
    if is_already_marked(name, marked_today):
        logging.debug(f"'{name}' already marked today")
        return False
    
    # Ensure attendance directory exists
    ensure_attendance_dir(attendance_dir)
    
    # Get today's CSV file path
    csv_path = get_todays_csv_path(attendance_dir)
    
    # Get current date and time
    today = datetime.now().strftime(DATE_FORMAT)
    current_time = datetime.now().strftime(TIME_FORMAT)
    
    try:
        # Check if CSV file exists
        file_exists = os.path.exists(csv_path)
        
        # Open CSV file in append mode
        with open(csv_path, 'a', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            
            # Write header if file is new
            if not file_exists:
                writer.writerow(["Name", "Date", "Time"])
                logging.info(f"Created new CSV file: {csv_path}")
            
            # Write attendance entry
            writer.writerow([name, today, current_time])
        
        # CRITICAL: Update in-memory set
        marked_today.add(name)
        
        logging.info(f"Marked attendance for '{name}' at {current_time}")
        return True
    
    except Exception as e:
        logging.error(f"Failed to mark attendance for '{name}': {e}")
        return False


def generate_report(attendance_dir=ATTENDANCE_DIR):
    """
    Generate end-of-day attendance report in plain text format.
    
    This function reads today's CSV file and generates a formatted plain-text report
    with date, total count, and list of attendees with times.
    
    Args:
        attendance_dir (str): Path to attendance directory. Default: ATTENDANCE_DIR from config.
    
    Returns:
        bool: True if report generated successfully, False otherwise
    
    Example:
        success = generate_report()
        if success:
            print("Report generated successfully")
    
    Notes:
        - Report format: Plain text with fixed-width columns
        - Filename: report_YYYY-MM-DD.txt
        - If no attendance for today, report shows "Total Attendees: 0"
        - Report generation is non-critical (failure doesn't affect attendance)
    """
    # Get today's date
    today = datetime.now().strftime(DATE_FORMAT)
    csv_path = get_todays_csv_path(attendance_dir)
    report_filename = REPORT_FILENAME_PATTERN.format(date=today)
    report_path = os.path.join(attendance_dir, report_filename)
    
    # Check if CSV exists
    if not os.path.exists(csv_path):
        logging.info("No attendance for today. Skipping report generation.")
        return True
    
    try:
        # Read CSV file
        records = []
        with open(csv_path, 'r', encoding='utf-8') as file:
            reader = csv.reader(file)
            next(reader, None)  # Skip header
            
            for row in reader:
                if row:  # Skip empty rows
                    name = row[0]
                    date = row[1]
                    time = row[2]
                    records.append((name, date, time))
        
        # Generate report content
        report_lines = []
        report_lines.append("=" * 70)
        report_lines.append("ATTENDANCE REPORT".center(70))
        report_lines.append("=" * 70)
        report_lines.append(f"Date: {today}")
        report_lines.append(f"Total Attendees: {len(records)}")
        report_lines.append("=" * 70)
        report_lines.append("")
        report_lines.append("ATTENDANCE LIST:")
        report_lines.append("-" * 70)
        report_lines.append(f"{'Name':<40} {'Time':<15}")
        report_lines.append("-" * 70)
        
        # Add attendance list
        for name, date, time in records:
            report_lines.append(f"{name:<40} {time:<15}")
        
        report_lines.append("-" * 70)
        report_lines.append("")
        report_lines.append(f"Report generated at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report_lines.append("=" * 70)
        
        # Write report file
        with open(report_path, 'w', encoding='utf-8') as file:
            file.write("\n".join(report_lines))
        
        logging.info(f"Generated report: {report_path}")
        return True
    
    except Exception as e:
        logging.error(f"Failed to generate report: {e}")
        return False
