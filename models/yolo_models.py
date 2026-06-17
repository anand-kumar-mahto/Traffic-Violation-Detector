"""
YOLO Model Wrappers - Support for YOLOv3, YOLOv5, and YOLOv8
"""
import torch
import cv2
import numpy as np
from pathlib import Path

from utils.config import DETECTION_CONFIG, MODEL_WEIGHTS, ROBOFLOW_MODELS


class YOLODetector:
    """
    Unified YOLO Detector supporting multiple versions
    """
    
    def __init__(self, model_type='yolov8'):
        """
        Initialize YOLO detector
        
        Args:
            model_type: Type of YOLO model ('yolov3', 'yolov5', 'yolov8')
        """
        self.model_type = model_type.lower()
        self.device = self._get_device()
        self.model = self._load_model()
        self.class_names = self._get_class_names()
        
    def _get_device(self):
        """Get computation device (CUDA or CPU)"""
        if DETECTION_CONFIG['device'] == 'cuda' and torch.cuda.is_available():
            print(f"  Using CUDA Device: {torch.cuda.get_device_name(0)}")
            return 'cuda'
        else:
            print("  Using CPU")
            return 'cpu'
    
    def _load_model(self):
        """Load appropriate YOLO model"""
        try:
            if self.model_type == 'yolov8':
                from ultralytics import YOLO
                model_path = MODEL_WEIGHTS.get('yolov8n', 'yolov8n.pt')
                model = YOLO(model_path)
                model.to(self.device)
                return model
                
            elif self.model_type == 'yolov5':
                # Load YOLOv5 model
                model_path = MODEL_WEIGHTS.get('yolov5s', 'yolov5s.pt')
                model = torch.hub.load('ultralytics/yolov5', 'custom', 
                                      path=model_path, force_reload=False)
                model.to(self.device)
                return model
                
            elif self.model_type == 'yolov3':
                # Custom YOLOv3 loading logic
                model_path = MODEL_WEIGHTS.get('yolov3', 'yolov3.weights')
                # Implement YOLOv3 loading using Darknet
                print("  Loading YOLOv3 model (requires custom implementation)")
                return None
                
            else:
                raise ValueError(f"Unsupported model type: {self.model_type}")
                
        except Exception as e:
            print(f"Error loading model: {e}")
            print("Falling back to YOLOv8 nano...")
            from ultralytics import YOLO
            return YOLO('yolov8n.pt')
    
    def _get_class_names(self):
        """Get class names from model"""
        if self.model_type == 'yolov8':
            return self.model.names
        elif self.model_type == 'yolov5':
            return self.model.names
        else:
            # Default COCO classes
            return {
                0: 'person', 1: 'bicycle', 2: 'car', 3: 'motorcycle',
                4: 'airplane', 5: 'bus', 6: 'train', 7: 'truck',
                # Add more as needed
            }
    
    def detect(self, image, conf_threshold=None, iou_threshold=None):
        """
        Detect objects in image
        
        Args:
            image: Input image (BGR format from OpenCV)
            conf_threshold: Confidence threshold (None = use config)
            iou_threshold: IoU threshold for NMS (None = use config)
            
        Returns:
            detections: List of detection dictionaries
        """
        conf_threshold = conf_threshold or DETECTION_CONFIG['confidence_threshold']
        iou_threshold = iou_threshold or DETECTION_CONFIG['iou_threshold']
        
        # Convert BGR to RGB for YOLO
        rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        
        if self.model_type == 'yolov8':
            detections = self._detect_yolov8(rgb_image, conf_threshold)
        elif self.model_type == 'yolov5':
            detections = self._detect_yolov5(rgb_image, conf_threshold, iou_threshold)
        else:
            detections = []
        
        return detections
    
    def _detect_yolov8(self, image, conf_threshold):
        """YOLOv8 detection"""
        results = self.model(image, conf=conf_threshold, verbose=False)
        
        detections = []
        for result in results:
            boxes = result.boxes
            if boxes is None:
                continue
                
            for box in boxes:
                x1, y1, x2, y2 = map(int, box.xyxy[0])
                conf = float(box.conf[0])
                cls_id = int(box.cls[0])
                
                class_name = self.class_names.get(cls_id, f'class_{cls_id}')
                
                detections.append({
                    'bbox': [x1, y1, x2, y2],
                    'confidence': conf,
                    'class': class_name,
                    'class_id': cls_id,
                })
        
        return detections
    
    def _detect_yolov5(self, image, conf_threshold, iou_threshold):
        """YOLOv5 detection"""
        results = self.model(image)
        
        # Filter by confidence and IoU
        results = results.pandas().xyxy[0]
        results = results[results['confidence'] >= conf_threshold]
        
        detections = []
        for _, row in results.iterrows():
            x1, y1, x2, y2 = int(row['xmin']), int(row['ymin']), \
                            int(row['xmax']), int(row['ymax'])
            conf = float(row['confidence'])
            cls_name = str(row['name'])
            cls_id = int(row['class'])
            
            detections.append({
                'bbox': [x1, y1, x2, y2],
                'confidence': conf,
                'class': cls_name,
                'class_id': cls_id,
            })
        
        return detections


class RoboflowDetector:
    """
    Roboflow API-based Detector for specialized models
    (Helmet, Face, Lane detection for two-wheelers)
    """
    
    def __init__(self):
        """Initialize Roboflow detector"""
        try:
            from inference_sdk import InferenceHTTPClient
            from utils.config import ROBOFLOW_API_KEY
            
            self.api_key = ROBOFLOW_API_KEY
            self.client = InferenceHTTPClient(
                api_url="https://detect.roboflow.com",
                api_key=self.api_key
            )
            self.models = {}
            
        except Exception as e:
            print(f"Error initializing Roboflow: {e}")
            self.client = None
    
    def configure_model(self, model_name, confidence=0.4, iou=0.4):
        """
        Configure a specific model
        
        Args:
            model_name: Name of the model ('helmet_detection', 'face_detection', etc.)
            confidence: Confidence threshold
            iou: IoU threshold
        """
        if self.client is None:
            return
            
        from inference_sdk import InferenceConfiguration
        
        config = InferenceConfiguration(
            confidence_threshold=confidence,
            iou_threshold=iou
        )
        self.client.configure(config)
        
        model_id = ROBOFLOW_MODELS.get(model_name)
        if model_id:
            self.models[model_name] = model_id
    
    def detect(self, image_path, model_name):
        """
        Detect using Roboflow API
        
        Args:
            image_path: Path to image file
            model_name: Model to use
            
        Returns:
            predictions: List of predictions
        """
        if self.client is None or model_name not in self.models:
            return []
        
        try:
            result = self.client.infer(image_path, model_id=self.models[model_name])
            return result.get('predictions', [])
        except Exception as e:
            print(f"Roboflow detection error: {e}")
            return []
