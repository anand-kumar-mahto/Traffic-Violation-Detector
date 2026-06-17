"""
Vehicle Tracker Module
Based on Traffic-Rule-Violation-Detection-System with Kalman Filter tracking
"""
import numpy as np
import cv2
from collections import deque

from utils.config import TRACKING_CONFIG


class Vehicle:
    """Represents a tracked vehicle"""
    
    def __init__(self, rect, track_id):
        """
        Initialize vehicle
        
        Args:
            rect: Bounding rectangle (x, y, w, h)
            track_id: Unique tracking ID
        """
        self.track_id = track_id
        self.rect = rect  # (x, y, w, h)
        self.points = deque(maxlen=30)  # Trajectory points
        self.points.append((int(rect[0] + rect[2]/2), int(rect[1] + rect[3]/2)))
        
        self.tracking = True
        self.frames_lost = 0
        self.crossed = False
        self.speedChecked = False
        self.enterTime = None
        self.exitTime = None
        self.entered = False
        self.exited = False
        
        # Kalman filter setup
        self.kalman = cv2.KalmanFilter(4, 2, 0)
        self.kalman.transitionMatrix = np.array([
            [1, 0, 1, 0],
            [0, 1, 0, 1],
            [0, 0, 1, 0],
            [0, 0, 0, 1]
        ], np.float32)
        
        self.kalman.measurementMatrix = np.array([
            [1, 0, 0, 0],
            [0, 1, 0, 0]
        ], np.float32)
        
        self.kalman.processNoiseCov = np.eye(4, dtype=np.float32) * TRACKING_CONFIG['kalman_process_noise']
        self.kalman.measurementNoiseCov = np.eye(2, dtype=np.float32) * TRACKING_CONFIG['kalman_measurement_noise']
        
        # Initialize Kalman state
        self.kalman.statePre = np.array([
            [rect[0]],
            [rect[1]],
            [0],
            [0]
        ], np.float32)
        
        self.kalman.correct(np.array([[rect[0]], [rect[1]]], np.float32))
    
    def predictNext(self):
        """Predict next position using Kalman filter"""
        predicted = self.kalman.predict()
        return (int(predicted[0][0]), int(predicted[1][0]))
    
    def updatePosition(self, new_rect):
        """
        Update vehicle position
        
        Args:
            new_rect: New bounding rectangle
        """
        self.rect = new_rect
        center = (int(new_rect[0] + new_rect[2]/2), int(new_rect[1] + new_rect[3]/2))
        self.points.append(center)
        
        # Update Kalman filter
        measurement = np.array([[new_rect[0]], [new_rect[1]]], np.float32)
        self.kalman.correct(measurement)
        
        self.frames_lost = 0
    
    def getCurrentFrameMatch(self):
        """Check if vehicle was matched in current frame"""
        return self.frames_lost == 0
    
    def setCurrentFrameMatch(self, matched):
        """Set whether vehicle was matched in current frame"""
        if not matched:
            self.frames_lost += 1
    
    def increaseFrameNotFound(self):
        """Increment frames lost counter"""
        self.frames_lost += 1
        if self.frames_lost > TRACKING_CONFIG['max_frames_lost']:
            self.tracking = False
    
    def getPoints(self):
        """Get trajectory points"""
        return list(self.points)
    
    def getNext(self):
        """Get predicted next position"""
        return self.predictNext()
    
    def getRect(self):
        """Get bounding rectangle"""
        return self.rect
    
    @property
    def diagonal(self):
        """Get diagonal length of bounding box for distance calculation"""
        return np.sqrt(self.rect[2]**2 + self.rect[3]**2)


class VehicleTracker:
    """
    Multi-vehicle tracker using Kalman Filter and Hungarian algorithm
    """
    
    def __init__(self):
        """Initialize vehicle tracker"""
        self.vehicles = []
        self.next_track_id = 0
    
    def update(self, detections, frame_shape):
        """
        Update tracker with new detections
        
        Args:
            detections: List of detection dictionaries from YOLO
            frame_shape: Shape of the frame (height, width, channels)
            
        Returns:
            vehicles: List of tracked vehicles
        """
        height, width = frame_shape[:2]
        
        # Extract vehicle detections (cars, motorcycles, trucks, etc.)
        vehicle_classes = ['car', 'motorcycle', 'truck', 'bus', 'bike', 'two-wheeler']
        vehicle_detections = [
            det for det in detections 
            if det['class'].lower() in vehicle_classes
        ]
        
        # Convert detections to bounding boxes
        current_frame_boxes = []
        for det in vehicle_detections:
            x1, y1, x2, y2 = det['bbox']
            x, y, w, h = x1, y1, x2 - x1, y2 - y1
            current_frame_boxes.append(((x, y, w, h), det))
        
        # Match detections with existing tracks
        if len(self.vehicles) == 0:
            # No existing tracks, create new ones
            for box, det in current_frame_boxes:
                # Only create track if detection is in lower part of frame
                if box[1] > height * 0.5:
                    vehicle = Vehicle(box, self.next_track_id)
                    self.vehicles.append(vehicle)
                    self.next_track_id += 1
        else:
            # Mark all vehicles as unmatched
            for vehicle in self.vehicles:
                vehicle.setCurrentFrameMatch(False)
                vehicle.predictNext()
            
            # Match detections to existing vehicles
            for box, det in current_frame_boxes:
                best_match_idx = -1
                best_distance = float('inf')
                
                x, y, w, h = box
                center_x = x + w/2
                center_y = y + h/2
                
                # Find best matching vehicle
                for i, vehicle in enumerate(self.vehicles):
                    if not vehicle.tracking:
                        continue
                    
                    pred_x, pred_y = vehicle.getNext()
                    
                    # Calculate distance between detection and prediction
                    distance = np.sqrt((center_x - pred_x)**2 + (center_y - pred_y)**2)
                    
                    if distance < best_distance:
                        best_distance = distance
                        best_match_idx = i
                
                # Check if best match is good enough
                if best_match_idx != -1:
                    vehicle = self.vehicles[best_match_idx]
                    max_distance = vehicle.diagonal * TRACKING_CONFIG['max_distance_multiplier']
                    
                    if best_distance < max_distance:
                        # Update vehicle position
                        vehicle.updatePosition(box)
                        continue
                
                # No good match found, create new vehicle
                if y > height * 0.5:
                    new_vehicle = Vehicle(box, self.next_track_id)
                    self.vehicles.append(new_vehicle)
                    self.next_track_id += 1
        
        # Remove lost vehicles
        for vehicle in self.vehicles:
            if not vehicle.getCurrentFrameMatch():
                vehicle.increaseFrameNotFound()
        
        self.vehicles = [v for v in self.vehicles if v.tracking]
        
        return self.vehicles
    
    def get_vehicle_count(self):
        """Get number of currently tracked vehicles"""
        return len(self.vehicles)
    
    def clear(self):
        """Clear all tracked vehicles"""
        self.vehicles = []
        self.next_track_id = 0
