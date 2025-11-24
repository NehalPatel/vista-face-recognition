"""
VideoProcessor - Handles YouTube video download and frame extraction
"""

import os
import cv2
import yt_dlp
from typing import List, Optional


class VideoProcessor:
    """Downloads YouTube videos and extracts frames"""
    
    def __init__(self, videos_dir: str, frames_dir: str, fps: int = 1):
        """
        Initialize VideoProcessor
        
        Args:
            videos_dir: Directory to save downloaded videos
            frames_dir: Directory to save extracted frames
            fps: Frames per second to extract
        """
        self.videos_dir = videos_dir
        self.frames_dir = frames_dir
        self.fps = fps
        
        # Create directories if they don't exist
        os.makedirs(self.videos_dir, exist_ok=True)
        os.makedirs(self.frames_dir, exist_ok=True)
    
    def download_video(self, url: str) -> Optional[str]:
        """
        Download YouTube video
        
        Args:
            url: YouTube video URL
            
        Returns:
            Path to downloaded video file, or None if failed
        """
        try:
            print(f"Downloading video from: {url}")
            
            # Configure yt-dlp options
            ydl_opts = {
                'format': 'best[ext=mp4]/best',  # Prefer mp4, fallback to best
                'outtmpl': os.path.join(self.videos_dir, '%(title)s.%(ext)s'),
                'quiet': False,
                'no_warnings': False,
            }
            
            # Download video
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)
                video_path = ydl.prepare_filename(info)
            
            print(f"✓ Video downloaded: {os.path.basename(video_path)}")
            return video_path
            
        except Exception as e:
            print(f"✗ Error downloading video: {e}")
            return None
    
    def extract_frames(self, video_path: str) -> List[str]:
        """
        Extract frames from video at specified FPS
        
        Args:
            video_path: Path to video file
            
        Returns:
            List of paths to extracted frame images
        """
        try:
            print(f"Extracting frames at {self.fps} fps...")
            
            # Open video
            cap = cv2.VideoCapture(video_path)
            if not cap.isOpened():
                print(f"✗ Error opening video: {video_path}")
                return []
            
            # Get video properties
            video_fps = cap.get(cv2.CAP_PROP_FPS)
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            
            # Calculate frame interval
            frame_interval = int(video_fps / self.fps)
            
            frame_paths = []
            frame_count = 0
            saved_count = 0
            
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                
                # Save frame at specified interval
                if frame_count % frame_interval == 0:
                    frame_filename = f"frame_{saved_count:04d}.jpg"
                    frame_path = os.path.join(self.frames_dir, frame_filename)
                    cv2.imwrite(frame_path, frame)
                    frame_paths.append(frame_path)
                    saved_count += 1
                
                frame_count += 1
            
            cap.release()
            print(f"✓ Extracted {saved_count} frames from video")
            return frame_paths
            
        except Exception as e:
            print(f"✗ Error extracting frames: {e}")
            return []
    
    def process_video(self, url: str) -> List[str]:
        """
        Download video and extract frames (complete pipeline)
        
        Args:
            url: YouTube video URL
            
        Returns:
            List of paths to extracted frame images
        """
        # Download video
        video_path = self.download_video(url)
        if not video_path:
            return []
        
        # Extract frames
        frame_paths = self.extract_frames(video_path)
        return frame_paths
    
    def clear_frames(self):
        """Clear all extracted frames from frames directory"""
        if os.path.exists(self.frames_dir):
            for file in os.listdir(self.frames_dir):
                file_path = os.path.join(self.frames_dir, file)
                if os.path.isfile(file_path):
                    os.remove(file_path)
            print(f"✓ Cleared frames directory")
