"""
Real-time Inference System
Live weightlifting form analysis using webcam input
"""

import cv2
import numpy as np
import torch
import mediapipe as mp
from collections import deque
import time
from typing import Dict, List, Tuple, Optional
import sys
import os

# Add parent directories to path
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from pose.mediapipe_pose import MediaPipePose
from features.angle_calculation import AngleCalculator
from models.lstm_model import WeightliftingLSTM

class RealTimeAnalyzer:
    """Real-time weightlifting form analyzer"""
    
    def __init__(self, 
                 model_path: str,
                 sequence_length: int = 60,
                 confidence_threshold: float = 0.7):
        """
        Initialize real-time analyzer
        
        Args:
            model_path: Path to trained model checkpoint
            sequence_length: Number of frames to analyze
            confidence_threshold: Minimum confidence for pose detection
        """
        self.sequence_length = sequence_length
        self.confidence_threshold = confidence_threshold
        
        # Initialize pose detector
        self.pose_detector = MediaPipePose()
        self.angle_calculator = AngleCalculator()
        
        # Load trained model
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.model = self.load_model(model_path)
        
        # Sequence buffer for temporal analysis
        self.angle_buffer = deque(maxlen=sequence_length)
        
        # Class labels
        self.form_labels = ['Good', 'Fair', 'Poor']
        self.injury_labels = ['Low Risk', 'High Risk']
        
        # Visualization colors
        self.colors = {
            'Good': (0, 255, 0),      # Green
            'Fair': (0, 255, 255),    # Yellow
            'Poor': (0, 0, 255),      # Red
            'Low Risk': (0, 255, 0),  # Green
            'High Risk': (0, 0, 255)  # Red
        }
        
        # Performance tracking
        self.fps_counter = deque(maxlen=30)
        self.last_time = time.time()
    
    def load_model(self, model_path: str) -> torch.nn.Module:
        """Load trained model from checkpoint"""
        checkpoint = torch.load(model_path, map_location=self.device)
        
        # Initialize model (adjust parameters based on your training)
        model = WeightliftingLSTM(
            input_size=6,  # Number of joint angles
            hidden_size=128,
            num_layers=2,
            num_classes=3
        )
        
        model.load_state_dict(checkpoint['model_state_dict'])
        model.to(self.device)
        model.eval()
        
        return model
    
    def process_frame(self, frame: np.ndarray) -> Tuple[np.ndarray, Dict]:
        """
        Process single frame and return annotated frame with predictions
        
        Args:
            frame: Input video frame
            
        Returns:
            annotated_frame: Frame with pose and predictions drawn
            results: Dictionary with predictions and confidence scores
        """
        # Detect pose
        pose_results = self.pose_detector.process_frame(frame)
        
        results = {
            'pose_detected': False,
            'form_prediction': None,
            'injury_prediction': None,
            'confidence': 0.0,
            'angles': {}
        }
        
        annotated_frame = frame.copy()
        
        if pose_results['landmarks'] is not None:
            results['pose_detected'] = True
            
            # Draw pose landmarks
            annotated_frame = self.pose_detector.draw_landmarks(
                annotated_frame, pose_results['landmarks']
            )
            
            # Calculate joint angles
            keypoints = self.pose_detector.extract_keypoints(pose_results['landmarks'])
            angles = self.angle_calculator.extract_squat_angles(keypoints)
            results['angles'] = angles
            
            # Add angles to buffer
            if len(angles) >= 6:  # Ensure we have enough angles
                angle_vector = [
                    angles.get('left_knee', 0),
                    angles.get('right_knee', 0),
                    angles.get('trunk_lean', 0),
                    angles.get('left_hip', 0),
                    angles.get('right_hip', 0),
                    angles.get('ankle_angle', 0)
                ]
                self.angle_buffer.append(angle_vector)
            
            # Make prediction if buffer is full
            if len(self.angle_buffer) == self.sequence_length:
                form_pred, injury_pred, confidence = self.predict_form()
                results['form_prediction'] = form_pred
                results['injury_prediction'] = injury_pred
                results['confidence'] = confidence
                
                # Draw predictions on frame
                annotated_frame = self.draw_predictions(
                    annotated_frame, form_pred, injury_pred, confidence
                )
            
            # Draw angle information
            annotated_frame = self.draw_angles(annotated_frame, angles)
        
        # Draw FPS and status
        annotated_frame = self.draw_status(annotated_frame, results)
        
        return annotated_frame, results
    
    def predict_form(self) -> Tuple[str, str, float]:
        """Make form and injury risk predictions"""
        # Convert buffer to tensor
        sequence = np.array(list(self.angle_buffer))
        sequence_tensor = torch.FloatTensor(sequence).unsqueeze(0).to(self.device)
        
        with torch.no_grad():
            form_output, injury_output = self.model(sequence_tensor)
            
            # Get probabilities
            form_probs = torch.softmax(form_output, dim=1)
            injury_probs = torch.softmax(injury_output, dim=1)
            
            # Get predictions
            form_pred_idx = torch.argmax(form_probs, dim=1).item()
            injury_pred_idx = torch.argmax(injury_probs, dim=1).item()
            
            # Get confidence (max probability)
            form_confidence = torch.max(form_probs).item()
            injury_confidence = torch.max(injury_probs).item()
            avg_confidence = (form_confidence + injury_confidence) / 2
            
            form_pred = self.form_labels[form_pred_idx]
            injury_pred = self.injury_labels[injury_pred_idx]
        
        return form_pred, injury_pred, avg_confidence
    
    def draw_predictions(self, 
                        frame: np.ndarray, 
                        form_pred: str, 
                        injury_pred: str, 
                        confidence: float) -> np.ndarray:
        """Draw prediction results on frame"""
        height, width = frame.shape[:2]
        
        # Form prediction
        form_color = self.colors[form_pred]
        cv2.rectangle(frame, (10, 10), (300, 80), (0, 0, 0), -1)
        cv2.putText(frame, f'Form: {form_pred}', (20, 35), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, form_color, 2)
        
        # Injury risk prediction
        injury_color = self.colors[injury_pred]
        cv2.putText(frame, f'Risk: {injury_pred}', (20, 60), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, injury_color, 2)
        
        # Confidence bar
        bar_width = int(200 * confidence)
        cv2.rectangle(frame, (320, 20), (320 + bar_width, 40), (0, 255, 0), -1)
        cv2.rectangle(frame, (320, 20), (520, 40), (255, 255, 255), 2)
        cv2.putText(frame, f'Conf: {confidence:.2f}', (320, 60), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        return frame
    
    def draw_angles(self, frame: np.ndarray, angles: Dict[str, float]) -> np.ndarray:
        """Draw joint angles on frame"""
        y_offset = 100
        for i, (angle_name, angle_value) in enumerate(angles.items()):
            text = f'{angle_name}: {angle_value:.1f}°'
            cv2.putText(frame, text, (10, y_offset + i * 25), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        return frame
    
    def draw_status(self, frame: np.ndarray, results: Dict) -> np.ndarray:
        """Draw system status information"""
        height, width = frame.shape[:2]
        
        # Calculate FPS
        current_time = time.time()
        fps = 1.0 / (current_time - self.last_time)
        self.fps_counter.append(fps)
        avg_fps = np.mean(self.fps_counter)
        self.last_time = current_time
        
        # Draw FPS
        cv2.putText(frame, f'FPS: {avg_fps:.1f}', (width - 120, 30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        # Draw pose detection status
        status_color = (0, 255, 0) if results['pose_detected'] else (0, 0, 255)
        status_text = 'Pose Detected' if results['pose_detected'] else 'No Pose'
        cv2.putText(frame, status_text, (width - 150, 60), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, status_color, 1)
        
        # Draw buffer status
        buffer_status = f'Buffer: {len(self.angle_buffer)}/{self.sequence_length}'
        cv2.putText(frame, buffer_status, (width - 150, 90), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        return frame
    
    def run_webcam(self, camera_id: int = 0):
        """Run real-time analysis using webcam"""
        cap = cv2.VideoCapture(camera_id)
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
        
        print("Starting real-time analysis...")
        print("Press 'q' to quit, 'r' to reset buffer")
        
        try:
            while True:
                ret, frame = cap.read()
                if not ret:
                    print("Failed to read from camera")
                    break
                
                # Process frame
                annotated_frame, results = self.process_frame(frame)
                
                # Display frame
                cv2.imshow('Weightlifting Form Analysis', annotated_frame)
                
                # Handle key presses
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q'):
                    break
                elif key == ord('r'):
                    self.angle_buffer.clear()
                    print("Buffer reset")
                
        except KeyboardInterrupt:
            print("Interrupted by user")
        
        finally:
            cap.release()
            cv2.destroyAllWindows()
    
    def analyze_video(self, video_path: str, output_path: Optional[str] = None):
        """Analyze pre-recorded video"""
        cap = cv2.VideoCapture(video_path)
        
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
        
        frame_count = 0
        results_log = []
        
        print(f"Analyzing video: {video_path}")
        print(f"Total frames: {total_frames}")
        
        try:
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                
                # Process frame
                annotated_frame, results = self.process_frame(frame)
                
                # Log results
                results['frame_number'] = frame_count
                results_log.append(results)
                
                # Write frame if output specified
                if writer:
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
        
        print(f"Analysis complete. Processed {frame_count} frames.")
        return results_log

def main():
    """Main function for testing"""
    # Example usage
    model_path = "experiments/checkpoints/lstm_best.pth"
    
    if not os.path.exists(model_path):
        print(f"Model not found at {model_path}")
        print("Please train a model first using src/training/train.py")
        return
    
    # Initialize analyzer
    analyzer = RealTimeAnalyzer(model_path)
    
    # Run webcam analysis
    analyzer.run_webcam()

if __name__ == "__main__":
    main()