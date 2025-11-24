"""
Debug script to test face detection on the uploaded image
"""

import cv2
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules.face_detector import FaceDetector

# Test image path
test_image = r'C:/Users/admin/.gemini/antigravity/brain/ba392cca-eab1-4311-b1bf-34a3cfa4f09d/uploaded_image_1763978707029.jpg'

print("="*60)
print("Face Detection Debug Test")
print("="*60)

# Check if image exists
if not os.path.exists(test_image):
    print(f"✗ Image not found: {test_image}")
    sys.exit(1)

# Read image
img = cv2.imread(test_image)
if img is None:
    print(f"✗ Failed to read image")
    sys.exit(1)

print(f"✓ Image loaded: {img.shape}")
print(f"  Dimensions: {img.shape[1]}x{img.shape[0]}")
print(f"  Channels: {img.shape[2]}")

# Initialize detector
print("\nInitializing face detector...")
detector = FaceDetector(detection_confidence=0.5)

# Detect faces
print("\nDetecting faces...")
faces = detector.detect_faces(test_image)

print(f"\n{'='*60}")
print(f"Results: Detected {len(faces)} face(s)")
print(f"{'='*60}")

if len(faces) > 0:
    for i, face in enumerate(faces):
        print(f"\nFace {i+1}:")
        print(f"  Confidence: {face['confidence']:.4f}")
        print(f"  Bounding Box: {face['bbox']}")
        print(f"  Aligned Face Shape: {face['aligned_face'].shape}")
else:
    print("\n✗ No faces detected!")
    print("\nPossible issues:")
    print("  1. Detection confidence threshold too high (current: 0.5)")
    print("  2. Image resolution or quality issues")
    print("  3. Face detection model not working properly")
    print("\nTrying with lower confidence threshold (0.3)...")
    
    # Try with lower threshold
    detector2 = FaceDetector(detection_confidence=0.3)
    faces2 = detector2.detect_faces(test_image)
    print(f"  Result: Detected {len(faces2)} face(s) with threshold 0.3")
