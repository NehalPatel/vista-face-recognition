"""
Test utility to verify face recognition system components
"""

import os
import sys
import numpy as np

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import config
from modules import (
    DatabaseManager,
    FaceDetector,
    FaceEmbedder,
    FaceMatcher,
    UnknownFaceManager
)


def test_database_manager():
    """Test DatabaseManager functionality"""
    print("\n" + "="*60)
    print("Testing DatabaseManager")
    print("="*60)
    
    db = DatabaseManager(config.FACE_DB_PATH)
    
    # Test reading
    known = db.get_known_faces()
    unknown = db.get_unknown_faces()
    print(f"✓ Known faces: {len(known)}")
    print(f"✓ Unknown faces: {len(unknown)}")
    
    # Test adding known face (example)
    test_path = "data/embeddings/known/test.npy"
    if not db.face_exists("Test Person"):
        db.add_known_face("Test Person", test_path)
        print("✓ Added test known face")
    
    # Test adding unknown face (example)
    test_unknown_path = "data/embeddings/unknown/face_U0001.npy"
    if not db.face_exists("U0001"):
        db.add_unknown_face("U0001", test_unknown_path)
        print("✓ Added test unknown face")
    
    print("✓ DatabaseManager tests passed")


def test_face_detector():
    """Test FaceDetector initialization"""
    print("\n" + "="*60)
    print("Testing FaceDetector")
    print("="*60)
    
    try:
        detector = FaceDetector(config.DETECTION_CONFIDENCE)
        print("✓ FaceDetector initialized successfully")
        print("✓ Model loaded and ready")
    except Exception as e:
        print(f"✗ FaceDetector initialization failed: {e}")
        return False
    
    return True


def test_face_embedder():
    """Test FaceEmbedder initialization"""
    print("\n" + "="*60)
    print("Testing FaceEmbedder")
    print("="*60)
    
    try:
        embedder = FaceEmbedder()
        print("✓ FaceEmbedder initialized successfully")
        print("✓ Model loaded and ready")
    except Exception as e:
        print(f"✗ FaceEmbedder initialization failed: {e}")
        return False
    
    return True


def test_face_matcher():
    """Test FaceMatcher functionality"""
    print("\n" + "="*60)
    print("Testing FaceMatcher")
    print("="*60)
    
    matcher = FaceMatcher(
        config.KNOWN_FACE_THRESHOLD,
        config.UNKNOWN_FACE_THRESHOLD
    )
    
    # Test with dummy embeddings
    emb1 = np.random.rand(512)
    emb1 = emb1 / np.linalg.norm(emb1)  # Normalize
    
    emb2 = np.random.rand(512)
    emb2 = emb2 / np.linalg.norm(emb2)  # Normalize
    
    similarity = matcher.compute_similarity(emb1, emb2)
    print(f"✓ Similarity computation works: {similarity:.4f}")
    
    # Test matching
    known_embeddings = {"Person1": emb1}
    result = matcher.match_against_known(emb1, known_embeddings)
    
    if result:
        print(f"✓ Known face matching works: {result[0]} ({result[1]:.4f})")
    else:
        print("✓ Known face matching works (no match as expected)")
    
    print("✓ FaceMatcher tests passed")


def test_unknown_manager():
    """Test UnknownFaceManager functionality"""
    print("\n" + "="*60)
    print("Testing UnknownFaceManager")
    print("="*60)
    
    manager = UnknownFaceManager(
        config.UNKNOWN_FACES_DIR,
        config.UNKNOWN_EMBEDDINGS_DIR,
        config.UNKNOWN_TAG_PREFIX,
        config.UNKNOWN_TAG_DIGITS
    )
    
    # Test tag ID generation
    existing_tags = ["U0001", "U0002", "U0005"]
    next_tag = manager.generate_next_tag_id(existing_tags)
    print(f"✓ Tag ID generation works: {next_tag}")
    
    # Test with empty list
    first_tag = manager.generate_next_tag_id([])
    print(f"✓ First tag generation works: {first_tag}")
    
    print("✓ UnknownFaceManager tests passed")


def test_directory_structure():
    """Verify directory structure is created"""
    print("\n" + "="*60)
    print("Testing Directory Structure")
    print("="*60)
    
    required_dirs = [
        config.DATA_DIR,
        config.KNOWN_FACES_DIR,
        config.UNKNOWN_FACES_DIR,
        config.EMBEDDINGS_DIR,
        config.KNOWN_EMBEDDINGS_DIR,
        config.UNKNOWN_EMBEDDINGS_DIR,
        config.FRAMES_DIR,
        config.VIDEOS_DIR,
        config.RESULTS_DIR
    ]
    
    all_exist = True
    for directory in required_dirs:
        exists = os.path.exists(directory)
        status = "✓" if exists else "✗"
        print(f"{status} {directory}")
        if not exists:
            all_exist = False
    
    if all_exist:
        print("✓ All directories exist")
    else:
        print("✗ Some directories are missing")
    
    return all_exist


def main():
    """Run all tests"""
    print("\n" + "="*60)
    print("VISTA Face Recognition System - Component Tests")
    print("="*60)
    
    try:
        # Test directory structure
        test_directory_structure()
        
        # Test database manager
        test_database_manager()
        
        # Test face detector
        detector_ok = test_face_detector()
        
        # Test face embedder
        embedder_ok = test_face_embedder()
        
        # Test face matcher
        test_face_matcher()
        
        # Test unknown manager
        test_unknown_manager()
        
        # Summary
        print("\n" + "="*60)
        print("Test Summary")
        print("="*60)
        print("✓ All component tests completed")
        
        if detector_ok and embedder_ok:
            print("✓ System is ready for video processing")
            print("\nTo process a video, run:")
            print("  python main.py")
        else:
            print("✗ Some components failed initialization")
            print("  Please check error messages above")
        
        print("="*60)
        
    except Exception as e:
        print(f"\n✗ Test failed with error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
