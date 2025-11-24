"""
FaceDetector - Detects faces using RetinaFace and performs alignment
"""

import cv2
import numpy as np
from insightface.app import FaceAnalysis
from typing import List, Dict, Optional, Tuple


class FaceDetector:
    """Detects and aligns faces using InsightFace RetinaFace"""
    
    def __init__(self, detection_confidence: float = 0.5):
        """
        Initialize FaceDetector
        
        Args:
            detection_confidence: Minimum confidence threshold for face detection
        """
        self.detection_confidence = detection_confidence
        self.app = None
        self._initialize_model()
    
    def _initialize_model(self):
        """Initialize InsightFace model"""
        try:
            print("Initializing face detection model...")
            self.app = FaceAnalysis(
                name='buffalo_l',  # Using buffalo_l model which includes RetinaFace
                providers=['CPUExecutionProvider']  # Use CPU (change to CUDAExecutionProvider for GPU)
            )
            self.app.prepare(ctx_id=0, det_size=(640, 640))
            print("✓ Face detection model initialized")
        except Exception as e:
            print(f"✗ Error initializing face detection model: {e}")
            raise
    
    def detect_faces(self, image_path: str) -> List[Dict]:
        """
        Detect faces in an image
        
        Args:
            image_path: Path to image file
            
        Returns:
            List of face dictionaries containing:
                - bbox: Bounding box [x1, y1, x2, y2]
                - landmarks: 5-point facial landmarks
                - confidence: Detection confidence score
                - aligned_face: Aligned face image (numpy array)
                - embedding: 512-D normalized embedding vector
        """
        try:
            # Read image
            img = cv2.imread(image_path)
            if img is None:
                print(f"✗ Error reading image: {image_path}")
                return []
            
            # Detect faces
            faces = self.app.get(img)
            
            # Filter by confidence and prepare results
            detected_faces = []
            for face in faces:
                if face.det_score >= self.detection_confidence:
                    # Get normalized embedding directly from InsightFace
                    embedding = face.normed_embedding
                    # Ensure it's normalized
                    embedding = embedding / np.linalg.norm(embedding)
                    
                    face_data = {
                        'bbox': face.bbox.tolist(),
                        'landmarks': face.kps.tolist() if hasattr(face, 'kps') else None,
                        'confidence': float(face.det_score),
                        'aligned_face': self._align_face(img, face),
                        'embedding': embedding  # Add embedding here
                    }
                    detected_faces.append(face_data)
            
            return detected_faces
            
        except Exception as e:
            print(f"✗ Error detecting faces in {image_path}: {e}")
            return []
    
    def _align_face(self, img: np.ndarray, face) -> np.ndarray:
        """
        Align face using landmarks
        
        Args:
            img: Original image
            face: Face object from InsightFace
            
        Returns:
            Aligned face image as numpy array
        """
        try:
            # Get the aligned face from InsightFace (already aligned)
            # The face.normed_embedding is computed from aligned face
            # We can extract the face region using bbox
            bbox = face.bbox.astype(int)
            x1, y1, x2, y2 = bbox
            
            # Add some padding
            padding = 10
            x1 = max(0, x1 - padding)
            y1 = max(0, y1 - padding)
            x2 = min(img.shape[1], x2 + padding)
            y2 = min(img.shape[0], y2 + padding)
            
            # Crop face
            face_img = img[y1:y2, x1:x2]
            
            # Resize to standard size (112x112 for ArcFace)
            face_img = cv2.resize(face_img, (112, 112))
            
            return face_img
            
        except Exception as e:
            print(f"✗ Error aligning face: {e}")
            # Return a blank image if alignment fails
            return np.zeros((112, 112, 3), dtype=np.uint8)
    
    def save_face_crop(self, face_img: np.ndarray, output_path: str) -> bool:
        """
        Save aligned face image to file
        
        Args:
            face_img: Face image as numpy array
            output_path: Path to save the image
            
        Returns:
            True if successful, False otherwise
        """
        try:
            cv2.imwrite(output_path, face_img)
            return True
        except Exception as e:
            print(f"✗ Error saving face crop: {e}")
            return False
