"""
VISTA Face Recognition System - Core Modules
"""

from .video_processor import VideoProcessor
from .face_detector import FaceDetector
from .face_embedder import FaceEmbedder
from .face_matcher import FaceMatcher
from .unknown_manager import UnknownFaceManager
from .database_manager import DatabaseManager

__all__ = [
    'VideoProcessor',
    'FaceDetector',
    'FaceEmbedder',
    'FaceMatcher',
    'UnknownFaceManager',
    'DatabaseManager'
]
