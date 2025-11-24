"""
DatabaseManager - Handles JSON database operations for known and unknown faces
"""

import json
import os
import threading
from typing import Dict, Optional


class DatabaseManager:
    """Manages the face_db.json file with thread-safe operations"""
    
    def __init__(self, db_path: str):
        """
        Initialize DatabaseManager
        
        Args:
            db_path: Path to face_db.json file
        """
        self.db_path = db_path
        self.lock = threading.Lock()
        self._initialize_db()
    
    def _initialize_db(self):
        """Create database file if it doesn't exist"""
        if not os.path.exists(self.db_path):
            os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
            initial_data = {
                "known_faces": {},
                "unknown_faces": {}
            }
            self._write_db(initial_data)
    
    def _read_db(self) -> Dict:
        """Read database file with thread safety"""
        with self.lock:
            with open(self.db_path, 'r') as f:
                return json.load(f)
    
    def _write_db(self, data: Dict):
        """Write database file with thread safety"""
        with self.lock:
            with open(self.db_path, 'w') as f:
                json.dump(data, f, indent=2)
    
    def get_known_faces(self) -> Dict[str, str]:
        """
        Get all known faces
        
        Returns:
            Dictionary mapping name -> embedding_path
        """
        data = self._read_db()
        return data.get("known_faces", {})
    
    def get_unknown_faces(self) -> Dict[str, str]:
        """
        Get all unknown faces
        
        Returns:
            Dictionary mapping tag_id -> embedding_path
        """
        data = self._read_db()
        return data.get("unknown_faces", {})
    
    def add_known_face(self, name: str, embedding_path: str):
        """
        Add a new known face to the database
        
        Args:
            name: Person's name
            embedding_path: Path to embedding .npy file
        """
        data = self._read_db()
        data["known_faces"][name] = embedding_path
        self._write_db(data)
    
    def add_unknown_face(self, tag_id: str, embedding_path: str):
        """
        Add a new unknown face to the database
        
        Args:
            tag_id: Unique tag ID (e.g., U0001)
            embedding_path: Path to embedding .npy file
        """
        data = self._read_db()
        data["unknown_faces"][tag_id] = embedding_path
        self._write_db(data)
    
    def replace_tag_with_name(self, tag_id: str, real_name: str) -> bool:
        """
        Replace an unknown face tag with a real name
        Moves the face from unknown_faces to known_faces
        
        Args:
            tag_id: Tag ID to replace (e.g., U0001)
            real_name: Real name to use
            
        Returns:
            True if successful, False if tag_id not found
        """
        data = self._read_db()
        
        if tag_id not in data["unknown_faces"]:
            return False
        
        # Get the embedding path
        embedding_path = data["unknown_faces"][tag_id]
        
        # Remove from unknown faces
        del data["unknown_faces"][tag_id]
        
        # Add to known faces
        data["known_faces"][real_name] = embedding_path
        
        self._write_db(data)
        return True
    
    def get_all_faces(self) -> Dict[str, str]:
        """
        Get all faces (both known and unknown)
        
        Returns:
            Dictionary mapping name/tag_id -> embedding_path
        """
        data = self._read_db()
        all_faces = {}
        all_faces.update(data.get("known_faces", {}))
        all_faces.update(data.get("unknown_faces", {}))
        return all_faces
    
    def face_exists(self, identifier: str) -> bool:
        """
        Check if a face (known or unknown) exists in database
        
        Args:
            identifier: Name or tag_id to check
            
        Returns:
            True if exists, False otherwise
        """
        data = self._read_db()
        return (identifier in data.get("known_faces", {}) or 
                identifier in data.get("unknown_faces", {}))
