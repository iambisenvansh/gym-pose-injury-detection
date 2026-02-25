"""
Feature Engineering: Joint Angle Calculation
Calculates biomechanically relevant angles from pose keypoints
"""

import numpy as np
import pandas as pd
from typing import List, Tuple, Dict

class AngleCalculator:
    """Calculate joint angles from MediaPipe pose keypoints"""
    
    def __init__(self):
        # MediaPipe pose landmark indices
        self.landmarks = {
            'left_hip': 23,
            'left_knee': 25,
            'left_ankle': 27,
            'right_hip': 24,
            'right_knee': 26,
            'right_ankle': 28,
            'left_shoulder': 11,
            'right_shoulder': 12,
            'nose': 0
        }
    
    def calculate_angle(self, point1: Tuple[float, float], 
                       point2: Tuple[float, float], 
                       point3: Tuple[float, float]) -> float:
        """
        Calculate angle between three points
        point2 is the vertex of the angle
        """
        # Convert to numpy arrays and take only x, y coordinates (ignore z and visibility)
        p1 = np.array(point1[:2])
        p2 = np.array(point2[:2])
        p3 = np.array(point3[:2])
        
        # Calculate vectors
        v1 = p1 - p2
        v2 = p3 - p2
        
        # Calculate angle using dot product
        cos_angle = np.dot(v1, v2) / (np.linalg.norm(v1) * np.linalg.norm(v2))
        angle = np.arccos(np.clip(cos_angle, -1.0, 1.0))
        
        return np.degrees(angle)
    
    def extract_squat_angles(self, keypoints: Dict) -> Dict[str, float]:
        """Extract key angles for squat analysis"""
        angles = {}
        
        # Left knee angle (hip-knee-ankle)
        if all(key in keypoints for key in ['left_hip', 'left_knee', 'left_ankle']):
            angles['left_knee'] = self.calculate_angle(
                keypoints['left_hip'], 
                keypoints['left_knee'], 
                keypoints['left_ankle']
            )
        
        # Right knee angle
        if all(key in keypoints for key in ['right_hip', 'right_knee', 'right_ankle']):
            angles['right_knee'] = self.calculate_angle(
                keypoints['right_hip'], 
                keypoints['right_knee'], 
                keypoints['right_ankle']
            )
        
        # Trunk angle (vertical alignment)
        if all(key in keypoints for key in ['left_shoulder', 'left_hip']):
            # Calculate trunk lean from vertical
            shoulder = np.array(keypoints['left_shoulder'])
            hip = np.array(keypoints['left_hip'])
            vertical = np.array([hip[0], hip[1] - 100])  # Point directly above hip
            
            angles['trunk_lean'] = self.calculate_angle(shoulder, hip, vertical)
        
        return angles
    
    def process_video_sequence(self, keypoints_sequence: List[Dict]) -> pd.DataFrame:
        """Process entire video sequence and return angle time series"""
        angle_data = []
        
        for frame_idx, frame_keypoints in enumerate(keypoints_sequence):
            angles = self.extract_squat_angles(frame_keypoints)
            angles['frame'] = frame_idx
            angle_data.append(angles)
        
        return pd.DataFrame(angle_data)