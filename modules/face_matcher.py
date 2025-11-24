"""
FaceMatcher - Compares face embeddings using cosine similarity
"""

import numpy as np
from typing import Dict, Optional, Tuple
from scipy.spatial.distance import cosine


class FaceMatcher:
    """Matches face embeddings against known and unknown faces"""
    
    def __init__(self, known_threshold: float = 0.55, unknown_threshold: float = 0.60):
        """
        Initialize FaceMatcher
        
        Args:
            known_threshold: Similarity threshold for known faces (higher = stricter)
            unknown_threshold: Similarity threshold for unknown faces (higher = stricter)
        """
        self.known_threshold = known_threshold
        self.unknown_threshold = unknown_threshold
    
    def compute_similarity(self, embedding1: np.ndarray, embedding2: np.ndarray) -> float:
        """
        Compute cosine similarity between two embeddings
        
        Args:
            embedding1: First embedding vector
            embedding2: Second embedding vector
            
        Returns:
            Cosine similarity score (0 to 1, higher = more similar)
        """
        try:
            # Cosine similarity = 1 - cosine distance
            similarity = 1 - cosine(embedding1, embedding2)
            return float(similarity)
        except Exception as e:
            print(f"✗ Error computing similarity: {e}")
            return 0.0
    
    def match_against_known(
        self, 
        query_embedding: np.ndarray, 
        known_embeddings: Dict[str, np.ndarray]
    ) -> Optional[Tuple[str, float]]:
        """
        Match query embedding against known faces
        
        Args:
            query_embedding: Embedding to match
            known_embeddings: Dictionary mapping name -> embedding
            
        Returns:
            Tuple of (name, confidence) if match found, None otherwise
        """
        if not known_embeddings:
            return None
        
        best_match = None
        best_similarity = 0.0
        
        for name, known_embedding in known_embeddings.items():
            similarity = self.compute_similarity(query_embedding, known_embedding)
            
            if similarity > best_similarity:
                best_similarity = similarity
                best_match = name
        
        # Check if best match exceeds threshold
        if best_similarity >= self.known_threshold:
            return (best_match, best_similarity)
        
        return None
    
    def match_against_unknown(
        self, 
        query_embedding: np.ndarray, 
        unknown_embeddings: Dict[str, np.ndarray]
    ) -> Optional[Tuple[str, float]]:
        """
        Match query embedding against unknown faces
        
        Args:
            query_embedding: Embedding to match
            unknown_embeddings: Dictionary mapping tag_id -> embedding
            
        Returns:
            Tuple of (tag_id, confidence) if match found, None otherwise
        """
        if not unknown_embeddings:
            return None
        
        best_match = None
        best_similarity = 0.0
        
        for tag_id, unknown_embedding in unknown_embeddings.items():
            similarity = self.compute_similarity(query_embedding, unknown_embedding)
            
            if similarity > best_similarity:
                best_similarity = similarity
                best_match = tag_id
        
        # Check if best match exceeds threshold
        if best_similarity >= self.unknown_threshold:
            return (best_match, best_similarity)
        
        return None
    
    def find_best_match(
        self,
        query_embedding: np.ndarray,
        known_embeddings: Dict[str, np.ndarray],
        unknown_embeddings: Dict[str, np.ndarray]
    ) -> Tuple[Optional[str], float, str]:
        """
        Find best match across both known and unknown faces
        
        Args:
            query_embedding: Embedding to match
            known_embeddings: Dictionary mapping name -> embedding
            unknown_embeddings: Dictionary mapping tag_id -> embedding
            
        Returns:
            Tuple of (identifier, confidence, type) where:
                - identifier: Name or tag_id of match (None if no match)
                - confidence: Similarity score
                - type: 'known', 'unknown', or 'new'
        """
        # First try to match against known faces
        known_match = self.match_against_known(query_embedding, known_embeddings)
        if known_match:
            return (known_match[0], known_match[1], 'known')
        
        # If not found in known, try unknown faces
        unknown_match = self.match_against_unknown(query_embedding, unknown_embeddings)
        if unknown_match:
            return (unknown_match[0], unknown_match[1], 'unknown')
        
        # No match found
        return (None, 0.0, 'new')
