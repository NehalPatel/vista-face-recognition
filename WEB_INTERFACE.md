# VISTA Face Recognition - Web Interface

## Overview

A modern, light-themed web interface for the VISTA Face Recognition System. Process YouTube videos and visualize detected faces with bounding boxes and labels.

## Features

- ✨ **Modern Light Theme** - Clean, professional interface
- 🎯 **Real-time Progress Tracking** - See processing status live
- 📊 **Statistics Dashboard** - View summary of detected faces
- 🖼️ **Annotated Frames** - See faces with bounding boxes and labels
- 🏷️ **Color-coded Labels** - Easy identification of known/unknown faces
- 📱 **Responsive Design** - Works on desktop and mobile

## Quick Start

### 1. Install Web Dependencies

```powershell
# Activate virtual environment
.\activate.ps1

# Install Flask
pip install flask flask-cors
```

### 2. Start the Web Server

**Windows PowerShell:**
```powershell
.\start_web.ps1
```

**Windows Command Prompt:**
```cmd
start_web.bat
```

**Manual Start:**
```bash
python app.py
```

### 3. Open Browser

Navigate to: **http://localhost:5000**

## How to Use

1. **Enter YouTube URL**
   - Paste a YouTube video URL in the input field
   - Click "🚀 Process Video" button

2. **Monitor Progress**
   - Watch real-time progress bar
   - See current processing status

3. **View Results**
   - Browse annotated frames with detected faces
   - See statistics (total frames, faces, known/unknown)
   - Each face shows:
     - Bounding box (colored by type)
     - Label (name or tag ID)
     - Confidence score

## Color Coding

- **🟢 Green** - Known faces (matched from database)
- **🟠 Orange** - Previously unknown faces (seen before)
- **🔴 Red** - New unknown faces (first time detected)

## API Endpoints

### POST `/api/process`
Start video processing
```json
{
  "url": "https://www.youtube.com/watch?v=..."
}
```

### GET `/api/status`
Get current processing status
```json
{
  "is_processing": true,
  "current_frame": 10,
  "total_frames": 100,
  "status_message": "Processing frames...",
  "results": null
}
```

### GET `/api/results`
Get processing results
```json
{
  "results": [...],
  "total_frames": 100
}
```

## File Structure

```
vista-face-recognition/
├── app.py                       # Flask web application
├── templates/
│   └── index.html              # Web interface
├── static/
│   └── annotated_frames/       # Generated annotated images
├── start_web.bat               # Windows CMD launcher
└── start_web.ps1               # PowerShell launcher
```

## Features in Detail

### Real-time Processing
- Background thread processing
- Live progress updates every second
- Non-blocking UI

### Annotated Frames
- Bounding boxes drawn on detected faces
- Labels with confidence scores
- Color-coded by face type
- High-quality image output

### Statistics Dashboard
- Total frames processed
- Total faces detected
- Known vs unknown breakdown
- Visual stat cards

### Responsive Grid
- Auto-adjusting layout
- Hover effects on cards
- Smooth animations
- Mobile-friendly

## Configuration

Edit `app.py` to customize:

```python
# Server settings
app.run(debug=True, host='0.0.0.0', port=5000)

# Max upload size
app.config['MAX_CONTENT_LENGTH'] = 500 * 1024 * 1024  # 500MB
```

## Troubleshooting

### Port Already in Use
If port 5000 is busy, change it in `app.py`:
```python
app.run(debug=True, host='0.0.0.0', port=8000)  # Use port 8000
```

### Static Files Not Loading
Ensure the `static/annotated_frames/` directory exists:
```powershell
New-Item -ItemType Directory -Force -Path "static\annotated_frames"
```

### Processing Stuck
- Check terminal for error messages
- Ensure virtual environment is activated
- Verify all dependencies are installed

## Performance Tips

1. **Use shorter videos** for faster processing (< 30 seconds recommended)
2. **Lower FPS** in config.py for faster processing
3. **GPU acceleration** - Change to CUDAExecutionProvider in detector/embedder

## Security Notes

- This is a development server (not for production)
- For production, use a proper WSGI server (gunicorn, waitress)
- Add authentication if exposing to network
- Validate and sanitize YouTube URLs

## Next Steps

- Add video upload support (in addition to YouTube)
- Export results to CSV/JSON
- Batch processing multiple videos
- User management and authentication
- Database integration (PostgreSQL)

## Screenshots

The interface includes:
- Clean header with gradient background
- Input section with YouTube URL field
- Progress bar with percentage
- Statistics cards with gradient backgrounds
- Grid of annotated frames
- Color-coded face labels
- Legend for face types

Enjoy using the VISTA Face Recognition Web Interface! 🎉
