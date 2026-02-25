"""
MediaPipe Pose Detection Module
Real-time human pose estimation using Google's MediaPipe framework
"""

import cv2
import numpy as np
import mediapipe as mp
from typing import Dict, List, Tuple, Optional, Union
import time

class MediaPipePose:
    """
    MediaPipe Pose Detection wrapper for weightlifting analysis
    
    Features:
    - Real-time pose detection with 33 body landmarks
    - Confidence filtering and landmark smoothing
    - Coordinate normalization and extraction
    - Visualization utilities
    """
    
    def __init__(self, 
                 min_detection_confidence: float = 0.5,
                 min_tracking_confidence: float = 0.5,
                 model_complexity: int = 1,
                 smooth_landmarks: bool = True,
                 enable_segmentation: bool = False):
        """
        Initialize MediaPipe Pose detector
        
        Args:
            min_detection_confidence: Minimum confidence for pose detection
            min_tracking_confidence: Minimum confidence for pose tracking
            model_complexity: Model complexity (0=lite, 1=full, 2=heavy)
            smooth_landmarks: Enable landmark smoothing
            enable_segmentation: Enable pose segmentation
        """
        self.min_detection_confidence = min_detection_confidence
        self.min_tracking_confidence = min_tracking_confidence
        self.model_complexity = model_complexity
        self.smooth_landmarks = smooth_landmarks
        self.enable_segmentation = enable_segmentation
        
        # Initialize MediaPipe
        try:
            # Try new API first
            self.mp_pose = mp.solutions.pose
            self.mp_drawing = mp.solutions.drawing_utils
            self.mp_drawing_styles = mp.solutions.drawing_styles
        except AttributeError:
            # Fallback for different MediaPipe versions
            import mediapipe.python.solutions.pose as mp_pose
            import mediapipe.python.solutions.drawing_utils as mp_drawing
            import mediapipe.python.solutions.drawing_styles as mp_drawing_styles
            self.mp_pose = mp_pose
            self.mp_drawing = mp_drawing
            self.mp_drawing_styles = mp_drawing_styles
        
        # Initialize pose detector
        self.pose = self.mp_pose.Pose(
            min_detection_confidence=self.min_detection_confidence,
            min_tracking_confidence=self.min_tracking_confidence,
            model_complexity=self.model_complexity,
            smooth_landmarks=self.smooth_landmarks,
            enable_segmentation=self.enable_segmentation
        )
        
        # Landmark indices for key body parts
        self.landmark_indices = {
            # Head and face
            'nose': 0,
            'left_eye_inner': 1,
            'left_eye': 2,
            'left_eye_outer': 3,
            'right_eye_inner': 4,
            'right_eye': 5,
            'right_eye_outer': 6,
            'left_ear': 7,
            'right_ear': 8,
            'mouth_left': 9,
            'mouth_right': 10,
            
            # Upper body
            'left_shoulder': 11,
            'right_shoulder': 12,
            'left_elbow': 13,
            'right_elbow': 14,
            'left_wrist': 15,
            'right_wrist': 16,
            'left_pinky': 17,
            'right_pinky': 18,
            'left_index': 19,
            'right_index': 20,
            'left_thumb': 21,
            'right_thumb': 22,
            
            # Lower body
            'left_hip': 23,
            'right_hip': 24,
            'left_knee': 25,
            'right_knee': 26,
            'left_ankle': 27,
            'right_ankle': 28,
            'left_heel': 29,
            'right_heel': 30,
            'left_foot_index': 31,
            'right_foot_index': 32
        }
        
        # Key landmarks for weightlifting analysis
        self.key_landmarks = [
            'nose', 'left_shoulder', 'right_shoulder',
            'left_elbow', 'right_elbow', 'left_wrist', 'right_wrist',
            'left_hip', 'right_hip', 'left_knee', 'right_knee',
            'left_ankle', 'right_ankle'
        ]
        
        # Performance tracking
        self.fps_counter = []
        self.last_time = time.time()
    
    def process_frame(self, frame: np.ndarray) -> Dict:
        """
        Process a single frame and detect pose landmarks
        
        Args:
            frame: Input image frame (BGR format)
            
        Returns:
            Dictionary containing detection results
        """
        # Convert BGR to RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Process the frame
        results = self.pose.process(rgb_frame)
        
        # Calculate FPS
        current_time = time.time()
        fps = 1.0 / (current_time - self.last_time) if self.last_time else 0
        self.fps_counter.append(fps)
        if len(self.fps_counter) > 30:  # Keep last 30 frames
            self.fps_counter.pop(0)
        self.last_time = current_time
        
        return {
            'landmarks': results.pose_landmarks,
            'world_landmarks': results.pose_world_landmarks,
            'segmentation_mask': results.segmentation_mask if self.enable_segmentation else None,
            'fps': np.mean(self.fps_counter) if self.fps_counter else 0,
            'frame_shape': frame.shape
        }
    
    def extract_keypoints(self, landmarks) -> Dict[str, Tuple[float, float, float]]:
        """
        Extract keypoint coordinates from MediaPipe landmarks
        
        Args:
            landmarks: MediaPipe pose landmarks
            
        Returns:
            Dictionary of landmark coordinates {name: (x, y, visibility)}
        """
        if landmarks is None:
            return {}
        
        keypoints = {}
        for name, idx in self.landmark_indices.items():
            if idx < len(landmarks.landmark):
                landmark = landmarks.landmark[idx]
                keypoints[name] = (landmark.x, landmark.y, landmark.visibility)
        
        return keypoints
    
    def extract_normalized_keypoints(self, landmarks, frame_shape: Tuple[int, int, int]) -> Dict[str, Tuple[int, int, float]]:
        """
        Extract keypoints normalized to frame dimensions
        
        Args:
            landmarks: MediaPipe pose landmarks
            frame_shape: Shape of the input frame (height, width, channels)
            
        Returns:
            Dictionary of pixel coordinates {name: (x_pixel, y_pixel, visibility)}
        """
        if landmarks is None:
            return {}
        
        height, width = frame_shape[:2]
        keypoints = {}
        
        for name, idx in self.landmark_indices.items():
            if idx < len(landmarks.landmark):
                landmark = landmarks.landmark[idx]
                x_pixel = int(landmark.x * width)
                y_pixel = int(landmark.y * height)
                keypoints[name] = (x_pixel, y_pixel, landmark.visibility)
        
        return keypoints
    
    def draw_landmarks(self, frame: np.ndarray, landmarks, 
                      draw_connections: bool = True,
                      landmark_color: Tuple[int, int, int] = (0, 255, 0),
                      connection_color: Tuple[int, int, int] = (255, 0, 0)) -> np.ndarray:
        """
        Draw pose landmarks and connections on the frame
        
        Args:
            frame: Input frame
            landmarks: MediaPipe pose landmarks
            draw_connections: Whether to draw skeleton connections
            landmark_color: Color for landmark points (BGR)
            connection_color: Color for connections (BGR)
            
        Returns:
            Annotated frame
        """
        if landmarks is None:
            return frame
        
        annotated_frame = frame.copy()
        
        if draw_connections:
            # Draw pose connections
            self.mp_drawing.draw_landmarks(
                annotated_frame,
                landmarks,
                self.mp_pose.POSE_CONNECTIONS,
                landmark_drawing_spec=self.mp_drawing_styles.get_default_pose_landmarks_style()
            )
        else:
            # Draw only landmarks
            self.mp_drawing.draw_landmarks(
                annotated_frame,
                landmarks,
                None,
                landmark_drawing_spec=self.mp_drawing.DrawingSpec(
                    color=landmark_color, thickness=2, circle_radius=2
                )
            )
        
        return annotated_frame
    
    def draw_key_landmarks(self, frame: np.ndarray, landmarks) -> np.ndarray:
        """
        Draw only key landmarks relevant for weightlifting analysis
        
        Args:
            frame: Input frame
            landmarks: MediaPipe pose landmarks
            
        Returns:
            Annotated frame with key landmarks
        """
        if landmarks is None:
            return frame
        
        annotated_frame = frame.copy()
        keypoints = self.extract_normalized_keypoints(landmarks, frame.shape)
        
        # Colors for different body parts
        colors = {
            'head': (255, 0, 0),      # Blue
            'arms': (0, 255, 0),      # Green
            'torso': (0, 255, 255),   # Yellow
            'legs': (255, 0, 255)     # Magenta
        }
        
        # Define body part groups
        body_parts = {
            'head': ['nose'],
            'arms': ['left_shoulder', 'right_shoulder', 'left_elbow', 'right_elbow', 
                    'left_wrist', 'right_wrist'],
            'torso': ['left_hip', 'right_hip'],
            'legs': ['left_knee', 'right_knee', 'left_ankle', 'right_ankle']
        }
        
        # Draw landmarks by body part
        for part, landmarks_list in body_parts.items():
            color = colors[part]
            for landmark_name in landmarks_list:
                if landmark_name in keypoints:
                    x, y, visibility = keypoints[landmark_name]
                    if visibility > self.min_detection_confidence:
                        cv2.circle(annotated_frame, (x, y), 5, color, -1)
                        cv2.putText(annotated_frame, landmark_name.replace('_', ' '), 
                                  (x + 10, y), cv2.FONT_HERSHEY_SIMPLEX, 0.3, color, 1)
        
        return annotated_frame
    
    def get_pose_quality_score(self, landmarks) -> float:
        """
        Calculate pose detection quality score
        
        Args:
            landmarks: MediaPipe pose landmarks
            
        Returns:
            Quality score between 0 and 1
        """
        if landmarks is None:
            return 0.0
        
        keypoints = self.extract_keypoints(landmarks)
        
        # Check visibility of key landmarks
        key_visibilities = []
        for landmark_name in self.key_landmarks:
            if landmark_name in keypoints:
                _, _, visibility = keypoints[landmark_name]
                key_visibilities.append(visibility)
        
        if not key_visibilities:
            return 0.0
        
        return np.mean(key_visibilities)
    
    def is_pose_detected(self, landmarks, min_quality: float = 0.5) -> bool:
        """
        Check if a valid pose is detected
        
        Args:
            landmarks: MediaPipe pose landmarks
            min_quality: Minimum quality threshold
            
        Returns:
            True if pose is detected with sufficient quality
        """
        return self.get_pose_quality_score(landmarks) >= min_quality
    
    def test_webcam(self, camera_id: int = 0, window_name: str = "MediaPipe Pose Detection"):
        """
        Test pose detection using webcam
        
        Args:
            camera_id: Camera device ID
            window_name: OpenCV window name
        """
        cap = cv2.VideoCapture(camera_id)
        
        if not cap.isOpened():
            print(f"Error: Could not open camera {camera_id}")
            return
        
        print("Starting pose detection test...")
        print("Press 'q' to quit, 'k' to toggle key landmarks only, 's' to save screenshot")
        
        show_key_only = False
        
        try:
            while True:
                ret, frame = cap.read()
                if not ret:
                    print("Error: Could not read frame")
                    break
                
                # Process frame
                results = self.process_frame(frame)
                
                # Draw landmarks
                if show_key_only:
                    annotated_frame = self.draw_key_landmarks(frame, results['landmarks'])
                else:
                    annotated_frame = self.draw_landmarks(frame, results['landmarks'])
                
                # Add information overlay
                self._add_info_overlay(annotated_frame, results)
                
                # Display frame
                cv2.imshow(window_name, annotated_frame)
                
                # Handle key presses
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q'):
                    break
                elif key == ord('k'):
                    show_key_only = not show_key_only
                    print(f"Key landmarks only: {show_key_only}")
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
        """Add information overlay to the frame"""
        height, width = frame.shape[:2]
        
        # Background for text
        overlay = frame.copy()
        cv2.rectangle(overlay, (10, 10), (300, 120), (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.7, frame, 0.3, 0, frame)
        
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
        cv2.putText(frame, "Press 'q' to quit, 'k' for key landmarks", 
                   (20, height - 20), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)
    
    def process_video(self, video_path: str, output_path: Optional[str] = None) -> List[Dict]:
        """
        Process entire video and extract pose data
        
        Args:
            video_path: Path to input video
            output_path: Path to save annotated video (optional)
            
        Returns:
            List of pose data for each frame
        """
        cap = cv2.VideoCapture(video_path)
        
        if not cap.isOpened():
            raise ValueError(f"Could not open video: {video_path}")
        
        # Get video properties
        fps = int(cap.get(cv2.CAP_PROP_FPS))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        # Setup video writer if output path provided
        writer = None
        if output_path:
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            writer = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
        
        pose_data = []
        frame_count = 0
        
        print(f"Processing video: {video_path}")
        print(f"Total frames: {total_frames}")
        
        try:
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                
                # Process frame
                results = self.process_frame(frame)
                
                # Extract keypoints
                keypoints = self.extract_keypoints(results['landmarks'])
                
                # Store frame data
                frame_data = {
                    'frame_number': frame_count,
                    'keypoints': keypoints,
                    'pose_detected': results['landmarks'] is not None,
                    'quality_score': self.get_pose_quality_score(results['landmarks'])
                }
                pose_data.append(frame_data)
                
                # Write annotated frame if output specified
                if writer:
                    annotated_frame = self.draw_landmarks(frame, results['landmarks'])
                    writer.write(annotated_frame)
                
                # Progress update
                if frame_count % 100 == 0:
                    progress = (frame_count / total_frames) * 100
                    print(f"Progress: {progress:.1f}%")
                
                frame_count += 1
        
        finally:
            cap.release()
            if writer:
                writer.release()
        
        print(f"Video processing complete. Processed {frame_count} frames.")
        return pose_data
    
    def __del__(self):
        """Cleanup MediaPipe resources"""
        if hasattr(self, 'pose'):
            self.pose.close()

# Test and demonstration functions
def test_pose_detection():
    """Test pose detection with webcam"""
    print("Testing MediaPipe Pose Detection...")
    
    try:
        # Initialize pose detector
        pose_detector = MediaPipePose(
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5,
            model_complexity=1
        )
        
        print("Pose detector initialized successfully!")
        print("Starting webcam test...")
        
        # Test with webcam
        pose_detector.test_webcam()
        
    except Exception as e:
        print(f"Error during pose detection test: {e}")
        print("Make sure you have:")
        print("1. A working webcam")
        print("2. MediaPipe and OpenCV installed")
        print("3. Proper lighting for pose detection")

def demo_pose_analysis():
    """Demonstrate pose analysis capabilities"""
    print("MediaPipe Pose Analysis Demo")
    print("=" * 40)
    
    # Initialize detector
    pose_detector = MediaPipePose()
    
    # Print landmark information
    print(f"Total landmarks: {len(pose_detector.landmark_indices)}")
    print(f"Key landmarks for analysis: {len(pose_detector.key_landmarks)}")
    
    print("\nKey landmarks:")
    for landmark in pose_detector.key_landmarks:
        idx = pose_detector.landmark_indices[landmark]
        print(f"  {landmark}: index {idx}")
    
    print("\nStarting live demo...")
    pose_detector.test_webcam()

if __name__ == "__main__":
    # Run the test
    test_pose_detection()