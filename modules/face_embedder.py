"""
FaceEmbedder - Generates face embeddings using ArcFace
"""

import cv2
import numpy as np
from insightface.app import FaceAnalysis
from typing import Optional
import os


class FaceEmbedder:
    """Generates normalized face embeddings using InsightFace ArcFace"""
    
    def __init__(self):
        """Initialize FaceEmbedder"""
        self.app = None
        self._initialize_model()
    
    def _initialize_model(self):
        """Initialize InsightFace model for embedding generation"""
        try:
            print("Initializing face embedding model...")
            self.app = FaceAnalysis(
                name='buffalo_l',  # Using buffalo_l model which includes ArcFace
                providers=['CPUExecutionProvider']  # Use CPU (change to CUDAExecutionProvider for GPU)
            )
            self.app.prepare(ctx_id=0, det_size=(640, 640))
            print("✓ Face embedding model initialized")
        except Exception as e:
            print(f"✗ Error initializing face embedding model: {e}")
            raise
    
    def generate_embedding(self, face_img: np.ndarray) -> Optional[np.ndarray]:
        """
        Generate normalized 512-D embedding from face image
        
        Args:
            face_img: Face image as numpy array (BGR format)
            
        Returns:
            Normalized 512-D embedding vector, or None if failed
        """
        try:
            # Detect face in the cropped image
            faces = self.app.get(face_img)
            
            if len(faces) == 0:
                print("✗ No face detected in the provided image")
                return None
            
            # Get embedding from the first (and should be only) face
            face = faces[0]
            embedding = face.normed_embedding
            
            # Ensure embedding is normalized (L2 norm = 1)
            embedding = embedding / np.linalg.norm(embedding)
            
            return embedding
            
        except Exception as e:
            print(f"✗ Error generating embedding: {e}")
            return None
    
    def generate_embedding_from_path(self, image_path: str) -> Optional[np.ndarray]:
        """
        Generate embedding from image file path
        
        Args:
            image_path: Path to face image file
            
        Returns:
            Normalized 512-D embedding vector, or None if failed
        """
        try:
            # Read image
            img = cv2.imread(image_path)
            if img is None:
                print(f"✗ Error reading image: {image_path}")
                return None
            
            return self.generate_embedding(img)
            
        except Exception as e:
            print(f"✗ Error generating embedding from {image_path}: {e}")
            return None
    
    def save_embedding(self, embedding: np.ndarray, output_path: str) -> bool:
        """
        Save embedding to .npy file
        
        Args:
            embedding: Embedding vector
            output_path: Path to save the .npy file
            
        Returns:
            True if successful, False otherwise
        """
        try:
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            np.save(output_path, embedding)
            return True
        except Exception as e:
            print(f"✗ Error saving embedding: {e}")
            return False
    
    def load_embedding(self, embedding_path: str) -> Optional[np.ndarray]:
        """
        Load embedding from .npy file
        
        Args:
            embedding_path: Path to .npy file
            
        Returns:
            Embedding vector, or None if failed
        """
        try:
            if not os.path.exists(embedding_path):
                print(f"✗ Embedding file not found: {embedding_path}")
                return None
            
            embedding = np.load(embedding_path)
            return embedding
            
        except Exception as e:
            print(f"✗ Error loading embedding: {e}")
            return None
    
    def process_known_faces(self, known_faces_dir: str, embeddings_dir: str) -> dict:
        """
        Process all known face images and generate embeddings
        
        Args:
            known_faces_dir: Directory containing known face images
            embeddings_dir: Directory to save embeddings
            
        Returns:
            Dictionary mapping name -> embedding_path
        """
        known_faces = {}
        
        if not os.path.exists(known_faces_dir):
            print(f"✗ Known faces directory not found: {known_faces_dir}")
            return known_faces
        
        # Process each image in known_faces directory
        for filename in os.listdir(known_faces_dir):
            if filename.lower().endswith(('.jpg', '.jpeg', '.png')):
                image_path = os.path.join(known_faces_dir, filename)
                
                # Extract name from filename (remove extension)
                name = os.path.splitext(filename)[0].replace('_', ' ').title()
                
                # Generate embedding
                embedding = self.generate_embedding_from_path(image_path)
                if embedding is not None:
                    # Save embedding
                    embedding_filename = f"{os.path.splitext(filename)[0]}.npy"
                    embedding_path = os.path.join(embeddings_dir, embedding_filename)
                    
                    if self.save_embedding(embedding, embedding_path):
                        known_faces[name] = embedding_path
                        print(f"✓ Processed known face: {name}")
        
        return known_faces
