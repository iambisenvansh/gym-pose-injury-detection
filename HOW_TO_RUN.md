# 🚀 HOW TO RUN - COMPLETE GUIDE

## 📋 CURRENT STATUS CHECK

Before running anything, let's check what you have:

```bash
# Check if you're in the right directory
pwd
# Should show: .../gym-pose-injury-detection

# Check if virtual environment is activated
# You should see (env) or (venv) at the start of your command prompt
```

---

## 🎯 STEP-BY-STEP EXECUTION GUIDE

### **PHASE 1: Setup & Testing (Do This First!)**

#### 1.1 Activate Virtual Environment
```bash
# Windows:
env\Scripts\activate

# You should see (env) appear in your prompt
```

#### 1.2 Test MediaPipe Pose Detection
```bash
# Test if pose detection works
python test_pose.py
```

**Expected Output:**
```
🚀 MediaPipe Pose Detection Test
==================================================
🔍 Testing package imports...
✅ OpenCV: 4.13.0
✅ MediaPipe: 0.10.x
✅ NumPy: 1.26.4

📷 Testing camera access...
✅ Camera is working

🤖 Testing MediaPipe pose detection...
✅ MediaPipe pose detector initialized successfully
✅ Frame processing works

🎉 All tests passed!

🎥 Would you like to run the live demo? (y/n):
```

**If you type 'y':**
- Your webcam will open
- You'll see yourself with skeleton overlay
- Press 'q' to quit
- Press 'k' to toggle key landmarks only
- Press 's' to save screenshot

---

### **PHASE 2: Process Your Videos**

#### 2.1 Add Your Videos
```bash
# Put your squat videos in:
data/raw/squat/

# Put your deadlift videos in:
data/raw/deadlift/

# Example:
# data/raw/squat/squat_video_01.mp4
# data/raw/squat/squat_video_02.mp4
# data/raw/deadlift/deadlift_video_01.mp4
```

#### 2.2 Process Videos to Extract Angles

Create a simple processing script:

```bash
# Create process_videos.py
python process_videos.py
```

I'll create this script for you now...

---

### **PHASE 3: Label Your Data**

#### 3.1 Read the Labeling Guide (5 minutes)
```bash
# Open in your text editor or browser
docs/STEP4_DATA_LABELING_GUIDE.md
```

#### 3.2 Run the Labeling Tool
```bash
# Start interactive labeling
python tools/label_data.py
```

**What happens:**
1. Tool finds your angle CSV files
2. Shows you angle analysis for each video
3. Asks you questions about form quality
4. Saves your answers to `data/annotations/labels.csv`

**Example Session:**
```
🏷️  INTERACTIVE DATA LABELING TOOL
==================================================

📊 Status:
  Labeled: 0
  Unlabeled: 10
  Total: 10

📁 Unlabeled files:
  1. squat_angles_01.csv
  2. squat_angles_02.csv
  ...

🚀 Start labeling? (y/n): y

============================================================
Progress: 1/10
============================================================

🏷️  LABELING: squat_angles_01
==================================================
📊 ANGLE ANALYSIS
==================================================
Total Frames: 300
Duration: 10.0 seconds

🦵 Knee Angle:
  Min: 88.0° (deepest point)
  ✅ Good depth (80-120°)

🏋️ Back Angle:
  Max: 22.0° (maximum forward lean)
  ✅ Good back position (< 30°)

==================================================

📝 LABELING QUESTIONS:
Exercise type:
  1. squat
  2. deadlift
  3. bench_press
  4. other
Enter choice (default: squat): 1

Form quality:
  1. correct
  2. incorrect
Enter choice: 1

Injury risk level:
  1. low
  2. medium
  3. high
Enter choice: 1

🔍 SPECIFIC ISSUES (answer yes/no):
Knee valgus (knees cave inward)?:
  1. yes
  2. no
Enter choice (default: no): 2

Excessive forward lean?:
  1. yes
  2. no
Enter choice (default: no): 2

Insufficient depth?:
  1. yes
  2. no
Enter choice (default: no): 2

Left/right asymmetry?:
  1. yes
  2. no
Enter choice (default: no): 2

📌 Additional notes (optional): perfect form

Your name/ID (optional): expert_1

✅ Labeled: squat_angles_01.csv

➡️  Continue to next file? (y/n/q to quit): y
```

---

### **PHASE 4: Verify Your Labels**

#### 4.1 Check Your Labels File
```bash
# Open and review
data/annotations/labels.csv
```

**Should look like:**
```csv
sample_id,exercise,form_quality,injury_risk,knee_valgus,forward_lean,depth_issue,asymmetry,knee_angle_min,back_angle_max,notes,annotator,date
squat_angles_01,squat,correct,low,no,no,no,no,88.0,22.0,perfect_form,expert_1,2024-01-15
squat_angles_02,squat,incorrect,high,yes,no,no,no,125.0,28.0,knee_valgus,expert_1,2024-01-15
```

#### 4.2 Check Label Statistics
```bash
# Run analysis script
python analyze_labels.py
```

---

### **PHASE 5: Prepare for LSTM Training (After Labeling)**

#### 5.1 Split Your Data
```bash
# Split into train/validation/test sets
python prepare_lstm_data.py
```

#### 5.2 Train LSTM Model
```bash
# Start training
python src/training/train.py
```

---

## 🎯 QUICK COMMAND REFERENCE

### **Daily Workflow:**

```bash
# 1. Activate environment
env\Scripts\activate

# 2. Test pose detection (optional)
python test_pose.py

# 3. Process new videos (if you have new videos)
python process_videos.py

# 4. Label data
python tools/label_data.py

# 5. Check progress
python analyze_labels.py
```

---

## 📊 WHAT TO RUN RIGHT NOW

Based on where you are, here's what to do:

### **Option A: You DON'T have angle CSV files yet**

```bash
# 1. Activate environment
env\Scripts\activate

# 2. Test pose detection
python test_pose.py

# 3. Add your videos to data/raw/squat/ and data/raw/deadlift/

# 4. Process videos (I'll create this script for you)
python process_videos.py
```

### **Option B: You ALREADY have angle CSV files**

```bash
# 1. Activate environment
env\Scripts\activate

# 2. Read the labeling guide
# Open: docs/STEP4_DATA_LABELING_GUIDE.md

# 3. Start labeling
python tools/label_data.py
```

---

## 🛠️ TROUBLESHOOTING

### **Problem: "No module named 'cv2'"**
```bash
pip install opencv-python
```

### **Problem: "No module named 'mediapipe'"**
```bash
pip install mediapipe
pip install "numpy<2.0"  # Fix compatibility
```

### **Problem: "Camera not found"**
```bash
# Try different camera ID
python -c "import cv2; cap = cv2.VideoCapture(0); print('Camera 0:', cap.isOpened())"
```

### **Problem: "No angle CSV files found"**
```bash
# Check if files exist
dir data\processed\angles

# If empty, you need to process videos first
python process_videos.py
```

---

## ✅ CHECKLIST: What to Do Now

- [ ] Activate virtual environment (`env\Scripts\activate`)
- [ ] Run test script (`python test_pose.py`)
- [ ] Add your videos to `data/raw/squat/` and `data/raw/deadlift/`
- [ ] Process videos to get angle CSV files
- [ ] Read labeling guide (`docs/STEP4_DATA_LABELING_GUIDE.md`)
- [ ] Run labeling tool (`python tools/label_data.py`)
- [ ] Label at least 50 videos
- [ ] Verify labels in `data/annotations/labels.csv`

---

## 🎯 YOUR NEXT COMMAND

**If you haven't tested pose detection yet:**
```bash
python test_pose.py
```

**If pose detection works and you have videos:**
```bash
python tools/label_data.py
```

**If you need to process videos first:**
```bash
# I'll create process_videos.py for you
python process_videos.py
```

---

## 📞 NEED HELP?

**Common Questions:**

**Q: Which command do I run first?**
A: `python test_pose.py` - This tests if everything is installed correctly

**Q: I don't have angle CSV files yet, what do I do?**
A: You need to process your videos first. I'll create a script for you.

**Q: How do I know if labeling is working?**
A: Check `data/annotations/labels.csv` - it should have rows added after each label

**Q: Can I stop labeling and continue later?**
A: Yes! The tool saves after each label. Just run it again to continue.

---

**Ready? Start with:** `python test_pose.py` 🚀