"""
UnknownFaceManager - Manages unknown faces and generates unique tag IDs
"""

import os
import cv2
import numpy as np
from typing import Optional


class UnknownFaceManager:
    """Manages unknown faces, generates tag IDs, and stores face data"""
    
    def __init__(
        self, 
        unknown_faces_dir: str,
        unknown_embeddings_dir: str,
        tag_prefix: str = "U",
        tag_digits: int = 4
    ):
        """
        Initialize UnknownFaceManager
        
        Args:
            unknown_faces_dir: Directory to save unknown face images
            unknown_embeddings_dir: Directory to save unknown face embeddings
            tag_prefix: Prefix for tag IDs (default: "U")
            tag_digits: Number of digits in tag ID (default: 4)
        """
        self.unknown_faces_dir = unknown_faces_dir
        self.unknown_embeddings_dir = unknown_embeddings_dir
        self.tag_prefix = tag_prefix
        self.tag_digits = tag_digits
        
        # Create directories if they don't exist
        os.makedirs(self.unknown_faces_dir, exist_ok=True)
        os.makedirs(self.unknown_embeddings_dir, exist_ok=True)
    
    def generate_next_tag_id(self, existing_tags: list) -> str:
        """
        Generate the next unique tag ID
        
        Args:
            existing_tags: List of existing tag IDs
            
        Returns:
            New unique tag ID (e.g., "U0001")
        """
        if not existing_tags:
            # First tag
            return f"{self.tag_prefix}{1:0{self.tag_digits}d}"
        
        # Extract numeric parts from existing tags
        numbers = []
        for tag in existing_tags:
            if tag.startswith(self.tag_prefix):
                try:
                    num = int(tag[len(self.tag_prefix):])
                    numbers.append(num)
                except ValueError:
                    continue
        
        # Get next number
        next_num = max(numbers) + 1 if numbers else 1
        
        return f"{self.tag_prefix}{next_num:0{self.tag_digits}d}"
    
    def save_unknown_face(
        self,
        face_img: np.ndarray,
        embedding: np.ndarray,
        tag_id: str
    ) -> tuple[str, str]:
        """
        Save unknown face image and embedding
        
        Args:
            face_img: Face image as numpy array
            embedding: Face embedding vector
            tag_id: Tag ID for this face
            
        Returns:
            Tuple of (image_path, embedding_path)
        """
        try:
            # Save face image
            image_filename = f"face_{tag_id}.jpg"
            image_path = os.path.join(self.unknown_faces_dir, image_filename)
            cv2.imwrite(image_path, face_img)
            
            # Save embedding
            embedding_filename = f"face_{tag_id}.npy"
            embedding_path = os.path.join(self.unknown_embeddings_dir, embedding_filename)
            np.save(embedding_path, embedding)
            
            return (image_path, embedding_path)
            
        except Exception as e:
            print(f"✗ Error saving unknown face: {e}")
            return (None, None)
    
    def add_unknown_face(
        self,
        face_img: np.ndarray,
        embedding: np.ndarray,
        existing_unknown_faces: dict
    ) -> tuple[str, str, str]:
        """
        Add a new unknown face to the system
        
        Args:
            face_img: Face image as numpy array
            embedding: Face embedding vector
            existing_unknown_faces: Dictionary of existing unknown faces (tag_id -> embedding_path)
            
        Returns:
            Tuple of (tag_id, image_path, embedding_path)
        """
        # Generate new tag ID
        tag_id = self.generate_next_tag_id(list(existing_unknown_faces.keys()))
        
        # Save face and embedding
        image_path, embedding_path = self.save_unknown_face(face_img, embedding, tag_id)
        
        if image_path and embedding_path:
            print(f"✓ Added new unknown face: {tag_id}")
            return (tag_id, image_path, embedding_path)
        else:
            return (None, None, None)
    
    def get_unknown_face_count(self) -> int:
        """
        Get count of unknown faces stored
        
        Returns:
            Number of unknown face images
        """
        if not os.path.exists(self.unknown_faces_dir):
            return 0
        
        count = len([f for f in os.listdir(self.unknown_faces_dir) 
                     if f.lower().endswith(('.jpg', '.jpeg', '.png'))])
        return count
