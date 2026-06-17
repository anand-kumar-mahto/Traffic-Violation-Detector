"""
Video Processor Module
Handles video I/O, frame extraction, and video writing
"""
import cv2
from pathlib import Path
from datetime import datetime
import numpy as np

from utils.config import OUTPUT_CONFIG


class VideoProcessor:
    """
    Video processing utilities
    """
    
    @staticmethod
    def get_video_info(video_path):
        """
        Get video file information
        
        Args:
            video_path: Path to video file
            
        Returns:
            info: Dictionary with video properties
        """
        cap = cv2.VideoCapture(str(video_path))
        
        if not cap.isOpened():
            return None
        
        info = {
            'width': int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)),
            'height': int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)),
            'fps': cap.get(cv2.CAP_PROP_FPS),
            'total_frames': int(cap.get(cv2.CAP_PROP_FRAME_COUNT)),
            'codec': int(cap.get(cv2.CAP_PROP_FOURCC)),
            'brightness': cap.get(cv2.CAP_PROP_BRIGHTNESS),
            'contrast': cap.get(cv2.CAP_PROP_CONTRAST),
        }
        
        info['duration_seconds'] = info['total_frames'] / info['fps'] if info['fps'] > 0 else 0
        
        cap.release()
        return info
    
    @staticmethod
    def extract_frames(video_path, output_dir, frame_skip=1):
        """
        Extract frames from video
        
        Args:
            video_path: Path to video
            output_dir: Directory to save frames
            frame_skip: Save every Nth frame
            
        Returns:
            frame_count: Number of frames extracted
        """
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        cap = cv2.VideoCapture(str(video_path))
        frame_count = 0
        saved_count = 0
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            if frame_count % frame_skip == 0:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                frame_path = output_dir / f"frame_{saved_count:06d}.jpg"
                cv2.imwrite(str(frame_path), frame)
                saved_count += 1
            
            frame_count += 1
        
        cap.release()
        return saved_count
    
    @staticmethod
    def create_video_from_frames(frames_dir, output_path, fps=30):
        """
        Create video from sequence of frames
        
        Args:
            frames_dir: Directory containing frames
            output_path: Path to output video
            fps: Output video FPS
            
        Returns:
            success: True if successful
        """
        frames_dir = Path(frames_dir)
        frame_paths = sorted(frames_dir.glob("*.jpg"))
        
        if not frame_paths:
            print("No frames found")
            return False
        
        # Read first frame to get dimensions
        first_frame = cv2.imread(str(frame_paths[0]))
        height, width = first_frame.shape[:2]
        
        # Create video writer
        fourcc = cv2.VideoWriter_fourcc(*OUTPUT_CONFIG['video_codec'])
        out = cv2.VideoWriter(str(output_path), fourcc, fps, (width, height))
        
        for frame_path in frame_paths:
            frame = cv2.imread(str(frame_path))
            if frame is not None:
                out.write(frame)
        
        out.release()
        return True
    
    @staticmethod
    def resize_frame(frame, width=None, height=None, maintain_aspect=True):
        """
        Resize frame
        
        Args:
            frame: Input frame
            width: Target width
            height: Target height
            maintain_aspect: Maintain aspect ratio
            
        Returns:
            resized_frame: Resized frame
        """
        if width is None and height is None:
            return frame
        
        h, w = frame.shape[:2]
        
        if maintain_aspect:
            if width and height:
                # Fit within bounding box
                scale = min(width/w, height/h)
            elif width:
                scale = width / w
            else:
                scale = height / h
            
            new_w = int(w * scale)
            new_h = int(h * scale)
        else:
            new_w = width or w
            new_h = height or h
        
        return cv2.resize(frame, (new_w, new_h), interpolation=cv2.INTER_AREA)
    
    @staticmethod
    def add_timestamp(frame, timestamp=None, position='top-left'):
        """
        Add timestamp to frame
        
        Args:
            frame: Input frame
            timestamp: Timestamp string (None = current time)
            position: Position ('top-left', 'top-right', 'bottom-left', 'bottom-right')
            
        Returns:
            framed: Frame with timestamp
        """
        if timestamp is None:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        font = cv2.FONT_HERSHEY_SIMPLEX
        font_scale = 0.6
        thickness = 2
        color = (0, 255, 0)
        
        # Get text size
        (text_width, text_height), baseline = cv2.getTextSize(
            timestamp, font, font_scale, thickness
        )
        
        h, w = frame.shape[:2]
        
        # Position text
        if position == 'top-left':
            x, y = 10, text_height + 10
        elif position == 'top-right':
            x, y = w - text_width - 10, text_height + 10
        elif position == 'bottom-left':
            x, y = 10, h - 10
        elif position == 'bottom-right':
            x, y = w - text_width - 10, h - 10
        else:
            x, y = 10, text_height + 10
        
        # Draw background rectangle
        cv2.rectangle(frame, (x-5, y-text_height-5), 
                     (x+text_width+5, y+baseline+5), (0, 0, 0), -1)
        
        # Draw text
        cv2.putText(frame, timestamp, (x, y), font, font_scale, color, thickness)
        
        return frame
    
    @staticmethod
    def draw_info_panel(frame, stats):
        """
        Draw information panel on frame
        
        Args:
            frame: Input frame
            stats: Dictionary with statistics to display
            
        Returns:
            framed: Frame with info panel
        """
        panel_x, panel_y = 10, 30
        line_height = 25
        font = cv2.FONT_HERSHEY_SIMPLEX
        font_scale = 0.5
        thickness = 1
        
        # Create semi-transparent overlay
        overlay = frame.copy()
        
        # Calculate panel size
        max_text_width = max(len(f"{k}: {v}") for k, v in stats.items()) * 10
        panel_height = len(stats) * line_height + 20
        panel_width = max_text_width + 40
        
        # Draw panel background
        cv2.rectangle(overlay, (panel_x-10, panel_y-20), 
                     (panel_x+panel_width+10, panel_y+panel_height),
                     (0, 0, 0), -1)
        
        # Blend overlay
        cv2.addWeighted(overlay, 0.7, frame, 0.3, 0, frame)
        
        # Draw stats
        for i, (key, value) in enumerate(stats.items()):
            y = panel_y + (i * line_height)
            text = f"{key}: {value}"
            cv2.putText(frame, text, (panel_x, y), font, font_scale, 
                       (255, 255, 255), thickness)
        
        return frame
    
    @staticmethod
    def stabilize_video(frames, smoothing_window=5):
        """
        Stabilize video by averaging frames
        
        Args:
            frames: List of frames
            smoothing_window: Window size for averaging
            
        Returns:
            stabilized: List of stabilized frames
        """
        if len(frames) < smoothing_window:
            return frames
        
        stabilized = []
        
        for i in range(len(frames)):
            start_idx = max(0, i - smoothing_window // 2)
            end_idx = min(len(frames), i + smoothing_window // 2)
            
            # Average frames in window
            avg_frame = np.mean(frames[start_idx:end_idx], axis=0).astype(np.uint8)
            stabilized.append(avg_frame)
        
        return stabilized
