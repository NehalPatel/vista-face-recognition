"""
VISTA Face Recognition - Web Interface
Flask-based web application for processing videos and viewing results
"""

from flask import Flask, render_template, request, jsonify, send_from_directory, url_for
import os
import json
import cv2
import numpy as np
from datetime import datetime
import threading

# Import the main VISTA system
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import config
from modules import (
    VideoProcessor,
    FaceDetector,
    FaceEmbedder,
    FaceMatcher,
    UnknownFaceManager,
    DatabaseManager
)
from modules.video_cache import VideoCache

app = Flask(__name__)
app.config['SECRET_KEY'] = 'vista-face-recognition-2025'
app.config['MAX_CONTENT_LENGTH'] = 500 * 1024 * 1024  # 500MB max file size

# Video cache file
VIDEO_CACHE_FILE = os.path.join(config.DATA_DIR, 'video_cache.json')

# Global processing status
processing_status = {
    'is_processing': False,
    'current_frame': 0,
    'total_frames': 0,
    'status_message': 'Ready',
    'results': None
}


class VISTAWebProcessor:
    """Web-based VISTA Face Recognition Processor"""
    
    def __init__(self):
        """Initialize all components"""
        self.db_manager = DatabaseManager(config.FACE_DB_PATH)
        self.video_processor = VideoProcessor(
            config.VIDEOS_DIR, 
            config.FRAMES_DIR, 
            config.FRAME_EXTRACTION_FPS
        )
        self.face_detector = FaceDetector(config.DETECTION_CONFIDENCE)
        self.face_embedder = FaceEmbedder()
        self.face_matcher = FaceMatcher(
            config.KNOWN_FACE_THRESHOLD,
            config.UNKNOWN_FACE_THRESHOLD
        )
        self.unknown_manager = UnknownFaceManager(
            config.UNKNOWN_FACES_DIR,
            config.UNKNOWN_EMBEDDINGS_DIR,
            config.UNKNOWN_TAG_PREFIX,
            config.UNKNOWN_TAG_DIGITS
        )
        
        # Initialize video cache
        self.video_cache = VideoCache(VIDEO_CACHE_FILE)
        
        # Create directories
        self._create_directories()
    
    def _create_directories(self):
        """Create all necessary directories"""
        directories = [
            config.DATA_DIR,
            config.KNOWN_FACES_DIR,
            config.UNKNOWN_FACES_DIR,
            config.EMBEDDINGS_DIR,
            config.KNOWN_EMBEDDINGS_DIR,
            config.UNKNOWN_EMBEDDINGS_DIR,
            config.FRAMES_DIR,
            config.VIDEOS_DIR,
            config.RESULTS_DIR,
            os.path.join(app.root_path, 'static', 'annotated_frames')
        ]
        
        for directory in directories:
            os.makedirs(directory, exist_ok=True)
    
    def process_video(self, youtube_url, force_reprocess=False):
        """Process video and generate annotated frames"""
        global processing_status
        
        try:
            processing_status['is_processing'] = True
            
            # Check cache first (unless force reprocess)
            if not force_reprocess and self.video_cache.is_cached(youtube_url):
                processing_status['status_message'] = 'Loading from cache...'
                cached_data = self.video_cache.get_cached_results(youtube_url)
                
                if cached_data:
                    processing_status['status_message'] = 'Loaded from cache!'
                    processing_status['results'] = cached_data['results']
                    processing_status['total_frames'] = len(cached_data['results'])
                    processing_status['current_frame'] = len(cached_data['results'])
                    processing_status['is_processing'] = False
                    return True
            
            processing_status['status_message'] = 'Downloading video...'
            
            # Download and extract frames
            frame_paths = self.video_processor.process_video(youtube_url)
            
            if not frame_paths:
                processing_status['status_message'] = 'Failed to download video'
                processing_status['is_processing'] = False
                return False
            
            processing_status['total_frames'] = len(frame_paths)
            processing_status['status_message'] = 'Processing known faces...'
            
            # Process known faces
            if os.path.exists(config.KNOWN_FACES_DIR):
                known_faces = self.face_embedder.process_known_faces(
                    config.KNOWN_FACES_DIR,
                    config.KNOWN_EMBEDDINGS_DIR
                )
                for name, embedding_path in known_faces.items():
                    if not self.db_manager.face_exists(name):
                        self.db_manager.add_known_face(name, embedding_path)
            
            # Load embeddings
            processing_status['status_message'] = 'Loading embeddings...'
            known_embeddings, unknown_embeddings = self._load_embeddings()
            
            # Process frames
            processing_status['status_message'] = 'Processing frames...'
            all_results = []
            
            for idx, frame_path in enumerate(frame_paths):
                processing_status['current_frame'] = idx + 1
                result = self._process_frame(
                    frame_path, idx, known_embeddings, unknown_embeddings
                )
                if result:
                    all_results.append(result)
            
            processing_status['status_message'] = 'Complete!'
            processing_status['results'] = all_results
            processing_status['is_processing'] = False
            
            # Save to cache
            stats = {
                'total_frames': len(all_results),
                'total_faces': sum(len(r['faces']) for r in all_results),
                'processed_at': datetime.now().isoformat()
            }
            self.video_cache.save_results(youtube_url, all_results, stats)
            
            return True
            
        except Exception as e:
            processing_status['status_message'] = f'Error: {str(e)}'
            processing_status['is_processing'] = False
            return False
    
    def _load_embeddings(self):
        """Load all known and unknown embeddings"""
        known_embeddings = {}
        unknown_embeddings = {}
        
        known_faces = self.db_manager.get_known_faces()
        for name, embedding_path in known_faces.items():
            embedding = self.face_embedder.load_embedding(embedding_path)
            if embedding is not None:
                known_embeddings[name] = embedding
        
        unknown_faces = self.db_manager.get_unknown_faces()
        for tag_id, embedding_path in unknown_faces.items():
            embedding = self.face_embedder.load_embedding(embedding_path)
            if embedding is not None:
                unknown_embeddings[tag_id] = embedding
        
        return known_embeddings, unknown_embeddings
    
    def _process_frame(self, frame_path, frame_idx, known_embeddings, unknown_embeddings):
        """Process a single frame and create annotated version"""
        # Detect faces
        faces = self.face_detector.detect_faces(frame_path)
        
        if not faces:
            return None
        
        # Read original frame for annotation
        img = cv2.imread(frame_path)
        
        frame_result = {
            'frame_idx': frame_idx,
            'frame_name': os.path.basename(frame_path),
            'faces': []
        }
        
        # Process each face
        for face_data in faces:
            embedding = face_data.get('embedding')
            
            if embedding is None:
                continue
            
            # Match face
            identifier, confidence, match_type = self.face_matcher.find_best_match(
                embedding,
                known_embeddings,
                unknown_embeddings
            )
            
            # Handle match types
            if match_type == 'known':
                label = identifier
                color = (0, 200, 0)  # Green for known
            elif match_type == 'unknown':
                label = identifier
                color = (255, 165, 0)  # Orange for previously unknown
            else:  # new
                tag_id, image_path, embedding_path = self.unknown_manager.add_unknown_face(
                    face_data['aligned_face'],
                    embedding,
                    self.db_manager.get_unknown_faces()
                )
                if tag_id:
                    self.db_manager.add_unknown_face(tag_id, embedding_path)
                    unknown_embeddings[tag_id] = embedding
                    label = tag_id
                    color = (255, 100, 100)  # Light red for new unknown
                else:
                    continue
            
            # Draw bounding box and label
            bbox = face_data['bbox']
            x1, y1, x2, y2 = map(int, bbox)
            
            # Draw rectangle
            cv2.rectangle(img, (x1, y1), (x2, y2), color, 3)
            
            # Draw label background
            label_text = f"{label} ({confidence:.2f})"
            font = cv2.FONT_HERSHEY_SIMPLEX
            font_scale = 0.7
            thickness = 2
            (text_width, text_height), baseline = cv2.getTextSize(
                label_text, font, font_scale, thickness
            )
            
            # Draw filled rectangle for text background
            cv2.rectangle(
                img,
                (x1, y1 - text_height - 10),
                (x1 + text_width + 10, y1),
                color,
                -1
            )
            
            # Draw text
            cv2.putText(
                img,
                label_text,
                (x1 + 5, y1 - 5),
                font,
                font_scale,
                (255, 255, 255),
                thickness
            )
            
            # Add to results
            frame_result['faces'].append({
                'label': label,
                'confidence': float(confidence),
                'type': match_type,
                'bbox': bbox
            })
        
        # Save annotated frame
        annotated_path = os.path.join(
            app.root_path, 'static', 'annotated_frames', 
            f'annotated_{frame_idx:04d}.jpg'
        )
        cv2.imwrite(annotated_path, img)
        
        frame_result['annotated_image'] = f'annotated_frames/annotated_{frame_idx:04d}.jpg'
        
        return frame_result


# Initialize processor
processor = VISTAWebProcessor()


@app.route('/')
def index():
    """Main page"""
    return render_template('index.html')


@app.route('/api/process', methods=['POST'])
def process_video():
    """Process video endpoint"""
    data = request.get_json()
    youtube_url = data.get('url', '').strip()
    force_reprocess = data.get('force_reprocess', False)
    
    if not youtube_url:
        return jsonify({'error': 'No URL provided'}), 400
    
    # Check if cached (unless force reprocess)
    if not force_reprocess and processor.video_cache.is_cached(youtube_url):
        cached_data = processor.video_cache.get_cached_results(youtube_url)
        return jsonify({
            'message': 'Video already processed',
            'cached': True,
            'processed_at': cached_data.get('processed_at'),
            'stats': cached_data.get('stats')
        })
    
    # Start processing in background thread
    thread = threading.Thread(target=processor.process_video, args=(youtube_url, force_reprocess))
    thread.daemon = True
    thread.start()
    
    return jsonify({'message': 'Processing started', 'cached': False})


@app.route('/api/status')
def get_status():
    """Get processing status"""
    return jsonify(processing_status)


@app.route('/api/results')
def get_results():
    """Get processing results"""
    if processing_status['results']:
        return jsonify({
            'results': processing_status['results'],
            'total_frames': len(processing_status['results'])
        })
    return jsonify({'results': [], 'total_frames': 0})


@app.route('/static/<path:filename>')
def serve_static(filename):
    """Serve static files"""
    return send_from_directory('static', filename)


@app.route('/faces')
def faces_page():
    """Face management page"""
    return render_template('faces.html')


@app.route('/api/faces')
def get_all_faces():
    """Get all known and unknown faces"""
    known_faces = processor.db_manager.get_known_faces()
    unknown_faces = processor.db_manager.get_unknown_faces()
    
    # Get face images
    face_data = {
        'known': [],
        'unknown': []
    }
    
    # Process known faces
    for name, embedding_path in known_faces.items():
        image_url = None
        
        # Strategy 1: Look for image with name-based filename in known_faces
        name_filename = name.lower().replace(' ', '_')
        for ext in ['.jpg', '.jpeg', '.png']:
            potential_path = os.path.join(config.KNOWN_FACES_DIR, name_filename + ext)
            if os.path.exists(potential_path):
                # Copy to static for serving
                static_path = os.path.join(app.root_path, 'static', 'face_images', 'known', name_filename + ext)
                os.makedirs(os.path.dirname(static_path), exist_ok=True)
                import shutil
                shutil.copy(potential_path, static_path)
                image_url = f'face_images/known/{name_filename}{ext}'
                break
        
        # Strategy 2: If not found, check if it was an updated unknown face
        if not image_url:
            # Extract potential tag ID from embedding path
            if 'face_U' in embedding_path:
                # This was an unknown face that got renamed
                import re
                match = re.search(r'face_(U\d+)', embedding_path)
                if match:
                    tag_id = match.group(1)
                    unknown_image = os.path.join(config.UNKNOWN_FACES_DIR, f"face_{tag_id}.jpg")
                    if os.path.exists(unknown_image):
                        # Copy to static as known face
                        static_path = os.path.join(app.root_path, 'static', 'face_images', 'known', f"{name_filename}.jpg")
                        os.makedirs(os.path.dirname(static_path), exist_ok=True)
                        import shutil
                        shutil.copy(unknown_image, static_path)
                        image_url = f'face_images/known/{name_filename}.jpg'
        
        # Strategy 3: Look for image with embedding filename base
        if not image_url:
            image_filename = os.path.splitext(os.path.basename(embedding_path))[0]
            for ext in ['.jpg', '.jpeg', '.png']:
                potential_path = os.path.join(config.KNOWN_FACES_DIR, image_filename + ext)
                if os.path.exists(potential_path):
                    static_path = os.path.join(app.root_path, 'static', 'face_images', 'known', image_filename + ext)
                    os.makedirs(os.path.dirname(static_path), exist_ok=True)
                    import shutil
                    shutil.copy(potential_path, static_path)
                    image_url = f'face_images/known/{image_filename}{ext}'
                    break
        
        face_data['known'].append({
            'name': name,
            'image': image_url,
            'embedding_path': embedding_path
        })
    
    # Process unknown faces
    for tag_id, embedding_path in unknown_faces.items():
        # Find the unknown face image
        image_filename = f"face_{tag_id}.jpg"
        image_path = os.path.join(config.UNKNOWN_FACES_DIR, image_filename)
        
        if os.path.exists(image_path):
            # Copy to static for serving
            static_path = os.path.join(app.root_path, 'static', 'face_images', 'unknown', image_filename)
            os.makedirs(os.path.dirname(static_path), exist_ok=True)
            import shutil
            shutil.copy(image_path, static_path)
            image_url = f'face_images/unknown/{image_filename}'
        else:
            image_url = None
        
        face_data['unknown'].append({
            'tag_id': tag_id,
            'image': image_url,
            'embedding_path': embedding_path
        })
    
    return jsonify(face_data)


@app.route('/api/faces/update', methods=['POST'])
def update_face_name():
    """Update unknown face tag with real name"""
    data = request.get_json()
    tag_id = data.get('tag_id', '').strip()
    new_name = data.get('new_name', '').strip()
    
    if not tag_id or not new_name:
        return jsonify({'error': 'Tag ID and new name are required'}), 400
    
    # Update in database
    success = processor.db_manager.replace_tag_with_name(tag_id, new_name)
    
    if success:
        # Move the face image from unknown to known
        old_image = os.path.join(config.UNKNOWN_FACES_DIR, f"face_{tag_id}.jpg")
        new_image = os.path.join(config.KNOWN_FACES_DIR, f"{new_name.lower().replace(' ', '_')}.jpg")
        
        if os.path.exists(old_image):
            import shutil
            shutil.move(old_image, new_image)
        
        return jsonify({
            'success': True,
            'message': f'Successfully updated {tag_id} to {new_name}'
        })
    else:
        return jsonify({'error': f'Tag ID {tag_id} not found'}), 404


@app.route('/api/faces/delete', methods=['POST'])
def delete_face():
    """Delete a face from the database"""
    data = request.get_json()
    identifier = data.get('identifier', '').strip()
    face_type = data.get('type', '').strip()  # 'known' or 'unknown'
    
    if not identifier or not face_type:
        return jsonify({'error': 'Identifier and type are required'}), 400
    
    try:
        # Read current database
        db_data = processor.db_manager._read_db()
        
        if face_type == 'known' and identifier in db_data.get('known_faces', {}):
            # Delete from known faces
            embedding_path = db_data['known_faces'][identifier]
            del db_data['known_faces'][identifier]
            
            # Delete files
            if os.path.exists(embedding_path):
                os.remove(embedding_path)
            
            # Try to delete image
            for ext in ['.jpg', '.jpeg', '.png']:
                img_path = os.path.join(config.KNOWN_FACES_DIR, identifier.lower().replace(' ', '_') + ext)
                if os.path.exists(img_path):
                    os.remove(img_path)
            
        elif face_type == 'unknown' and identifier in db_data.get('unknown_faces', {}):
            # Delete from unknown faces
            embedding_path = db_data['unknown_faces'][identifier]
            del db_data['unknown_faces'][identifier]
            
            # Delete files
            if os.path.exists(embedding_path):
                os.remove(embedding_path)
            
            img_path = os.path.join(config.UNKNOWN_FACES_DIR, f"face_{identifier}.jpg")
            if os.path.exists(img_path):
                os.remove(img_path)
        else:
            return jsonify({'error': 'Face not found'}), 404
        
        # Save updated database
        processor.db_manager._write_db(db_data)
        
        return jsonify({
            'success': True,
            'message': f'Successfully deleted {identifier}'
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    print("="*60)
    print("VISTA Face Recognition - Web Interface")
    print("="*60)
    print("\nStarting server...")
    print("Open your browser and go to: http://localhost:5000")
    print("\nPress Ctrl+C to stop the server")
    print("="*60)
    
    app.run(debug=True, host='0.0.0.0', port=5000, threaded=True)
