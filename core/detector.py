"""
Main Traffic Violation Detector - Combines all detection modules
"""
import cv2
import numpy as np
import torch
from datetime import datetime
from pathlib import Path
from tqdm import tqdm
import time

from utils.config import (
    DETECTION_CONFIG, VIOLATION_CONFIG, OUTPUT_CONFIG, 
    LANE_CONFIG, TRACKING_CONFIG, DISPLAY_CONFIG
)
from models.yolo_models import YOLODetector
from core.lane_detector import LaneDetector
from core.vehicle_tracker import VehicleTracker
from core.violation_analyzer import ViolationAnalyzer
from ocr.license_plate_reader import LicensePlateReader
from utils.video_processor import VideoProcessor
from database.db_manager import DatabaseManager


class TrafficViolationDetector:
    """
    Unified Traffic Violation Detection System
    Combines helmet detection, lane discipline, triple riding, 
    red light violation, and speeding detection
    """
    
    def __init__(self, model_type='yolov8', violations=None, ocr_provider='ocr_space'):
        """
        Initialize the traffic violation detector
        
        Args:
            model_type: Type of YOLO model to use ('yolov3', 'yolov5', 'yolov8')
            violations: List of violations to detect (None = all enabled in config)
            ocr_provider: OCR service provider for license plate recognition
        """
        print("Initializing Traffic Violation Detection System...")
        
        # Configuration
        self.model_type = model_type or DETECTION_CONFIG['model_type']
        self.enabled_violations = violations or [
            k for k, v in VIOLATION_CONFIG.items() if v and isinstance(v, bool)
        ]
        
        # Initialize components
        print(f"  ✓ Loading {self.model_type.upper()} model...")
        self.yolo_detector = YOLODetector(model_type=self.model_type)
        
        if 'lane_discipline' in self.enabled_violations:
            print("  ✓ Initializing lane detector...")
            self.lane_detector = LaneDetector()
        else:
            self.lane_detector = None
            
        print("  ✓ Initializing vehicle tracker...")
        self.vehicle_tracker = VehicleTracker()
        
        print("  ✓ Initializing violation analyzer...")
        self.violation_analyzer = ViolationAnalyzer(
            enabled_violations=self.enabled_violations
        )
        
        print(f"  ✓ Initializing {ocr_provider} for license plate reading...")
        self.lp_reader = LicensePlateReader(provider=ocr_provider)
        
        print("  ✓ Initializing video processor...")
        self.video_processor = VideoProcessor()
        
        print("  ✓ Initializing database...")
        self.db_manager = DatabaseManager()
        
        # Statistics
        self.stats = {
            'total_frames': 0,
            'processed_frames': 0,
            'violations_detected': 0,
            'vehicles_tracked': 0,
            'processing_time': 0,
        }
        
        print("\n✓ System initialized successfully!\n")
    
    def process_video(self, input_path, output_path=None, display=False):
        """
        Process a video file for traffic violations
        
        Args:
            input_path: Path to input video file
            output_path: Path to save output video (None = don't save)
            display: Whether to display results in real-time
        """
        print(f"Processing video: {input_path}")
        if output_path:
            print(f"Output will be saved to: {output_path}")
        
        # Open video
        cap = cv2.VideoCapture(str(input_path))
        if not cap.isOpened():
            raise ValueError(f"Could not open video file: {input_path}")
        
        # Get video properties
        fps = cap.get(cv2.CAP_PROP_FPS)
        frame_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        frame_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        duration = total_frames / fps
        
        print(f"\nVideo Properties:")
        print(f"  Resolution: {frame_width}x{frame_height}")
        print(f"  FPS: {fps}")
        print(f"  Total Frames: {total_frames}")
        print(f"  Duration: {duration:.2f}s\n")
        
        # Initialize video writer if output path specified
        out = None
        output_resolution = (frame_width, frame_height)
        
        if output_path and OUTPUT_CONFIG['save_video']:
            # Reduce resolution if configured
            if OUTPUT_CONFIG.get('reduce_resolution', False):
                output_resolution = (OUTPUT_CONFIG['output_width'], OUTPUT_CONFIG['output_height'])
                print(f"  Note: Reducing output resolution to {output_resolution[0]}x{output_resolution[1]}")
            
            # Try H.264 codec first (smaller file size), fallback to mp4v
            try:
                fourcc = cv2.VideoWriter_fourcc(*'avc1')  # H.264
                out = cv2.VideoWriter(str(output_path), fourcc, 
                                    OUTPUT_CONFIG['output_fps'], 
                                    output_resolution)
                if not out.isOpened():
                    # Fallback to mp4v if avc1 fails
                    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
                    out = cv2.VideoWriter(str(output_path), fourcc, 
                                        OUTPUT_CONFIG['output_fps'], 
                                        output_resolution)
                    print("  Note: Using mp4v codec (larger files). Install FFmpeg for H.264.")
                else:
                    print(f"  ✓ Using H.264 codec for smaller file size")
            except Exception as e:
                # Final fallback to mp4v
                fourcc = cv2.VideoWriter_fourcc(*'mp4v')
                out = cv2.VideoWriter(str(output_path), fourcc, 
                                    OUTPUT_CONFIG['output_fps'], 
                                    output_resolution)
                print(f"  Note: Using mp4v codec due to error: {e}")
        
        # Update lane detection ROI based on frame size
        if self.lane_detector:
            self.lane_detector.update_roi(frame_width, frame_height)
        
        start_time = time.time()
        frame_counter = 0
        
        # Progress bar
        pbar = tqdm(total=total_frames, desc="Processing", unit="frames")
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            frame_counter += 1
            
            # Skip frames if configured
            if frame_counter % PERFORMANCE_CONFIG['frame_skip'] != 0:
                continue
            
            # Process frame
            processed_frame, violations = self.process_frame(frame)
            
            # Update statistics
            self.stats['total_frames'] += 1
            if violations:
                self.stats['violations_detected'] += len(violations)
                self.stats['vehicles_tracked'] += len([v for v in violations if v['type'] == 'vehicle'])
            
            # Save output frame
            if out:
                # Resize frame if resolution reduction is enabled
                if OUTPUT_CONFIG.get('reduce_resolution', False):
                    resized_frame = cv2.resize(processed_frame, output_resolution)
                    out.write(resized_frame)
                else:
                    out.write(processed_frame)
            
            # Display if requested
            if display:
                cv2.imshow(DISPLAY_CONFIG['window_name'], processed_frame)
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
            
            pbar.update(1)
            self.stats['processed_frames'] += 1
        
        # Cleanup
        end_time = time.time()
        processing_time = end_time - start_time
        self.stats['processing_time'] = processing_time
        
        cap.release()
        if out:
            out.release()
        cv2.destroyAllWindows()
        pbar.close()
        
        # Print statistics
        self._print_statistics(processing_time, total_frames)
        
        return self.stats
    
    def process_frame(self, frame):
        """
        Process a single frame for all enabled violations
        
        Args:
            frame: Input frame (BGR format)
            
        Returns:
            processed_frame: Frame with annotations
            violations: List of detected violations
        """
        violations = []
        
        # Run YOLO detection
        detections = self.yolo_detector.detect(frame)
        
        # Apply lane detection if enabled (but don't use it for display)
        lane_frame = None
        if self.lane_detector:
            lane_frame = self.lane_detector.detect_lanes(frame)
        
        # Track vehicles
        tracked_vehicles = self.vehicle_tracker.update(detections, frame.shape)
        
        # Analyze violations
        violations = self.violation_analyzer.analyze(
            frame=frame,
            detections=detections,
            tracked_vehicles=tracked_vehicles,
            lane_frame=lane_frame
        )
        
        # Draw annotations on original frame (no lane detection overlay)
        processed_frame = self._draw_annotations(
            frame=frame,
            detections=detections,
            tracked_vehicles=tracked_vehicles,
            violations=violations
        )
        
        return processed_frame, violations
    
    def _draw_annotations(self, frame, detections, tracked_vehicles, violations):
        """
        Draw bounding boxes, labels, and violation markers on frame
        
        Args:
            frame: Input frame
            detections: YOLO detections
            tracked_vehicles: Tracked vehicle objects
            violations: Detected violations
            
        Returns:
            annotated_frame: Frame with all annotations
        """
        annotated_frame = frame.copy()
        
        # Draw detection boxes
        for det in detections:
            x1, y1, x2, y2 = map(int, det['bbox'])
            cls_name = det['class']
            conf = det['confidence']
            
            color = DISPLAY_CONFIG['colors'].get(cls_name, (0, 255, 255))
            
            # Draw bounding box
            cv2.rectangle(annotated_frame, (x1, y1), (x2, y2), color, 
                         DISPLAY_CONFIG['box_thickness'])
            
            # Draw label
            label = f"{cls_name}: {conf:.2f}"
            cv2.putText(annotated_frame, label, (x1, y1 - 10),
                       cv2.FONT_HERSHEY_SIMPLEX, DISPLAY_CONFIG['font_scale'],
                       color, DISPLAY_CONFIG['text_thickness'])
        
        # Draw violation markers
        for violation in violations:
            if 'bbox' in violation:
                x1, y1, x2, y2 = map(int, violation['bbox'])
                
                # Red box for violations
                cv2.rectangle(annotated_frame, (x1, y1), (x2, y2), (0, 0, 255), 3)
                
                # Violation type label
                v_type = violation.get('type', 'violation')
                cv2.putText(annotated_frame, f"VIOLATION: {v_type}", 
                           (x1, y2 + 20),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6,
                           (0, 0, 255), 2)
        
        # Draw tracking information
        for vehicle in tracked_vehicles:
            if hasattr(vehicle, 'rect') and hasattr(vehicle, 'points'):
                x, y, w, h = map(int, vehicle.rect)
                center_x = int(x + w/2)
                center_y = int(y + h/2)
                
                # Draw center point only (trajectory lines removed)
                cv2.circle(annotated_frame, (center_x, center_y), 3, (0, 255, 0), -1)
        
        return annotated_frame
    
    def _print_statistics(self, processing_time, total_frames):
        """Print processing statistics"""
        print("\n" + "="*60)
        print("Processing Statistics")
        print("="*60)
        print(f"Total Frames: {total_frames}")
        print(f"Processed Frames: {self.stats['processed_frames']}")
        print(f"Violations Detected: {self.stats['violations_detected']}")
        print(f"Vehicles Tracked: {self.stats['vehicles_tracked']}")
        print(f"Total Processing Time: {processing_time:.2f}s")
        print(f"Average FPS: {total_frames/processing_time:.2f}")
        print("="*60)
    
    def get_violations_summary(self):
        """Get summary of all detected violations"""
        return self.violation_analyzer.get_violations_summary()
    
    def save_violations_report(self, output_path):
        """Save violations report to file"""
        self.violation_analyzer.save_report(output_path)


# Import here to avoid circular imports
from utils.config import PERFORMANCE_CONFIG
