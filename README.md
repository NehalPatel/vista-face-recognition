# VISTA Face Recognition System

A file-based face recognition system that processes YouTube videos to detect, recognize, and track faces.

## Features

- **YouTube Video Processing**: Download videos and extract frames at 1 fps
- **Face Detection**: RetinaFace-based detection with alignment
- **Face Recognition**: ArcFace embeddings with cosine similarity matching
- **Known Face Library**: Maintain a database of known persons
- **Unknown Face Tracking**: Automatically assign unique tag IDs to unknown faces
- **Persistent Matching**: Match faces across multiple videos
- **Tag Replacement**: Replace unknown tag IDs with real names when identified

## Installation

1. Install Python 3.8 or higher

2. Create and activate virtual environment:

**Windows (PowerShell):**
```powershell
# Create virtual environment
python -m venv venv

# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Or use the provided script
.\activate.ps1
```

**Windows (Command Prompt):**
```cmd
# Create virtual environment
python -m venv venv

# Activate virtual environment
venv\Scripts\activate.bat

# Or use the provided script
activate.bat
```

**Linux/Mac:**
```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. On first run, InsightFace will download pre-trained models (~100MB)

> **Note**: Always activate the virtual environment before running the scripts!

## Usage

### Activate Virtual Environment

**Before running any scripts**, activate the virtual environment:

**Windows (PowerShell):**
```powershell
.\activate.ps1
# or
.\venv\Scripts\Activate.ps1
```

**Windows (Command Prompt):**
```cmd
activate.bat
# or
venv\Scripts\activate.bat
```

**Linux/Mac:**
```bash
source venv/bin/activate
```

### Basic Usage

Run the main script:
```bash
python main.py
```

Enter a YouTube URL when prompted, and the system will:
1. Download the video
2. Extract frames at 1 fps
3. Detect and recognize faces
4. Save results to `results/` directory

### Web Interface 🌐

**NEW!** Use the modern web interface for a better experience:

```powershell
# Start the web server
.\start_web.ps1
```

Then open your browser to: **http://localhost:5000**

**Features:**
- ✨ Modern light-themed interface
- 🎯 Real-time progress tracking
- 📊 Statistics dashboard
- 🖼️ Annotated frames with bounding boxes
- 🏷️ Color-coded labels (green=known, orange=unknown, red=new)

See [WEB_INTERFACE.md](WEB_INTERFACE.md) for detailed documentation.

### Adding Known Faces

1. Place face images in `data/known_faces/` directory
2. Name files as `person_name.jpg` (e.g., `john_doe.jpg`)
3. Run the script - known faces will be automatically processed

### Directory Structure

```
vista-face-recognition/
├── main.py                      # Main entry point
├── config.py                    # Configuration settings
├── requirements.txt             # Python dependencies
├── modules/                     # Core modules
│   ├── video_processor.py      # Video download & frame extraction
│   ├── face_detector.py        # Face detection & alignment
│   ├── face_embedder.py        # Embedding generation
│   ├── face_matcher.py         # Similarity matching
│   ├── unknown_manager.py      # Unknown face management
│   └── database_manager.py     # JSON database operations
├── data/
│   ├── known_faces/            # Place known person images here
│   ├── unknown_faces/          # Auto-saved unknown faces
│   ├── embeddings/             # Face embeddings (.npy files)
│   └── face_db.json            # Face metadata database
├── frames/                      # Extracted video frames
├── videos/                      # Downloaded videos
└── results/                     # Per-frame detection results
```

## Configuration

Edit `config.py` to adjust:
- **Similarity thresholds**: `KNOWN_FACE_THRESHOLD` (default: 0.55), `UNKNOWN_FACE_THRESHOLD` (default: 0.60)
- **Frame extraction rate**: `FRAME_EXTRACTION_FPS` (default: 1)
- **Detection confidence**: `DETECTION_CONFIDENCE` (default: 0.5)

## Output

### Per-Frame Results

Results are saved to `results/frame_XXXX.json`:
```json
{
  "frame": "frame_0001.jpg",
  "timestamp": "2025-11-24T13:45:00",
  "faces": [
    {
      "tag": "John Doe",
      "confidence": 0.89,
      "type": "known",
      "embedding_file": "data/embeddings/known/john_doe.npy",
      "bbox": [x1, y1, x2, y2],
      "landmarks": [[x, y], ...]
    }
  ]
}
```

### Processing Summary

After processing, you'll see:
```
Frames processed:      22
Known faces found:     3
Unknown faces found:   7
New unknown added:     2
```

## Advanced Usage

### Replacing Unknown Tags with Names

To replace an unknown tag (e.g., "U0001") with a real name:

```python
from modules import DatabaseManager
import config

db = DatabaseManager(config.FACE_DB_PATH)
db.replace_tag_with_name("U0001", "Jane Smith")
```

This will:
- Move the face from unknown to known
- Update the database
- Future videos will recognize this person by name

## Requirements

- Python 3.8+
- yt-dlp (YouTube download)
- opencv-python (frame extraction)
- insightface (face detection & embeddings)
- numpy (numerical operations)
- pillow (image processing)
- scipy (cosine similarity)
- onnxruntime (InsightFace backend)

## Notes

- First run will download InsightFace models (~100MB)
- Processing time depends on video length and number of faces
- GPU support: Change `CPUExecutionProvider` to `CUDAExecutionProvider` in detector/embedder modules
