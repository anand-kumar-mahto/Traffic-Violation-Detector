"""
Lane Detection Module
Based on Lane_Detection-main with enhancements
"""
import cv2
import numpy as np
import math

from utils.config import LANE_CONFIG, DISPLAY_CONFIG


class LaneDetector:
    """
    Lane detection using Canny edge detection and Hough Line Transform
    """
    
    def __init__(self):
        """Initialize lane detector"""
        self.roi_vertices = None
        self.left_line_x = []
        self.left_line_y = []
        self.right_line_x = []
        self.right_line_y = []
        
    def update_roi(self, frame_width, frame_height):
        """
        Update region of interest based on frame dimensions
        
        Args:
            frame_width: Width of the frame
            frame_height: Height of the frame
        """
        # Define ROI vertices (polygon for lower half of image)
        self.roi_vertices = [
            (0, frame_height),
            (frame_width / 2, frame_height / 2),
            (frame_width, frame_height),
        ]
    
    def detect_lanes(self, image):
        """
        Detect lanes in image
        
        Args:
            image: Input image (BGR format)
            
        Returns:
            lane_image: Image with lane markings drawn
        """
        if len(image.shape) == 3:
            # Convert to grayscale
            gray_image = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        else:
            gray_image = image.copy()
        
        # Apply Canny edge detection
        cannyed_image = cv2.Canny(gray_image, LANE_CONFIG['canny_low'], 
                                 LANE_CONFIG['canny_high'])
        
        # Mask out region of interest
        if self.roi_vertices is not None:
            cropped_image = self.region_of_interest(
                cannyed_image,
                np.array([self.roi_vertices], np.int32)
            )
        else:
            cropped_image = cannyed_image
        
        # Perform Hough Line Transform
        lines = cv2.HoughLinesP(
            cropped_image,
            rho=LANE_CONFIG['hough_rho'],
            theta=LANE_CONFIG['hough_theta'],
            threshold=LANE_CONFIG['hough_threshold'],
            lines=np.array([]),
            minLineLength=LANE_CONFIG['min_line_length'],
            maxLineGap=LANE_CONFIG['max_line_gap']
        )
        
        # Separate left and right lines
        self._separate_lines(lines, image.shape)
        
        # Draw filled polygon between lanes
        lane_image = self.draw_lane_lines(image)
        
        return lane_image
    
    def region_of_interest(self, img, vertices):
        """
        Mask out everything except the region of interest
        
        Args:
            img: Input image
            vertices: Polygon vertices for ROI
            
        Returns:
            masked_image: Image with only ROI visible
        """
        mask = np.zeros_like(img)
        match_mask_color = 255
        cv2.fillPoly(mask, vertices, match_mask_color)
        masked_image = cv2.bitwise_and(img, mask)
        return masked_image
    
    def _separate_lines(self, lines, image_shape):
        """
        Separate detected lines into left and right lanes
        
        Args:
            lines: Lines from Hough transform
            image_shape: Shape of the image
        """
        self.left_line_x = []
        self.left_line_y = []
        self.right_line_x = []
        self.right_line_y = []
        
        if lines is None:
            return
        
        height = image_shape[0]
        
        for line in lines:
            for x1, y1, x2, y2 in line:
                # Calculate slope
                slope = (y2 - y1) / (x2 - x1) if (x2 - x1) != 0 else 0
                
                # Ignore nearly horizontal lines
                if math.fabs(slope) < LANE_CONFIG['line_slope_threshold']:
                    continue
                
                if slope <= 0:
                    # Left lane (negative slope)
                    self.left_line_x.extend([x1, x2])
                    self.left_line_y.extend([y1, y2])
                else:
                    # Right lane (positive slope)
                    self.right_line_x.extend([x1, x2])
                    self.right_line_y.extend([y1, y2])
    
    def draw_lane_lines(self, image):
        """
        Draw filled polygon between detected lane lines
        
        Args:
            image: Original image
            
        Returns:
            lane_image: Image with lane overlay
        """
        height = image.shape[0]
        width = image.shape[1]
        
        # Define Y coordinates for line fitting
        min_y = int(height * 0.4)  # Slightly below middle
        max_y = height  # Bottom of image
        
        # Fit lines and get endpoints
        left_coords = self._fit_line(self.left_line_x, self.left_line_y, 
                                    min_y, max_y)
        right_coords = self._fit_line(self.right_line_x, self.right_line_y, 
                                     min_y, max_y)
        
        # Create polygon points
        poly_pts = np.array([[
            (left_coords[0], max_y),      # Bottom-left
            (left_coords[1], min_y),      # Top-left
            (right_coords[1], min_y),     # Top-right
            (right_coords[0], max_y)      # Bottom-right
        ]], dtype=np.int32)
        
        # Create overlay
        line_img = np.zeros_like(image)
        color = DISPLAY_CONFIG['colors'].get('lane', (0, 255, 0))
        cv2.fillPoly(line_img, poly_pts, color)
        
        # Blend overlay with original image
        lane_image = cv2.addWeighted(image, 0.8, line_img, 0.5, 0.0)
        
        return lane_image
    
    def _fit_line(self, x_coords, y_coords, min_y, max_y):
        """
        Fit a linear polynomial to points and get X coordinates at min/max Y
        
        Args:
            x_coords: X coordinates of points
            y_coords: Y coordinates of points
            min_y: Minimum Y value
            max_y: Maximum Y value
            
        Returns:
            x_start: X coordinate at max_y (bottom)
            x_end: X coordinate at min_y (top)
        """
        if not x_coords or not y_coords:
            return 0, 0
        
        # Fit polynomial (degree 1 = line)
        try:
            poly = np.poly1d(np.polyfit(y_coords, x_coords, deg=1))
            x_start = int(poly(max_y))
            x_end = int(poly(min_y))
            return x_start, x_end
        except:
            return 0, 0
    
    def get_lane_angle(self):
        """
        Calculate the angle of the lane
        
        Returns:
            angle: Lane angle in degrees
        """
        if not self.left_line_x or not self.right_line_x:
            return 0
        
        # Calculate average slopes
        left_slope = self._calculate_slope(self.left_line_x, self.left_line_y)
        right_slope = self._calculate_slope(self.right_line_x, self.right_line_y)
        
        avg_slope = (left_slope + right_slope) / 2
        
        # Convert to angle
        angle = math.degrees(math.atan(avg_slope))
        return angle
    
    def _calculate_slope(self, x_coords, y_coords):
        """Calculate average slope from points"""
        if len(x_coords) < 2 or len(y_coords) < 2:
            return 0
        
        try:
            # Use first and last points
            slope = (y_coords[-1] - y_coords[0]) / (x_coords[-1] - x_coords[0])
            return slope
        except:
            return 0
