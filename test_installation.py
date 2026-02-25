#!/usr/bin/env python3
"""
Test script to verify installation of key packages
"""

def test_package(package_name, import_name=None):
    """Test if a package can be imported"""
    if import_name is None:
        import_name = package_name
    
    try:
        module = __import__(import_name)
        version = getattr(module, '__version__', 'Unknown')
        print(f"✅ {package_name}: {version}")
        return True
    except ImportError as e:
        print(f"❌ {package_name}: Not installed ({e})")
        return False
    except Exception as e:
        print(f"⚠️  {package_name}: Import error ({e})")
        return False

def main():
    """Test all required packages"""
    print("🔍 Testing Package Installation")
    print("=" * 40)
    
    packages = [
        ("NumPy", "numpy"),
        ("OpenCV", "cv2"),
        ("MediaPipe", "mediapipe"),
        ("PyTorch", "torch"),
        ("TorchVision", "torchvision"),
        ("Pandas", "pandas"),
        ("Matplotlib", "matplotlib"),
        ("Seaborn", "seaborn"),
        ("Scikit-learn", "sklearn"),
        ("PIL/Pillow", "PIL"),
        ("YAML", "yaml"),
    ]
    
    success_count = 0
    total_count = len(packages)
    
    for package_name, import_name in packages:
        if test_package(package_name, import_name):
            success_count += 1
    
    print("\n" + "=" * 40)
    print(f"📊 Results: {success_count}/{total_count} packages installed successfully")
    
    if success_count == total_count:
        print("🎉 All packages installed correctly!")
        print("\nNext steps:")
        print("1. Test pose detection: python -c \"from src.pose.mediapipe_pose import MediaPipePose; print('Pose detection ready!')\"")
        print("2. Open Jupyter: jupyter notebook notebooks/data_analysis.ipynb")
    else:
        print("⚠️  Some packages are missing. Please install them manually.")
        missing = total_count - success_count
        print(f"Missing: {missing} packages")
    
    return success_count == total_count

if __name__ == "__main__":
    main()