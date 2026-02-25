"""
Simple MediaPipe Pose Detection Module
Compatible with different MediaPipe versions
"""

import cv2
import numpy as np
import time
from typing import Dict, List, Tuple, Optional

try:
    import mediapipe as mp
    # Try to access the solutions module
    if hasattr(mp, 'solutions'):
        mp_pose = mp.solutions.pose
        mp_drawing = mp.solutions.drawing_utils
        mp_drawing_styles = mp.solutions.drawing_styles
    else:
        # Alternative import for different MediaPipe versions
        from mediapipe.python.solutions import pose as mp_pose
        from mediapipe.python.solutions import drawing_utils as mp_drawing
        from mediapipe.python.solutions import drawing_styles as mp_drawing_styles
except ImportError as e:
    print(f"MediaPipe import error: {e}")
    mp_pose = None
    mp_drawing = None
    mp_drawing_styles = None

class SimpleMediaPipePose:
    """
    Simple MediaPipe Pose Detection wrapper
    """
    
    def __init__(self, 
                 min_detection_confidence: float = 0.5,
                 min_tracking_confidence: float = 0.5):
        """Initialize pose detector"""
        
        if mp_pose is None:
            raise ImportError("MediaPipe not properly installed")
        
        self.min_detection_confidence = min_detection_confidence
        self.min_tracking_confidence = min_tracking_confidence
        
        # Initialize pose detector
        try:
            self.pose = mp_pose.Pose(
                min_detection_confidence=self.min_detection_confidence,
                min_tracking_confidence=self.min_tracking_confidence,
                model_complexity=1
            )
        except Exception as e:
            print(f"Error initializing pose detector: {e}")
            # Try with minimal parameters
            self.pose = mp_pose.Pose()
        
        # Key landmark names and indices
        self.landmark_names = [
            'nose', 'left_eye_inner', 'left_eye', 'left_eye_outer',
            'right_eye_inner', 'right_eye', 'right_eye_outer',
            'left_ear', 'right_ear', 'mouth_left', 'mouth_right',
            'left_shoulder', 'right_shoulder', 'left_elbow', 'right_elbow',
            'left_wrist', 'right_wrist', 'left_pinky', 'right_pinky',
            'left_index', 'right_index', 'left_thumb', 'right_thumb',
            'left_hip', 'right_hip', 'left_knee', 'right_knee',
            'left_ankle', 'right_ankle', 'left_heel', 'right_heel',
            'left_foot_index', 'right_foot_index'
        ]
        
        # Performance tracking
        self.fps_counter = []
        self.last_time = time.time()
    
    def process_frame(self, frame: np.ndarray) -> Dict:
        """Process a single frame"""
        # Convert BGR to RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Process the frame
        results = self.pose.process(rgb_frame)
        
        # Calculate FPS
        current_time = time.time()
        fps = 1.0 / (current_time - self.last_time) if self.last_time else 0
        self.fps_counter.append(fps)
        if len(self.fps_counter) > 30:
            self.fps_counter.pop(0)
        self.last_time = current_time
        
        return {
            'landmarks': results.pose_landmarks,
            'fps': np.mean(self.fps_counter) if self.fps_counter else 0,
            'frame_shape': frame.shape
        }
    
    def extract_keypoints(self, landmarks) -> Dict[str, Tuple[float, float, float]]:
        """Extract keypoint coordinates"""
        if landmarks is None:
            return {}
        
        keypoints = {}
        for i, landmark in enumerate(landmarks.landmark):
            if i < len(self.landmark_names):
                name = self.landmark_names[i]
                keypoints[name] = (landmark.x, landmark.y, landmark.visibility)
        
        return keypoints
    
    def draw_landmarks(self, frame: np.ndarray, landmarks) -> np.ndarray:
        """Draw pose landmarks on frame"""
        if landmarks is None or mp_drawing is None:
            return frame
        
        annotated_frame = frame.copy()
        
        try:
            # Draw pose connections
            if hasattr(mp_pose, 'POSE_CONNECTIONS'):
                mp_drawing.draw_landmarks(
                    annotated_frame,
                    landmarks,
                    mp_pose.POSE_CONNECTIONS
                )
            else:
                # Just draw landmarks as points
                for landmark in landmarks.landmark:
                    x = int(landmark.x * frame.shape[1])
                    y = int(landmark.y * frame.shape[0])
                    cv2.circle(annotated_frame, (x, y), 3, (0, 255, 0), -1)
        except Exception as e:
            print(f"Drawing error: {e}")
            # Fallback: draw simple points
            for landmark in landmarks.landmark:
                x = int(landmark.x * frame.shape[1])
                y = int(landmark.y * frame.shape[0])
                cv2.circle(annotated_frame, (x, y), 3, (0, 255, 0), -1)
        
        return annotated_frame
    
    def get_pose_quality_score(self, landmarks) -> float:
        """Calculate pose quality score"""
        if landmarks is None:
            return 0.0
        
        # Calculate average visibility of key landmarks
        key_indices = [11, 12, 23, 24, 25, 26, 27, 28]  # shoulders, hips, knees, ankles
        visibilities = []
        
        for i in key_indices:
            if i < len(landmarks.landmark):
                visibilities.append(landmarks.landmark[i].visibility)
        
        return np.mean(visibilities) if visibilities else 0.0
    
    def test_webcam(self, camera_id: int = 0):
        """Test pose detection with webcam"""
        cap = cv2.VideoCapture(camera_id)
        
        if not cap.isOpened():
            print(f"Error: Could not open camera {camera_id}")
            return
        
        print("Starting pose detection...")
        print("Press 'q' to quit, 's' to save screenshot")
        
        try:
            while True:
                ret, frame = cap.read()
                if not ret:
                    print("Error: Could not read frame")
                    break
                
                # Process frame
                results = self.process_frame(frame)
                
                # Draw landmarks
                annotated_frame = self.draw_landmarks(frame, results['landmarks'])
                
                # Add info overlay
                self._add_info_overlay(annotated_frame, results)
                
                # Display frame
                cv2.imshow('MediaPipe Pose Detection', annotated_frame)
                
                # Handle key presses
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q'):
                    break
                elif key == ord('s'):
                    filename = f"pose_screenshot_{int(time.time())}.jpg"
                    cv2.imwrite(filename, annotated_frame)
                    print(f"Screenshot saved: {filename}")
        
        except KeyboardInterrupt:
            print("Interrupted by user")
        
        finally:
            cap.release()
            cv2.destroyAllWindows()
            print("Pose detection test completed")
    
    def _add_info_overlay(self, frame: np.ndarray, results: Dict):
        """Add information overlay"""
        height, width = frame.shape[:2]
        
        # Background for text
        cv2.rectangle(frame, (10, 10), (300, 100), (0, 0, 0), -1)
        
        # FPS
        fps_text = f"FPS: {results['fps']:.1f}"
        cv2.putText(frame, fps_text, (20, 35), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        
        # Pose detection status
        pose_detected = results['landmarks'] is not None
        status_text = "Pose: Detected" if pose_detected else "Pose: Not Detected"
        status_color = (0, 255, 0) if pose_detected else (0, 0, 255)
        cv2.putText(frame, status_text, (20, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.6, status_color, 2)
        
        # Quality score
        if pose_detected:
            quality = self.get_pose_quality_score(results['landmarks'])
            quality_text = f"Quality: {quality:.2f}"
            cv2.putText(frame, quality_text, (20, 85), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)
        
        # Instructions
        cv2.putText(frame, "Press 'q' to quit", 
                   (20, height - 20), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)

def test_simple_pose():
    """Test the simple pose detector"""
    print("Testing Simple MediaPipe Pose Detection...")
    
    try:
        # Initialize pose detector
        pose_detector = SimpleMediaPipePose()
        print("✅ Pose detector initialized successfully!")
        
        # Test with webcam
        pose_detector.test_webcam()
        
    except Exception as e:
        print(f"❌ Error: {e}")
        print("Make sure you have MediaPipe and OpenCV installed")

if __name__ == "__main__":
    test_simple_pose()