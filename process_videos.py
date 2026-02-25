#!/usr/bin/env python3
"""
Process Videos: Extract Pose Keypoints and Calculate Angles
Converts raw videos into angle CSV files ready for labeling
"""

import os
import sys
import cv2
import pandas as pd
import numpy as np
from pathlib import Path
from tqdm import tqdm

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from pose.mediapipe_pose import MediaPipePose
from features.angle_calculation import AngleCalculator

class VideoProcessor:
    """Process videos and extract angle data"""
    
    def __init__(self, raw_dir="data/raw", output_dir="data/processed/angles"):
        self.raw_dir = Path(raw_dir)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize pose detector and angle calculator
        self.pose_detector = MediaPipePose(
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5,
            model_complexity=1
        )
        self.angle_calculator = AngleCalculator()
    
    def find_videos(self):
        """Find all video files in raw directory"""
        video_extensions = ['.mp4', '.avi', '.mov', '.MP4', '.AVI', '.MOV']
        videos = []
        
        for ext in video_extensions:
            videos.extend(self.raw_dir.glob(f'**/*{ext}'))
        
        return sorted(videos)
    
    def process_video(self, video_path):
        """Process single video and extract angles"""
        print(f"\n{'='*60}")
        print(f"Processing: {video_path.name}")
        print(f"{'='*60}")
        
        # Open video
        cap = cv2.VideoCapture(str(video_path))
        
        if not cap.isOpened():
            print(f"❌ Could not open video: {video_path}")
            return None
        
        # Get video properties
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        fps = int(cap.get(cv2.CAP_PROP_FPS))
        
        print(f"Total frames: {total_frames}")
        print(f"FPS: {fps}")
        print(f"Duration: {total_frames/fps:.1f} seconds")
        
        # Process frames
        angle_data = []
        frame_count = 0
        
        with tqdm(total=total_frames, desc="Processing frames") as pbar:
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                
                # Detect pose
                results = self.pose_detector.process_frame(frame)
                
                if results['landmarks'] is not None:
                    # Extract keypoints
                    keypoints = self.pose_detector.extract_keypoints(results['landmarks'])
                    
                    # Calculate angles
                    angles = self.angle_calculator.extract_squat_angles(keypoints)
                    
                    # Add frame number
                    angles['frame'] = frame_count
                    angles['timestamp'] = frame_count / fps
                    
                    angle_data.append(angles)
                else:
                    # No pose detected, add empty row
                    angle_data.append({
                        'frame': frame_count,
                        'timestamp': frame_count / fps,
                        'left_knee': np.nan,
                        'right_knee': np.nan,
                        'trunk_lean': np.nan
                    })
                
                frame_count += 1
                pbar.update(1)
        
        cap.release()
        
        # Convert to DataFrame
        df = pd.DataFrame(angle_data)
        
        # Calculate statistics
        pose_detected_frames = df['left_knee'].notna().sum()
        detection_rate = (pose_detected_frames / len(df)) * 100
        
        print(f"\n📊 Statistics:")
        print(f"  Frames processed: {len(df)}")
        print(f"  Pose detected: {pose_detected_frames} ({detection_rate:.1f}%)")
        
        if detection_rate < 50:
            print(f"  ⚠️  Low detection rate! Check video quality and lighting")
        else:
            print(f"  ✅ Good detection rate")
        
        return df
    
    def save_angles(self, df, video_path):
        """Save angle data to CSV"""
        # Create output filename
        exercise_type = video_path.parent.name  # squat, deadlift, etc.
        video_name = video_path.stem
        output_name = f"{exercise_type}_angles_{video_name}.csv"
        output_path = self.output_dir / output_name
        
        # Save to CSV
        df.to_csv(output_path, index=False)
        print(f"✅ Saved: {output_path}")
        
        return output_path
    
    def process_all_videos(self):
        """Process all videos in raw directory"""
        print("🎬 VIDEO PROCESSING PIPELINE")
        print("="*60)
        
        # Find videos
        videos = self.find_videos()
        
        if not videos:
            print(f"❌ No videos found in {self.raw_dir}")
            print(f"\nPlease add videos to:")
            print(f"  - {self.raw_dir}/squat/")
            print(f"  - {self.raw_dir}/deadlift/")
            return
        
        print(f"Found {len(videos)} videos:")
        for i, video in enumerate(videos, 1):
            print(f"  {i}. {video.relative_to(self.raw_dir)}")
        
        # Ask for confirmation
        response = input(f"\n🚀 Process all {len(videos)} videos? (y/n): ").strip().lower()
        if response not in ['y', 'yes']:
            print("Processing cancelled")
            return
        
        # Process each video
        successful = 0
        failed = 0
        
        for i, video_path in enumerate(videos, 1):
            print(f"\n{'#'*60}")
            print(f"Video {i}/{len(videos)}")
            print(f"{'#'*60}")
            
            try:
                # Process video
                df = self.process_video(video_path)
                
                if df is not None and len(df) > 0:
                    # Save angles
                    output_path = self.save_angles(df, video_path)
                    successful += 1
                else:
                    print(f"❌ Failed to process: {video_path.name}")
                    failed += 1
                
            except KeyboardInterrupt:
                print("\n\n⏸️  Processing interrupted by user")
                break
            except Exception as e:
                print(f"❌ Error processing {video_path.name}: {e}")
                failed += 1
        
        # Summary
        print(f"\n{'='*60}")
        print("🎉 PROCESSING COMPLETE")
        print(f"{'='*60}")
        print(f"✅ Successful: {successful}")
        print(f"❌ Failed: {failed}")
        print(f"📁 Output directory: {self.output_dir}")
        
        if successful > 0:
            print(f"\n🎯 Next step: Label your data")
            print(f"Run: python tools/label_data.py")

def main():
    """Main function"""
    print("🎬 VIDEO TO ANGLES PROCESSOR")
    print("="*60)
    print("This script converts videos into angle CSV files")
    print("="*60)
    
    # Initialize processor
    processor = VideoProcessor()
    
    # Process all videos
    processor.process_all_videos()

if __name__ == "__main__":
    main()