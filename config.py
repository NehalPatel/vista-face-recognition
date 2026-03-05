"""
Configuration file for VISTA Face Recognition System
Contains all adjustable parameters and thresholds
"""

import os

# ============================================================================
# Directory Paths
# ============================================================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
KNOWN_FACES_DIR = os.path.join(DATA_DIR, "known_faces")
UNKNOWN_FACES_DIR = os.path.join(DATA_DIR, "unknown_faces")
EMBEDDINGS_DIR = os.path.join(DATA_DIR, "embeddings")
KNOWN_EMBEDDINGS_DIR = os.path.join(EMBEDDINGS_DIR, "known")
UNKNOWN_EMBEDDINGS_DIR = os.path.join(EMBEDDINGS_DIR, "unknown")
FACE_DB_PATH = os.path.join(DATA_DIR, "face_db.json")

FRAMES_DIR = os.path.join(BASE_DIR, "frames")
VIDEOS_DIR = os.path.join(BASE_DIR, "videos")
RESULTS_DIR = os.path.join(BASE_DIR, "results")

# ============================================================================
# Face Recognition Thresholds
# ============================================================================
# Cosine similarity threshold for known faces (higher = stricter matching)
KNOWN_FACE_THRESHOLD = 0.55

# Cosine similarity threshold for unknown faces (higher = stricter matching)
UNKNOWN_FACE_THRESHOLD = 0.60

# ============================================================================
# Video Processing Settings
# ============================================================================
# Frame extraction rate (frames per second)
FRAME_EXTRACTION_FPS = 1

# ============================================================================
# InsightFace Model Settings
# ============================================================================
# Face detection model (RetinaFace)
DETECTION_MODEL = "retinaface_r50_v1"

# Face recognition model (ArcFace)
RECOGNITION_MODEL = "arcface_r100_v1"

# Detection confidence threshold
DETECTION_CONFIDENCE = 0.5


def get_onnx_providers():
    """Return ONNX execution providers: CUDA if available, else CPU."""
    try:
        import onnxruntime as ort
        if 'CUDAExecutionProvider' in ort.get_available_providers():
            return ['CUDAExecutionProvider', 'CPUExecutionProvider']
    except Exception:
        pass
    return ['CPUExecutionProvider']

# ============================================================================
# Unknown Face Tag Settings
# ============================================================================
# Prefix for unknown face tags
UNKNOWN_TAG_PREFIX = "U"

# Number of digits in tag ID (e.g., 4 = U0001, U0002, ...)
UNKNOWN_TAG_DIGITS = 4

# ============================================================================
# Image Processing Settings
# ============================================================================
# Target size for aligned face images
FACE_IMAGE_SIZE = (112, 112)

# Image quality for saving face crops (1-100)
FACE_IMAGE_QUALITY = 95
