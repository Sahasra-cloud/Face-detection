#!/usr/bin/env python3
"""
Simple Face Detection
====================

A simple, reliable face detection script that filters out false positives
like hands and stomachs.

Author: Face Detection Project
Date: 2024
"""

import cv2
import os
import sys
import numpy as np
from datetime import datetime


def is_likely_face(x, y, w, h, img_shape):
    """
    Check if a detection is likely a real face.
    
    Args:
        x, y, w, h: Face coordinates and dimensions
        img_shape: Image dimensions (height, width, channels)
        
    Returns:
        bool: True if likely a face
    """
    img_height, img_width = img_shape[:2]
    
    # 1. Size check - faces should be reasonable size
    if w < 40 or h < 40 or w > 150 or h > 150:
        return False
    
    # 2. Aspect ratio check - faces are roughly square
    aspect_ratio = w / h
    if aspect_ratio < 0.7 or aspect_ratio > 1.4:
        return False
    
    # 3. Position check - faces are usually in upper part of image
    # Avoid detections too close to bottom (likely hands/stomach)
    if y + h > img_height * 0.8:  # Bottom 20% of image
        return False
    
    # 4. Avoid detections at very edges
    if x < 10 or y < 10 or x + w > img_width - 10:
        return False
    
    return True


def detect_faces(image_path):
    """
    Detect faces in an image with filtering.
    
    Args:
        image_path (str): Path to input image
        
    Returns:
        tuple: (image, valid_faces)
    """
    try:
        # Load cascade
        face_cascade = cv2.CascadeClassifier('haarcascade_frontalface_default.xml')
        
        # Load image
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"Image file not found: {image_path}")
        
        img = cv2.imread(image_path)
        if img is None:
            raise ValueError(f"Could not load image: {image_path}")
        
        print(f"INFO: Loaded image: {image_path}")
        print(f"INFO: Image dimensions: {img.shape[1]}x{img.shape[0]} pixels")
        
        # Convert to grayscale
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # Try different parameter combinations
        all_faces = []
        
        # Conservative detection (fewer false positives)
        faces1 = face_cascade.detectMultiScale(
            gray, scaleFactor=1.2, minNeighbors=6, minSize=(50, 50)
        )
        all_faces.extend(faces1)
        
        # Balanced detection
        faces2 = face_cascade.detectMultiScale(
            gray, scaleFactor=1.15, minNeighbors=5, minSize=(40, 40)
        )
        all_faces.extend(faces2)
        
        # More sensitive detection
        faces3 = face_cascade.detectMultiScale(
            gray, scaleFactor=1.1, minNeighbors=4, minSize=(35, 35)
        )
        all_faces.extend(faces3)
        
        print(f"INFO: Raw detections: {len(all_faces)}")
        
        # Filter out false positives
        valid_faces = []
        for (x, y, w, h) in all_faces:
            if is_likely_face(x, y, w, h, img.shape):
                valid_faces.append((x, y, w, h))
                print(f"INFO: Valid face at ({x}, {y}) size {w}x{h}")
            else:
                print(f"INFO: Filtered out false positive at ({x}, {y}) size {w}x{h}")
        
        print(f"INFO: Valid faces: {len(valid_faces)}")
        
        return img, valid_faces
        
    except Exception as e:
        print(f"ERROR: Error detecting faces: {e}")
        return None, None


def draw_faces(img, faces, color=(0, 255, 0), thickness=2):
    """
    Draw faces on image.
    
    Args:
        img: Input image
        faces: List of face detections
        color: Rectangle color
        thickness: Rectangle thickness
        
    Returns:
        Image with drawn faces
    """
    img_with_faces = img.copy()
    
    for i, (x, y, w, h) in enumerate(faces):
        # Draw rectangle
        cv2.rectangle(img_with_faces, (x, y), (x + w, y + h), color, thickness)
        
        # Add face number
        label = f"Face {i+1}"
        cv2.putText(img_with_faces, label, (x, y-10), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
    
    return img_with_faces


def main():
    """Main function."""
    print("Face Detection Project")
    print("=" * 30)
    
    # Check for available images
    image_files = [f for f in os.listdir('.') if f.lower().endswith(('.jpg', '.jpeg', '.png', '.bmp'))]
    
    if not image_files:
        print("ERROR: No image files found in current directory")
        print("Please add an image file (jpg, png, bmp) to the project folder")
        sys.exit(1)
    
    # Use the first available image
    image_path = image_files[0]
    print(f"INFO: Using image: {image_path}")
    
    # Detect faces
    img, valid_faces = detect_faces(image_path)
    
    if img is None:
        print("ERROR: Could not process image")
        sys.exit(1)
    
    # Draw and save results
    if len(valid_faces) > 0:
        img_with_faces = draw_faces(img, valid_faces)
        
        # Save result
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_path = f"detected_faces_{timestamp}.jpg"
        cv2.imwrite(output_path, img_with_faces)
        print(f"SUCCESS: Result saved to: {output_path}")
        print(f"INFO: Total faces detected: {len(valid_faces)}")
        
        # Show result
        cv2.imshow('Face Detection Result', img_with_faces)
        print("INFO: Press any key to close the window...")
        cv2.waitKey(0)
        cv2.destroyAllWindows()
    else:
        print("WARNING: No valid faces detected")
        cv2.imshow('Original Image (No Valid Faces)', img)
        cv2.waitKey(0)
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
