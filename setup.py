#!/usr/bin/env python3
"""
Setup script for Weightlifting Form Detection Project
Automates environment setup and dependency installation
"""

import subprocess
import sys
import os
from pathlib import Path

def run_command(command, description):
    """Run a command and handle errors"""
    print(f"\n🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed:")
        print(f"Error: {e.stderr}")
        return False

def check_python_version():
    """Check if Python version is compatible"""
    version = sys.version_info
    if version.major == 3 and version.minor >= 8:
        print(f"✅ Python {version.major}.{version.minor}.{version.micro} is compatible")
        return True
    else:
        print(f"❌ Python {version.major}.{version.minor}.{version.micro} is not compatible")
        print("Please install Python 3.8 or higher")
        return False

def create_virtual_environment():
    """Create and activate virtual environment"""
    if not os.path.exists("venv"):
        return run_command("python -m venv venv", "Creating virtual environment")
    else:
        print("✅ Virtual environment already exists")
        return True

def install_dependencies():
    """Install all required dependencies"""
    # Determine activation command based on OS
    if os.name == 'nt':  # Windows
        activate_cmd = "venv\\Scripts\\activate"
        pip_cmd = "venv\\Scripts\\pip"
    else:  # macOS/Linux
        activate_cmd = "source venv/bin/activate"
        pip_cmd = "venv/bin/pip"
    
    # Install requirements
    return run_command(f"{pip_cmd} install -r requirements.txt", "Installing dependencies")

def verify_installation():
    """Verify that key packages are installed correctly"""
    print("\n🔍 Verifying installation...")
    
    # Determine python command based on OS
    if os.name == 'nt':  # Windows
        python_cmd = "venv\\Scripts\\python"
    else:  # macOS/Linux
        python_cmd = "venv/bin/python"
    
    packages_to_check = [
        ("torch", "PyTorch"),
        ("cv2", "OpenCV"),
        ("mediapipe", "MediaPipe"),
        ("numpy", "NumPy"),
        ("pandas", "Pandas"),
        ("sklearn", "Scikit-learn")
    ]
    
    all_good = True
    for package, name in packages_to_check:
        try:
            result = subprocess.run(
                f'{python_cmd} -c "import {package}; print({package}.__version__)"',
                shell=True, check=True, capture_output=True, text=True
            )
            version = result.stdout.strip()
            print(f"✅ {name}: {version}")
        except subprocess.CalledProcessError:
            print(f"❌ {name}: Not installed or import failed")
            all_good = False
    
    return all_good

def setup_project_structure():
    """Create necessary project directories"""
    print("\n📁 Setting up project structure...")
    
    # Determine python command based on OS
    if os.name == 'nt':  # Windows
        python_cmd = "venv\\Scripts\\python"
    else:  # macOS/Linux
        python_cmd = "venv/bin/python"
    
    return run_command(
        f'{python_cmd} -c "from src.utils.config import Config; Config().create_directories()"',
        "Creating project directories"
    )

def main():
    """Main setup function"""
    print("🚀 Setting up Weightlifting Form Detection Project")
    print("=" * 50)
    
    # Check Python version
    if not check_python_version():
        return False
    
    # Create virtual environment
    if not create_virtual_environment():
        return False
    
    # Install dependencies
    if not install_dependencies():
        return False
    
    # Verify installation
    if not verify_installation():
        print("\n⚠️  Some packages failed to install. Please check the errors above.")
        return False
    
    # Setup project structure
    if not setup_project_structure():
        print("\n⚠️  Project structure setup failed. You can run this manually later.")
    
    print("\n🎉 Setup completed successfully!")
    print("\nNext steps:")
    print("1. Activate virtual environment:")
    if os.name == 'nt':  # Windows
        print("   venv\\Scripts\\activate")
    else:  # macOS/Linux
        print("   source venv/bin/activate")
    print("2. Open Jupyter notebook:")
    print("   jupyter notebook notebooks/data_analysis.ipynb")
    print("3. Test the setup:")
    print("   python run_pipeline.py --setup")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)