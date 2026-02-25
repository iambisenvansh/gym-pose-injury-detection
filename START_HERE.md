# 🚀 START HERE - Your First Steps

## ✅ What You Have Now

You have a complete project structure with:
- ✅ MediaPipe pose detection code
- ✅ Angle calculation code
- ✅ LSTM model architectures
- ✅ Labeling tools
- ✅ Complete documentation

## 🎯 What To Do RIGHT NOW

### **Step 1: Test Your Setup (2 minutes)**

```bash
# Make sure you're in the project directory
cd gym-pose-injury-detection

# Activate virtual environment
env\Scripts\activate

# Test if everything works
python test_pose.py
```

**Expected Result:**
- ✅ All packages imported successfully
- ✅ Camera works (if you have one)
- ✅ Pose detection initialized

**If it works:** Continue to Step 2
**If it fails:** Check the error message and install missing packages

---

### **Step 2: Choose Your Path**

#### **Path A: You DON'T have videos yet**

1. **Collect videos** (10-20 videos minimum)
   - Record squat exercises (correct and incorrect form)
   - Save to: `data/raw/squat/`
   - Name them: `squat_01.mp4`, `squat_02.mp4`, etc.

2. **Come back** when you have videos

#### **Path B: You HAVE videos already**

Continue to Step 3 →

---

### **Step 3: Process Your Videos (10-30 minutes)**

```bash
# This converts videos into angle CSV files
python process_videos.py
```

**What happens:**
1. Script finds all videos in `data/raw/`
2. Extracts pose keypoints using MediaPipe
3. Calculates joint angles
4. Saves to `data/processed/angles/`

**Output:**
- `squat_angles_squat_01.csv`
- `squat_angles_squat_02.csv`
- etc.

---

### **Step 4: Read the Labeling Guide (5 minutes)**

```bash
# Open this file and read it
docs/STEP4_DATA_LABELING_GUIDE.md
```

**Key points to understand:**
- What labeling means
- Why it's needed
- How to decide correct vs incorrect
- What the LSTM will learn from your labels

---

### **Step 5: Label Your Data (30-60 minutes)**

```bash
# Start the interactive labeling tool
python tools/label_data.py
```

**What happens:**
1. Tool shows you angle analysis for each video
2. Asks you questions about form quality
3. Saves your answers to `data/annotations/labels.csv`

**Example:**
```
🏷️  LABELING: squat_angles_squat_01
==================================================
📊 ANGLE ANALYSIS
Knee angle min: 88° ✅ Good depth
Back angle max: 22° ✅ Good posture
==================================================

Form quality: 
  1. correct
  2. incorrect
Enter choice: 1

Injury risk:
  1. low
  2. medium  
  3. high
Enter choice: 1

✅ Labeled: squat_angles_squat_01.csv
```

**Goal:** Label at least 50 videos (more is better!)

---

### **Step 6: Check Your Progress**

```bash
# See labeling statistics
python analyze_labels.py
```

**Output:**
```
📊 LABEL ANALYSIS
==================================================
Total labeled samples: 25

✅ By Form Quality:
  correct: 12 (48.0%)
  incorrect: 13 (52.0%)
  ✅ Well-balanced dataset

💡 RECOMMENDATIONS
⚠️  You have 25 labeled samples
   Recommended: At least 50-100 for training
   Continue labeling: python tools/label_data.py
```

---

### **Step 7: When You Have 50+ Labels**

```bash
# You're ready for LSTM training!
# (We'll set this up when you reach this point)
```

---

## 📋 QUICK COMMAND REFERENCE

```bash
# Test setup
python test_pose.py

# Process videos
python process_videos.py

# Label data
python tools/label_data.py

# Check progress
python analyze_labels.py
```

---

## 🎯 YOUR IMMEDIATE NEXT COMMAND

**Run this now:**

```bash
python test_pose.py
```

This will tell you if everything is set up correctly!

---

## 📚 DOCUMENTATION

- **Complete labeling guide**: `docs/STEP4_DATA_LABELING_GUIDE.md`
- **Visual workflow**: `docs/COMPLETE_WORKFLOW_VISUAL_GUIDE.md`
- **How to run everything**: `HOW_TO_RUN.md`
- **Quick reference**: `README_LABELING.md`

---

## ❓ COMMON QUESTIONS

**Q: I don't have videos yet, what do I do?**
A: Record 10-20 squat videos (mix of correct and incorrect form), save to `data/raw/squat/`

**Q: How many videos do I need?**
A: Minimum 50, recommended 100+ for good results

**Q: Can I use existing videos from YouTube?**
A: Yes, but make sure you have permission and they show clear full-body movements

**Q: What if pose detection doesn't work on my videos?**
A: Check video quality, lighting, and make sure the person is fully visible

**Q: How long does labeling take?**
A: About 2-3 minutes per video, so 50 videos = ~2 hours

---

## ✅ CHECKLIST

- [ ] Activated virtual environment
- [ ] Ran `python test_pose.py` successfully
- [ ] Have videos in `data/raw/squat/` (or will collect them)
- [ ] Ran `python process_videos.py` (if you have videos)
- [ ] Read `docs/STEP4_DATA_LABELING_GUIDE.md`
- [ ] Started labeling with `python tools/label_data.py`
- [ ] Labeled at least 50 videos
- [ ] Checked progress with `python analyze_labels.py`

---

## 🆘 NEED HELP?

**If test_pose.py fails:**
```bash
# Install missing packages
pip install opencv-python mediapipe "numpy<2.0"
```

**If camera doesn't work:**
- Don't worry! You can still process videos
- Skip the webcam demo

**If you're confused about labeling:**
- Read: `docs/STEP4_DATA_LABELING_GUIDE.md`
- It explains everything step-by-step

---

## 🎉 YOU'RE READY!

**Your first command:**

```bash
python test_pose.py
```

**Then follow the steps above!**

Good luck! 🚀