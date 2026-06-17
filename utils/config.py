"""
Configuration settings for the Unified Traffic Violation Detection System
"""
import os
from dotenv import load_dotenv
from pathlib import Path

load_dotenv()

# Base directories
BASE_DIR = Path(__file__).parent.parent.absolute()
DATA_DIR = BASE_DIR / 'data'
INPUT_VIDEOS_DIR = DATA_DIR / 'input_videos'
OUTPUT_VIDEOS_DIR = DATA_DIR / 'output_videos'
VIOLATIONS_DIR = DATA_DIR / 'violations'
CHALLANS_DIR = DATA_DIR / 'challans'
FRAMES_DIR = DATA_DIR / 'frames'
REPORTS_DIR = DATA_DIR / 'reports'
MODELS_DIR = BASE_DIR / 'models'
WEIGHTS_DIR = BASE_DIR / 'weights'

# Create directories if they don't exist
for directory in [DATA_DIR, INPUT_VIDEOS_DIR, OUTPUT_VIDEOS_DIR, 
                  VIOLATIONS_DIR, CHALLANS_DIR, FRAMES_DIR, REPORTS_DIR, MODELS_DIR, WEIGHTS_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

# API Keys
OCR_SPACE_API = os.getenv('OCR_SPACE_API', '')
ROBOFLOW_API_KEY = os.getenv('ROBOFLOW_API_KEY', '')
PLATE_RECOGNIZER_API = os.getenv('PLATE_RECOGNIZER_API', '')
OPENALPR_SECRET_KEY = os.getenv('OPENALPR_SECRET_KEY', '')

# Detection Configuration
DETECTION_CONFIG = {
    'confidence_threshold': float(os.getenv('CONFIDENCE_THRESHOLD', 0.4)),
    'iou_threshold': float(os.getenv('IOU_THRESHOLD', 0.45)),
    'model_type': os.getenv('MODEL_TYPE', 'yolov8'),  # Options: yolov3, yolov5, yolov8
    'device': os.getenv('DEVICE', 'cuda'),  # Options: cuda, cpu
    'img_size': 640,
    'half_precision': True,  # Use FP16 for faster inference on GPU
}

# Violation Configuration
VIOLATION_CONFIG = {
    'helmet_detection': os.getenv('ENABLE_HELMET_DETECTION', 'true').lower() == 'true',
    'lane_discipline': os.getenv('ENABLE_LANE_DISCIPLINE', 'true').lower() == 'true',
    'triple_riding': os.getenv('ENABLE_TRIPLE_RIDING', 'true').lower() == 'true',
    'red_light': os.getenv('ENABLE_RED_LIGHT', 'true').lower() == 'true',
    'speeding': os.getenv('ENABLE_SPEEDING', 'true').lower() == 'true',
    'speed_limit_kmph': int(os.getenv('SPEED_LIMIT_KMPH', 60)),
    'max_passengers': int(os.getenv('MAX_PASSENGERS', 2)),
    'face_helmet_overlap_threshold': 0.6,  # Overlap threshold to prevent double counting
}

# OCR Configuration
OCR_CONFIG = {
    'provider': os.getenv('OCR_PROVIDER', 'ocr_space'),  # Options: ocr_space, platerecognizer, openalpr
    'language': 'eng',
    'overlay': False,
    'regions': os.getenv('DEFAULT_REGION', 'mx,in').split(','),
    'country': os.getenv('DEFAULT_COUNTRY', 'us'),
}

# Output Configuration
OUTPUT_CONFIG = {
    'save_images': os.getenv('SAVE_IMAGES', 'true').lower() == 'true',
    'save_video': os.getenv('SAVE_VIDEO', 'true').lower() == 'true',
    'generate_challans': os.getenv('GENERATE_CHALLANS', 'true').lower() == 'true',
    'output_fps': int(os.getenv('OUTPUT_FPS', 25)),  # Reduced from 30 to 25 for smaller size
    'display_results': os.getenv('DISPLAY_RESULTS', 'true').lower() == 'true',
    'video_codec': 'avc1',  # H.264 codec (much smaller file size)
    'video_format': '.mp4',
    'video_quality': int(os.getenv('VIDEO_QUALITY', 23)),  # Lower = better quality, larger file (18-28 recommended)
    'video_preset': os.getenv('VIDEO_PRESET', 'fast'),  # ultrafast, superfast, veryfast, faster, fast, medium, slow
    'reduce_resolution': os.getenv('REDUCE_RESOLUTION', 'false').lower() == 'true',  # Reduce output resolution
    'output_width': int(os.getenv('OUTPUT_WIDTH', 640)),  # Output width if reducing resolution
    'output_height': int(os.getenv('OUTPUT_HEIGHT', 480)),  # Output height if reducing resolution
}

# Database Configuration
DATABASE_CONFIG = {
    'path': os.getenv('DATABASE_PATH', str(DATA_DIR / 'vehicles.db')),
    'auto_create': True,
}

# Lane Detection Configuration
LANE_CONFIG = {
    'canny_low': 100,
    'canny_high': 200,
    'hough_rho': 6,
    'hough_theta': 3.14159 / 60,  # pi/60
    'hough_threshold': 160,
    'min_line_length': 40,
    'max_line_gap': 25,
    'roi_vertices': None,  # Will be calculated based on frame size
    'line_slope_threshold': 0.5,
}

# Vehicle Tracking Configuration
TRACKING_CONFIG = {
    'max_frames_lost': 30,  # Max frames a track can be lost before removing
    'min_track_confidence': 0.3,
    'max_distance_multiplier': 1.5,  # Multiplier for diagonal distance in matching
    'kalman_process_noise': 0.02,
    'kalman_measurement_noise': 0.1,
}

# Model Weights
MODEL_WEIGHTS = {
    'yolov8n': str(WEIGHTS_DIR / 'yolov8n.pt'),
    'yolov8s': str(WEIGHTS_DIR / 'yolov8s.pt'),
    'yolov8m': str(WEIGHTS_DIR / 'yolov8m.pt'),
    'yolov5s': str(WEIGHTS_DIR / 'yolov5s.pt'),
    'yolov5m': str(WEIGHTS_DIR / 'yolov5m.pt'),
    'helmet_detection': str(WEIGHTS_DIR / 'helmet_model.pt'),
    'lane_detection': str(WEIGHTS_DIR / 'lane_model.pt'),
}

# Roboflow Model IDs (for two-wheeler specific detection)
ROBOFLOW_MODELS = {
    'helmet_detection': 'helmet-detection-project/13',
    'face_detection': 'face-detection-mik1i/21',
    'lane_detection': 'two-wheeler-lane-detection/3',
}

# Challan Configuration
CHALLAN_CONFIG = {
    'fine_amount': 500,  # In local currency
    'department': 'TRAFFIC POLICE DEPARTMENT',
    'city': 'BENGALURU',
    'include_image': True,
    'image_size': (250, 250),
}

# Performance Configuration
PERFORMANCE_CONFIG = {
    'frame_skip': 1,  # Process every Nth frame (1 = process all frames)
    'batch_size': 1,
    'num_workers': 4,
    'use_multiprocessing': False,
    'target_fps': 30,
}

# Display Configuration
DISPLAY_CONFIG = {
    'window_name': 'Traffic Violation Detection System',
    'window_width': 1280,
    'window_height': 720,
    'font': 1,  # cv2.FONT_HERSHEY_SIMPLEX
    'font_scale': 0.5,
    'text_thickness': 2,
    'box_thickness': 2,
    'colors': {
        'helmet': (0, 255, 0),  # Green
        'no_helmet': (0, 0, 255),  # Red
        'license_plate': (255, 0, 0),  # Blue
        'face': (255, 255, 0),  # Cyan
        'front': (0, 255, 255),  # Yellow
        'rear': (255, 0, 255),  # Magenta
        'car': (0, 255, 255),  # Yellow
        'lane': (0, 255, 0),  # Green
    }
}

def print_config():
    """Print current configuration"""
    print("=" * 60)
    print("Traffic Violation Detection System Configuration")
    print("=" * 60)
    print(f"Model Type: {DETECTION_CONFIG['model_type']}")
    print(f"Device: {DETECTION_CONFIG['device']}")
    print(f"Confidence Threshold: {DETECTION_CONFIG['confidence_threshold']}")
    print(f"IOU Threshold: {DETECTION_CONFIG['iou_threshold']}")
    print("\nEnabled Violations:")
    for violation, enabled in VIOLATION_CONFIG.items():
        if isinstance(enabled, bool):
            status = "✓" if enabled else "✗"
            print(f"  {status} {violation.replace('_', ' ').title()}")
    print(f"\nSpeed Limit: {VIOLATION_CONFIG['speed_limit_kmph']} km/h")
    print(f"Max Passengers: {VIOLATION_CONFIG['max_passengers']}")
    print(f"\nOCR Provider: {OCR_CONFIG['provider']}")
    print(f"Output FPS: {OUTPUT_CONFIG['output_fps']}")
    print("=" * 60)

if __name__ == "__main__":
    print_config()
