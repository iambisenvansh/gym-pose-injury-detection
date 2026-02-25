#!/usr/bin/env python3
"""
Test script for MediaPipe Pose Detection
Simple test to verify pose detection is working
"""

import sys
import os

# Add src to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

def test_imports():
    """Test if all required packages can be imported"""
    print("🔍 Testing package imports...")
    
    try:
        import cv2
        print(f"✅ OpenCV: {cv2.__version__}")
    except ImportError as e:
        print(f"❌ OpenCV: {e}")
        return False
    
    try:
        import mediapipe as mp
        print(f"✅ MediaPipe: {mp.__version__}")
    except ImportError as e:
        print(f"❌ MediaPipe: {e}")
        return False
    
    try:
        import numpy as np
        print(f"✅ NumPy: {np.__version__}")
    except ImportError as e:
        print(f"❌ NumPy: {e}")
        return False
    
    return True

def test_camera():
    """Test if camera is available"""
    print("\n📷 Testing camera access...")
    
    try:
        import cv2
        cap = cv2.VideoCapture(0)
        
        if cap.isOpened():
            ret, frame = cap.read()
            if ret:
                print("✅ Camera is working")
                print(f"   Frame shape: {frame.shape}")
                cap.release()
                return True
            else:
                print("❌ Camera opened but cannot read frames")
                cap.release()
                return False
        else:
            print("❌ Cannot open camera")
            return False
    
    except Exception as e:
        print(f"❌ Camera test failed: {e}")
        return False

def test_pose_detection():
    """Test MediaPipe pose detection"""
    print("\n🤖 Testing MediaPipe pose detection...")
    
    try:
        from pose.mediapipe_pose import MediaPipePose
        
        # Initialize pose detector
        pose_detector = MediaPipePose(
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5,
            model_complexity=1
        )
        
        print("✅ MediaPipe pose detector initialized successfully")
        
        # Test with a simple frame
        import cv2
        import numpy as np
        
        # Create a dummy frame
        dummy_frame = np.zeros((480, 640, 3), dtype=np.uint8)
        
        # Process the dummy frame
        results = pose_detector.process_frame(dummy_frame)
        
        print("✅ Frame processing works")
        print(f"   Landmarks detected: {results['landmarks'] is not None}")
        print(f"   FPS: {results['fps']:.1f}")
        
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False
    except Exception as e:
        print(f"❌ Pose detection test failed: {e}")
        return False

def run_live_demo():
    """Run live pose detection demo"""
    print("\n🎥 Starting live pose detection demo...")
    print("Instructions:")
    print("  - Press 'q' to quit")
    print("  - Press 'k' to toggle key landmarks only")
    print("  - Press 's' to save screenshot")
    print("  - Make sure you have good lighting")
    
    try:
        from pose.mediapipe_pose import MediaPipePose
        
        pose_detector = MediaPipePose()
        pose_detector.test_webcam()
        
    except KeyboardInterrupt:
        print("\n⏹️  Demo stopped by user")
    except Exception as e:
        print(f"❌ Demo failed: {e}")

def main():
    """Main test function"""
    print("🚀 MediaPipe Pose Detection Test")
    print("=" * 50)
    
    # Test imports
    if not test_imports():
        print("\n❌ Package import test failed!")
        print("Please install required packages:")
        print("  pip install opencv-python mediapipe numpy")
        return False
    
    # Test camera
    camera_ok = test_camera()
    if not camera_ok:
        print("\n⚠️  Camera test failed, but we can continue with other tests")
    
    # Test pose detection
    if not test_pose_detection():
        print("\n❌ Pose detection test failed!")
        return False
    
    print("\n🎉 All tests passed!")
    
    if camera_ok:
        response = input("\n🎥 Would you like to run the live demo? (y/n): ")
        if response.lower() in ['y', 'yes']:
            run_live_demo()
    else:
        print("\n⚠️  Skipping live demo due to camera issues")
    
    return True

if __name__ == "__main__":
    success = main()
    
    if success:
        print("\n✅ MediaPipe pose detection is ready!")
        print("\nNext steps:")
        print("1. Try the live demo: python test_pose.py")
        print("2. Explore the notebook: jupyter notebook notebooks/data_analysis.ipynb")
        print("3. Add your video data to data/raw/ folders")
    else:
        print("\n❌ Setup incomplete. Please fix the issues above.")
    
    sys.exit(0 if success else 1)