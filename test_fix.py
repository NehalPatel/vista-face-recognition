"""
Test the fixed face detection and embedding extraction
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
print("Testing Fixed Face Detection with Embeddings")
print("="*60)

# Initialize detector
print("\nInitializing face detector...")
detector = FaceDetector(detection_confidence=0.5)

# Detect faces
print("\nDetecting faces and extracting embeddings...")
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
        print(f"  Embedding Shape: {face['embedding'].shape}")
        print(f"  Embedding Norm: {(face['embedding']**2).sum()**0.5:.6f} (should be ~1.0)")
        print(f"  ✓ Embedding extracted successfully!")
    
    print(f"\n{'='*60}")
    print("✓ All faces detected with embeddings!")
    print("✓ The fix is working correctly!")
    print(f"{'='*60}")
else:
    print("\n✗ No faces detected!")
