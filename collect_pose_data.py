#!/usr/bin/env python3
"""
Pose Data Collection Script
Captures pose data from webcam and saves to CSV for AI training
"""

import cv2
import numpy as np
import pandas as pd
import os
import sys
import time
from datetime import datetime

# Add src to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from pose.mediapipe_pose import MediaPipePose
from features.angle_calculation import AngleCalculator

class PoseDataCollector:
    """Collects pose data and saves to CSV files"""
    
    def __init__(self, output_dir="data/processed/keypoints"):
        self.pose_detector = MediaPipePose()
        self.angle_calculator = AngleCalculator()
        self.output_dir = output_dir
        
        # Create output directory
        os.makedirs(output_dir, exist_ok=True)
        
        # Data storage
        self.pose_data = []
        self.angle_data = []
        
        # Recording state
        self.is_recording = False
        self.session_name = ""
        
    def start_recording(self, exercise_type="squat", participant_id="user1"):
        """Start recording pose data"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.session_name = f"{exercise_type}_{participant_id}_{timestamp}"
        self.is_recording = True
        self.pose_data = []
        self.angle_data = []
        
        print(f"🔴 Recording started: {self.session_name}")
        print("Press 'r' to stop recording")
    
    def stop_recording(self):
        """Stop recording and save data"""
        if not self.is_recording:
            return
        
        self.is_recording = False
        
        # Save pose keypoints
        if self.pose_data:
            pose_df = pd.DataFrame(self.pose_data)
            pose_file = os.path.join(self.output_dir, f"{self.session_name}_keypoints.csv")
            pose_df.to_csv(pose_file, index=False)
            print(f"💾 Pose data saved: {pose_file}")
            print(f"   Frames recorded: {len(self.pose_data)}")
        
        # Save angle data
        if self.angle_data:
            angle_df = pd.DataFrame(self.angle_data)
            angle_file = os.path.join(self.output_dir, f"{self.session_name}_angles.csv")
            angle_df.to_csv(angle_file, index=False)
            print(f"💾 Angle data saved: {angle_file}")
            print(f"   Frames recorded: {len(self.angle_data)}")
        
        print("⏹️  Recording stopped")
    
    def process_frame(self, frame, frame_number):
        """Process frame and collect data if recording"""
        # Detect pose
        results = self.pose_detector.process_frame(frame)
        
        # Extract keypoints
        keypoints = self.pose_detector.extract_keypoints(results['landmarks'])
        
        # Calculate angles
        angles = {}
        if keypoints:
            angles = self.angle_calculator.extract_squat_angles(keypoints)
        
        # Store data if recording
        if self.is_recording and results['landmarks'] is not None:
            # Store pose keypoints
            pose_row = {
                'frame': frame_number,
                'timestamp': time.time(),
                'session': self.session_name
            }
            
            # Add all keypoints to the row
            for landmark_name, (x, y, visibility) in keypoints.items():
                pose_row[f'{landmark_name}_x'] = x
                pose_row[f'{landmark_name}_y'] = y
                pose_row[f'{landmark_name}_visibility'] = visibility
            
            self.pose_data.append(pose_row)
            
            # Store angle data
            angle_row = {
                'frame': frame_number,
                'timestamp': time.time(),
                'session': self.session_name
            }
            angle_row.update(angles)
            self.angle_data.append(angle_row)
        
        return results, keypoints, angles
    
    def draw_recording_info(self, frame, frame_number, keypoints, angles):
        """Draw recording information on frame"""
        height, width = frame.shape[:2]
        
        # Recording status
        if self.is_recording:
            # Red recording indicator
            cv2.circle(frame, (30, 30), 10, (0, 0, 255), -1)
            cv2.putText(frame, "REC", (50, 35), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
            cv2.putText(frame, f"Frame: {len(self.pose_data)}", (50, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
            cv2.putText(frame, self.session_name, (50, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)
        else:
            cv2.putText(frame, "Press SPACE to start recording", (20, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        # Show joint angles if available
        if angles:
            y_offset = 120
            cv2.putText(frame, "Joint Angles:", (20, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1)
            for i, (angle_name, angle_value) in enumerate(angles.items()):
                y_pos = y_offset + 25 + (i * 20)
                cv2.putText(frame, f"{angle_name}: {angle_value:.1f}°", (20, y_pos), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 255), 1)
        
        # Instructions
        instructions = [
            "SPACE: Start/Stop recording",
            "Q: Quit",
            "S: Save screenshot"
        ]
        
        for i, instruction in enumerate(instructions):
            y_pos = height - 60 + (i * 20)
            cv2.putText(frame, instruction, (20, y_pos), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)
        
        return frame
    
    def run_collection(self, camera_id=0):
        """Run data collection from webcam"""
        cap = cv2.VideoCapture(camera_id)
        
        if not cap.isOpened():
            print(f"❌ Error: Could not open camera {camera_id}")
            return
        
        print("🎥 Pose Data Collection Started")
        print("=" * 50)
        print("Instructions:")
        print("  SPACE: Start/Stop recording")
        print("  Q: Quit")
        print("  S: Save screenshot")
        print("=" * 50)
        
        frame_number = 0
        
        try:
            while True:
                ret, frame = cap.read()
                if not ret:
                    print("❌ Error: Could not read frame")
                    break
                
                # Process frame
                results, keypoints, angles = self.process_frame(frame, frame_number)
                
                # Draw pose landmarks
                if results['landmarks'] is not None:
                    frame = self.pose_detector.draw_landmarks(frame, results['landmarks'])
                
                # Draw recording info
                frame = self.draw_recording_info(frame, frame_number, keypoints, angles)
                
                # Display frame
                cv2.imshow('Pose Data Collection', frame)
                
                # Handle key presses
                key = cv2.waitKey(1) & 0xFF
                
                if key == ord('q'):
                    break
                elif key == ord(' '):  # Space bar
                    if self.is_recording:
                        self.stop_recording()
                    else:
                        # Get exercise info from user
                        exercise = input("\nEnter exercise type (squat/deadlift): ").strip().lower()
                        if exercise not in ['squat', 'deadlift']:
                            exercise = 'squat'
                        
                        participant = input("Enter participant ID (e.g., user1): ").strip()
                        if not participant:
                            participant = 'user1'
                        
                        self.start_recording(exercise, participant)
                elif key == ord('s'):
                    # Save screenshot
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    screenshot_path = f"screenshot_{timestamp}.jpg"
                    cv2.imwrite(screenshot_path, frame)
                    print(f"📸 Screenshot saved: {screenshot_path}")
                
                frame_number += 1
        
        except KeyboardInterrupt:
            print("\n⏹️  Collection interrupted by user")
        
        finally:
            # Stop recording if still active
            if self.is_recording:
                self.stop_recording()
            
            cap.release()
            cv2.destroyAllWindows()
            print("🏁 Data collection completed")
    
    def list_collected_data(self):
        """List all collected data files"""
        print("\n📁 Collected Data Files:")
        print("=" * 40)
        
        if not os.path.exists(self.output_dir):
            print("No data directory found")
            return
        
        files = [f for f in os.listdir(self.output_dir) if f.endswith('.csv')]
        
        if not files:
            print("No CSV files found")
            return
        
        keypoint_files = [f for f in files if 'keypoints' in f]
        angle_files = [f for f in files if 'angles' in f]
        
        print(f"Keypoint files: {len(keypoint_files)}")
        for f in keypoint_files:
            print(f"  📊 {f}")
        
        print(f"\nAngle files: {len(angle_files)}")
        for f in angle_files:
            print(f"  📐 {f}")
    
    def preview_data(self, filename):
        """Preview collected data"""
        filepath = os.path.join(self.output_dir, filename)
        
        if not os.path.exists(filepath):
            print(f"❌ File not found: {filepath}")
            return
        
        try:
            df = pd.read_csv(filepath)
            print(f"\n📊 Data Preview: {filename}")
            print("=" * 50)
            print(f"Shape: {df.shape}")
            print(f"Columns: {list(df.columns)}")
            print("\nFirst 5 rows:")
            print(df.head())
            
            if 'angles' in filename:
                print("\nAngle Statistics:")
                numeric_cols = df.select_dtypes(include=[np.number]).columns
                print(df[numeric_cols].describe())
        
        except Exception as e:
            print(f"❌ Error reading file: {e}")

def main():
    """Main function"""
    collector = PoseDataCollector()
    
    print("🤖 AI Weightlifting Data Collector")
    print("=" * 50)
    
    while True:
        print("\nOptions:")
        print("1. Start data collection")
        print("2. List collected data")
        print("3. Preview data file")
        print("4. Quit")
        
        choice = input("\nEnter choice (1-4): ").strip()
        
        if choice == '1':
            collector.run_collection()
        elif choice == '2':
            collector.list_collected_data()
        elif choice == '3':
            collector.list_collected_data()
            filename = input("\nEnter filename to preview: ").strip()
            if filename:
                collector.preview_data(filename)
        elif choice == '4':
            break
        else:
            print("❌ Invalid choice")

if __name__ == "__main__":
    main()