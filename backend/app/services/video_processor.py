"""
Video processing utilities for basketball analysis
"""

import os
import hashlib
from typing import Dict, Optional, Tuple
import cv2
from moviepy.editor import VideoFileClip
import magic


class VideoProcessor:
    """Handles video upload, validation, and basic processing"""

    SUPPORTED_FORMATS = [
        'video/mp4',
        'video/quicktime',  # .mov
        'video/x-msvideo',  # .avi
        'video/x-matroska',  # .mkv
    ]

    MAX_FILE_SIZE = 5 * 1024 * 1024 * 1024  # 5GB

    def __init__(self, upload_dir: str = "uploads"):
        self.upload_dir = upload_dir
        os.makedirs(upload_dir, exist_ok=True)

    async def process_upload(
        self,
        file_content: bytes,
        filename: str
    ) -> Dict:
        """
        Process uploaded video file

        Args:
            file_content: Raw file bytes
            filename: Original filename

        Returns:
            Dict with video metadata and storage path
        """
        # Validate file
        self._validate_file(file_content, filename)

        # Generate unique filename
        file_hash = hashlib.sha256(file_content).hexdigest()[:16]
        ext = os.path.splitext(filename)[1]
        unique_filename = f"{file_hash}{ext}"
        file_path = os.path.join(self.upload_dir, unique_filename)

        # Save file
        with open(file_path, 'wb') as f:
            f.write(file_content)

        # Extract metadata
        metadata = self.extract_metadata(file_path)
        metadata['file_path'] = file_path
        metadata['original_filename'] = filename
        metadata['file_size'] = len(file_content)

        return metadata

    def _validate_file(self, file_content: bytes, filename: str) -> None:
        """Validate video file"""

        # Check file size
        if len(file_content) > self.MAX_FILE_SIZE:
            raise ValueError(
                f"File too large. Max size: {self.MAX_FILE_SIZE / (1024**3):.1f}GB"
            )

        # Check MIME type
        mime = magic.from_buffer(file_content, mime=True)
        if mime not in self.SUPPORTED_FORMATS:
            raise ValueError(
                f"Unsupported video format: {mime}. "
                f"Supported: {', '.join(self.SUPPORTED_FORMATS)}"
            )

    def extract_metadata(self, video_path: str) -> Dict:
        """Extract video metadata using OpenCV and MoviePy"""

        # Use OpenCV for basic info
        cap = cv2.VideoCapture(video_path)
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        fps = cap.get(cv2.CAP_PROP_FPS)
        frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        cap.release()

        # Use MoviePy for duration (more accurate)
        with VideoFileClip(video_path) as clip:
            duration = clip.duration

        metadata = {
            'width': width,
            'height': height,
            'fps': fps,
            'frame_count': frame_count,
            'duration': duration,
            'aspect_ratio': f"{width}:{height}",
        }

        return metadata

    def generate_preview_thumbnail(
        self,
        video_path: str,
        timestamp: Optional[float] = None
    ) -> str:
        """
        Generate a preview thumbnail from video

        Args:
            video_path: Path to video file
            timestamp: Specific timestamp (defaults to middle of video)

        Returns:
            Path to generated thumbnail
        """
        with VideoFileClip(video_path) as clip:
            if timestamp is None:
                timestamp = clip.duration / 2

            frame = clip.get_frame(timestamp)

        # Save thumbnail
        thumbnail_dir = "outputs/thumbnails"
        os.makedirs(thumbnail_dir, exist_ok=True)

        video_name = os.path.splitext(os.path.basename(video_path))[0]
        thumbnail_path = os.path.join(thumbnail_dir, f"{video_name}_preview.jpg")

        from PIL import Image
        img = Image.fromarray(frame)
        img.save(thumbnail_path, quality=85)

        return thumbnail_path

    def get_frame_at_timestamp(
        self,
        video_path: str,
        timestamp: float
    ) -> Tuple[int, int]:
        """
        Get frame dimensions at specific timestamp

        Returns:
            (width, height) tuple
        """
        cap = cv2.VideoCapture(video_path)
        fps = cap.get(cv2.CAP_PROP_FPS)
        frame_number = int(timestamp * fps)

        cap.set(cv2.CAP_PROP_POS_FRAMES, frame_number)
        ret, frame = cap.read()
        cap.release()

        if ret:
            height, width = frame.shape[:2]
            return width, height
        else:
            raise ValueError(f"Could not read frame at timestamp {timestamp}")

    def extract_audio(self, video_path: str, output_path: Optional[str] = None) -> str:
        """Extract audio track from video"""

        if not output_path:
            video_name = os.path.splitext(os.path.basename(video_path))[0]
            output_path = os.path.join(self.upload_dir, f"{video_name}_audio.mp3")

        with VideoFileClip(video_path) as clip:
            if clip.audio is not None:
                clip.audio.write_audiofile(output_path)
            else:
                raise ValueError("Video has no audio track")

        return output_path

    def validate_timestamp(self, video_path: str, timestamp: float) -> bool:
        """Check if timestamp is valid for video"""

        metadata = self.extract_metadata(video_path)
        return 0 <= timestamp <= metadata['duration']
