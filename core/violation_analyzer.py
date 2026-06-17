"""
Violation Analyzer Module
Analyzes detections and tracked vehicles for traffic violations
"""
from datetime import datetime
import cv2
import numpy as np
from pathlib import Path

from utils.config import VIOLATION_CONFIG, DISPLAY_CONFIG


class ViolationAnalyzer:
    """
    Analyze traffic violations from detections and tracking data
    """
    
    def __init__(self, enabled_violations=None):
        """
        Initialize violation analyzer
        
        Args:
            enabled_violations: List of violation types to analyze
        """
        self.enabled_violations = enabled_violations or []
        self.violations_history = []
        
    def analyze(self, frame, detections, tracked_vehicles, lane_frame=None):
        """
        Analyze frame for all enabled violations
        
        Args:
            frame: Original frame
            detections: YOLO detections
            tracked_vehicles: Tracked vehicle objects
            lane_frame: Frame with lane detection overlay
            
        Returns:
            violations: List of detected violations
        """
        violations = []
        
        if 'helmet_detection' in self.enabled_violations:
            helmet_violations = self._detect_helmet_violation(detections)
            violations.extend(helmet_violations)
        
        if 'lane_discipline' in self.enabled_violations and lane_frame is not None:
            lane_violations = self._detect_lane_violation(detections, lane_frame)
            violations.extend(lane_violations)
        
        if 'triple_riding' in self.enabled_violations:
            triple_violations = self._detect_triple_riding(detections)
            violations.extend(triple_violations)
        
        if 'red_light' in self.enabled_violations:
            redlight_violations = self._detect_redlight_violation(tracked_vehicles, frame)
            violations.extend(redlight_violations)
        
        if 'speeding' in self.enabled_violations:
            speeding_violations = self._detect_speeding_violation(tracked_vehicles, frame)
            violations.extend(speeding_violations)
        
        # Store violations
        self.violations_history.extend(violations)
        
        return violations
    
    def _detect_helmet_violation(self, detections):
        """
        Detect riders not wearing helmets
        
        Logic:
        - Find motorcycle/bike detections
        - Check if person/rider is on the motorcycle
        - Check if helmet is present for that rider
        - Flag violation if no helmet detected
        - ONLY applies to motorized two-wheelers (motorcycle, bike)
        - Does NOT apply to bicycles or walking persons
        """
        violations = []
        
        # Find all motorcycle/bike detections (motorized vehicles only)
        motorcycles = [det for det in detections if det['class'] in ['motorcycle', 'bike', 'motorbike']]
        helmets = [det for det in detections if det['class'] == 'helmet']
        people = [det for det in detections if det['class'] in ['person', 'rider']]
        
        # For each motorcycle, check if there's a rider without helmet
        for moto in motorcycles:
            moto_bbox = moto['bbox']
            
            # Find people associated with this motorcycle
            riders_on_moto = []
            for person in people:
                person_bbox = person['bbox']
                overlap = self._bbox_overlap(moto_bbox, person_bbox)
                # Only consider people significantly overlapping with motorcycle
                if overlap > 0.3:
                    riders_on_moto.append(person)
            
            # If no riders found near motorcycle, skip
            if not riders_on_moto:
                continue
            
            # For each rider on motorcycle, check for helmet
            for rider in riders_on_moto:
                rider_bbox = rider['bbox']
                rider_has_helmet = False
                
                # Check if any helmet overlaps with this rider
                for helmet in helmets:
                    helmet_bbox = helmet['bbox']
                    
                    if self._bbox_overlap(rider_bbox, helmet_bbox) > 0.3:
                        rider_has_helmet = True
                        break
                
                if not rider_has_helmet:
                    violations.append({
                        'type': 'no_helmet',
                        'bbox': rider_bbox,
                        'confidence': rider['confidence'],
                        'timestamp': datetime.now(),
                        'description': 'Rider not wearing helmet'
                    })
        
        return violations
    
    def _detect_lane_violation(self, detections, lane_frame):
        """
        Detect wrong-way driving (lane discipline violation)
        
        Logic:
        - Detect motorcycle/bike orientation (front vs rear facing)
        - Rear-facing bikes in camera lane = violation
        """
        violations = []
        
        # This would require a specialized model for orientation detection
        # For now, we'll use a simple heuristic based on bounding box aspect ratio
        
        bikes = [det for det in detections if det['class'] in ['motorcycle', 'bike', 'two-wheeler']]
        
        for bike in bikes:
            bbox = bike['bbox']
            w = bbox[2] - bbox[0]
            h = bbox[3] - bbox[1]
            
            # Heuristic: Very wide bikes might be rear-facing
            # This is simplified - real implementation would use orientation classifier
            aspect_ratio = w / h if h > 0 else 0
            
            if aspect_ratio > 2.5:  # Very wide relative to height
                violations.append({
                    'type': 'wrong_lane',
                    'bbox': bbox,
                    'confidence': bike['confidence'],
                    'timestamp': datetime.now(),
                    'description': 'Wrong way driving detected'
                })
        
        return violations
    
    def _detect_triple_riding(self, detections):
        """
        Detect triple riding (more than 2 passengers)
        
        Logic:
        - Find motorcycle/bike detections
        - Count people/riders associated with each motorcycle
        - If count > 2, flag as violation
        """
        violations = []
        
        # Find all motorcycle/bike detections
        motorcycles = [det for det in detections if det['class'] in ['motorcycle', 'bike', 'motorbike']]
        people = [det for det in detections if det['class'] in ['person', 'rider']]
        
        for moto in motorcycles:
            moto_bbox = moto['bbox']
            
            # Count people near this motorcycle
            riders_count = 0
            for person in people:
                person_bbox = person['bbox']
                overlap = self._bbox_overlap(moto_bbox, person_bbox)
                # Lower threshold to catch more riders (0.15 instead of 0.3)
                if overlap > 0.15:
                    riders_count += 1
            
            # Check if exceeds max passengers (default is 2)
            if riders_count > VIOLATION_CONFIG['max_passengers']:
                violations.append({
                    'type': 'triple_riding',
                    'bbox': moto_bbox,
                    'confidence': moto['confidence'],
                    'riders_count': riders_count,
                    'timestamp': datetime.now(),
                    'description': f'{riders_count} riders detected (max: {VIOLATION_CONFIG["max_passengers"]})'
                })
        
        return violations
    
    def _detect_redlight_violation(self, tracked_vehicles, frame):
        """
        Detect red light violations
        
        Logic:
        - Track vehicle trajectory
        - Check if vehicle crosses stop line
        - Requires predefined line coordinates
        """
        violations = []
        height, width = frame.shape[:2]
        
        # Define virtual stop line (y-coordinate)
        stop_line_y = int(height * 0.3)  # Adjust based on camera angle
        
        for vehicle in tracked_vehicles:
            if not vehicle.crossed and len(vehicle.points) >= 2:
                # Get first and last positions
                first_point = vehicle.points[0]
                last_point = vehicle.points[-1]
                
                y1 = first_point[1]
                y2 = last_point[1]
                
                # Check if crossed stop line (moving upward in frame)
                if y1 > stop_line_y and y2 < stop_line_y:
                    vehicle.crossed = True
                    
                    violations.append({
                        'type': 'red_light',
                        'bbox': vehicle.rect,
                        'track_id': vehicle.track_id,
                        'timestamp': datetime.now(),
                        'description': 'Vehicle crossed stop line'
                    })
        
        return violations
    
    def _detect_speeding_violation(self, tracked_vehicles, frame):
        """
        Detect speeding violations
        
        Logic:
        - Calculate speed based on frame timing and distance traveled
        - Compare against speed limit
        """
        violations = []
        height, width = frame.shape[:2]
        
        # Assume frame rate and calibration
        fps = 30  # Could be read from video properties
        pixels_per_meter = 50  # Would need camera calibration
        
        for vehicle in tracked_vehicles:
            if not vehicle.speedChecked and len(vehicle.points) >= 2:
                # Get entry and exit points
                if vehicle.enterTime is None:
                    vehicle.enterTime = datetime.now()
                
                # Check if vehicle has passed through measurement zone
                y_current = vehicle.rect[1]
                
                # Entry line
                entry_y = int(height * 0.5)
                # Exit line
                exit_y = int(height * 0.2)
                
                if y_current < entry_y and not vehicle.entered:
                    vehicle.enterTime = datetime.now()
                    vehicle.entered = True
                
                if y_current < exit_y and vehicle.entered and not vehicle.exited:
                    vehicle.exitTime = datetime.now()
                    vehicle.exited = True
                    vehicle.speedChecked = True
                    
                    # Calculate speed
                    time_diff = (vehicle.exitTime - vehicle.enterTime).total_seconds()
                    if time_diff > 0:
                        # Distance in pixels (would need real calibration)
                        distance_pixels = entry_y - exit_y
                        distance_meters = distance_pixels / pixels_per_meter
                        
                        # Speed in km/h
                        speed_ms = distance_meters / time_diff
                        speed_kmph = speed_ms * 3.6
                        
                        if speed_kmph > VIOLATION_CONFIG['speed_limit_kmph']:
                            violations.append({
                                'type': 'speeding',
                                'bbox': vehicle.rect,
                                'track_id': vehicle.track_id,
                                'speed': speed_kmph,
                                'timestamp': datetime.now(),
                                'description': f'Speed: {speed_kmph:.1f} km/h (Limit: {VIOLATION_CONFIG["speed_limit_kmph"]} km/h)'
                            })
        
        return violations
    
    def _bbox_overlap(self, bbox1, bbox2):
        """
        Calculate IoU overlap between two bounding boxes
        
        Args:
            bbox1: First box [x1, y1, x2, y2]
            bbox2: Second box [x1, y1, x2, y2]
            
        Returns:
            overlap: IoU overlap ratio
        """
        x1 = max(bbox1[0], bbox2[0])
        y1 = max(bbox1[1], bbox2[1])
        x2 = min(bbox1[2], bbox2[2])
        y2 = min(bbox1[3], bbox2[3])
        
        intersection = max(0, x2 - x1) * max(0, y2 - y1)
        
        area1 = (bbox1[2] - bbox1[0]) * (bbox1[3] - bbox1[1])
        area2 = (bbox2[2] - bbox2[0]) * (bbox2[3] - bbox2[1])
        
        union = area1 + area2 - intersection
        
        if union == 0:
            return 0
        
        return intersection / union
    
    def get_violations_summary(self):
        """Get summary of all violations"""
        summary = {}
        for v in self.violations_history:
            v_type = v['type']
            if v_type not in summary:
                summary[v_type] = 0
            summary[v_type] += 1
        return summary
    
    def save_report(self, output_path):
        """Save violations report to file"""
        import json
        
        report = {
            'summary': self.get_violations_summary(),
            'violations': [
                {
                    'type': v['type'],
                    'timestamp': str(v['timestamp']),
                    'description': v['description'],
                    'confidence': v.get('confidence', 0),
                }
                for v in self.violations_history
            ]
        }
        
        with open(output_path, 'w') as f:
            json.dump(report, f, indent=2)
