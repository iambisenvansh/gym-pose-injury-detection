#!/usr/bin/env python3
"""
Minimal MediaPipe Pose Detection Test
Simple test to get pose detection working
"""

import cv2
import numpy as np
import time

def test_basic_imports():
    """Test basic imports"""
    print("Testing imports...")
    
    try:
        import cv2
        print(f"✅ OpenCV: {cv2.__version__}")
    except ImportError as e:
        print(f"❌ OpenCV: {e}")
        return False
    
    try:
        import numpy as np
        print(f"✅ NumPy: {np.__version__}")
    except ImportError as e:
        print(f"❌ NumPy: {e}")
        return False
    
    try:
        import mediapipe as mp
        print(f"✅ MediaPipe: {mp.__version__}")
        
        # Check what's available in MediaPipe
        print("MediaPipe modules:", [attr for attr in dir(mp) if not attr.startswith('_')])
        
        # Try to access solutions
        if hasattr(mp, 'solutions'):
            print("✅ MediaPipe solutions available")
            return True
        else:
            print("❌ MediaPipe solutions not available")
            return False
            
    except ImportError as e:
        print(f"❌ MediaPipe: {e}")
        return False

def test_pose_detection():
    """Test MediaPipe pose detection"""
    print("\nTesting pose detection...")
    
    try:
        import mediapipe as mp
        
        # Initialize MediaPipe pose
        mp_pose = mp.solutions.pose
        mp_drawing = mp.solutions.drawing_utils
        
        pose = mp_pose.Pose(
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        
        print("✅ Pose detector initialized")
        
        # Test with webcam
        cap = cv2.VideoCapture(0)
        
        if not cap.isOpened():
            print("❌ Cannot open camera")
            return False
        
        print("✅ Camera opened")
        print("Starting pose detection (press 'q' to quit)...")
        
        while True:
            ret, frame = cap.read()
            if not ret:
                print("❌ Cannot read frame")
                break
            
            # Convert BGR to RGB
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # Process frame
            results = pose.process(rgb_frame)
            
            # Draw landmarks
            if results.pose_landmarks:
                mp_drawing.draw_landmarks(
                    frame, results.pose_landmarks, mp_pose.POSE_CONNECTIONS
                )
                
                # Add status text
                cv2.putText(frame, "Pose Detected!", (10, 30), 
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            else:
                cv2.putText(frame, "No Pose", (10, 30), 
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
            
            # Show frame
            cv2.imshow('MediaPipe Pose', frame)
            
            # Check for quit
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        
        cap.release()
        cv2.destroyAllWindows()
        pose.close()
        
        print("✅ Pose detection test completed successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Pose detection failed: {e}")
        return False

def main():
    """Main test function"""
    print("🚀 Minimal MediaPipe Pose Test")
    print("=" * 40)
    
    # Test imports
    if not test_basic_imports():
        print("\n❌ Import test failed!")
        return False
    
    # Test pose detection
    if not test_pose_detection():
        print("\n❌ Pose detection test failed!")
        return False
    
    print("\n🎉 All tests passed!")
    print("MediaPipe pose detection is working!")
    return True

if __name__ == "__main__":
    success = main()
    
    if success:
        print("\n✅ Setup is working!")
        print("You can now use MediaPipe for pose detection.")
    else:
        print("\n❌ Setup needs fixing.")
        print("Check the error messages above.")