# 🗂️ CHALLENGE TO FILE MAPPING
## Which Files Were Created/Modified for Each Challenge

---

## 📋 QUICK REFERENCE TABLE

| Challenge | Files Modified/Created | Purpose |
|-----------|----------------------|---------|
| NumPy Compatibility | `requirements.txt` | Version constraints |
| Windows Path Limit | System Registry | Enable long paths |
| Coordinate Mismatch | `src/features/angle_calculation.py` | Fixed 2D/3D issue |
| Labeling Confusion | `tools/label_data.py`, `data/annotations/labels.csv` | Labeling tool + data |
| Pose Detection Gaps | `process_videos.py`, `src/pose/mediapipe_pose.py` | Error handling |
| Small Dataset | `data/raw/squat/squat_01.mp4` | Data collection |
| Subjective Criteria | `docs/STEP4_DATA_LABELING_GUIDE.md` | Documentation |

---

## 🔍 DETAILED BREAKDOWN

### **CHALLENGE 1: NumPy Compatibility Issue**

**Files Modified:**

1. **`requirements.txt`** - Added version constraint
   ```txt
   numpy<2.0  # Fixed: MediaPipe compatibility
   mediapipe==0.10.9
   opencv-python==4.8.1.78
   ```

**Command Used:**
```bash
pip install "numpy<2.0"
pip install -r requirements.txt
```

**Evidence to Show Interviewer:**
- Open `requirements.txt` and point to numpy version
- Explain why version constraint was needed

---

### **CHALLENGE 2: Windows Long Path Limitation**

**Files Modified:**
- Windows Registry (system-level, not project file)

**Documentation Created:**
- Mentioned in `README.md` (system requirements section)

**Evidence to Show Interviewer:**
- Explain it was OS-level fix, not code fix
- Show awareness of deployment considerations

---

### **CHALLENGE 3: MediaPipe Coordinate System Mismatch**

**Files Modified:**

1. **`src/features/angle_calculation.py`** - Main fix

   **Before (Buggy Code):**
   ```python
   def calculate_angle(self, point1, point2, point3):
       p1 = np.array(point1)  # ❌ Error: point1 has 4 values (x,y,z,visibility)
       p2 = np.array(point2)
       p3 = np.array(point3)
   ```

   **After (Fixed Code):**
   ```python
   def calculate_angle(self, point1, point2, point3):
       # Take only x, y coordinates (ignore z and visibility)
       p1 = np.array(point1[:2])  # ✅ Only x, y
       p2 = np.array(point2[:2])
       p3 = np.array(point3[:2])
   ```

2. **`src/pose/mediapipe_pose.py`** - Pose detection
3. **`process_videos.py`** - Video processing pipeline

**Evidence to Show Interviewer:**
- Open `src/features/angle_calculation.py` line 28-30
- Point to `point1[:2]` - this is the fix
- Explain MediaPipe returns (x, y, z, visibility) but we only need (x, y)

---

### **CHALLENGE 4: Understanding Data Labeling**

**Files Created:**

1. **`tools/label_data.py`** - Interactive labeling tool
   - Prompts user for form quality
   - Saves labels to CSV
   - Handles multiple videos

2. **`data/annotations/labels.csv`** - Label storage
   ```csv
   sample_id,exercise,form_quality,injury_risk,knee_valgus,forward_lean
   squat_angles_squat_01,squat,correct,low,no,no
   ```

3. **`docs/STEP4_DATA_LABELING_GUIDE.md`** - Methodology documentation
   - Explains labeling process
   - Defines criteria
   - Provides examples

4. **`docs/LABELING_QUICK_REFERENCE.md`** - Quick reference guide

**Evidence to Show Interviewer:**
- Run: `python tools/label_data.py` (show the tool)
- Open: `data/annotations/labels.csv` (show labeled data)
- Open: `docs/STEP4_DATA_LABELING_GUIDE.md` (show methodology)

---

### **CHALLENGE 5: Pose Detection Failures**

**Files Modified:**

1. **`process_videos.py`** - Main processing script

   **Added Error Handling:**
   ```python
   if not results.pose_landmarks:
       print(f"⚠️ No pose detected in frame {frame_count}")
       continue  # Skip failed frames
   
   # Track detection rate
   detection_rate = (successful_frames / total_frames) * 100
   print(f"Pose detection rate: {detection_rate:.1f}%")
   ```

2. **`src/pose/mediapipe_pose.py`** - Pose detection module
   - Added validation checks
   - Returns None for failed detections

**Output Example:**
```
Processing: squat_01.mp4
⚠️ No pose detected in frame 45
⚠️ No pose detected in frame 127
...
Pose detection rate: 92.2% (413/449 frames)
✅ Saved: data/processed/angles/squat_angles_squat_01.csv
```

**Evidence to Show Interviewer:**
- Show console output with detection rate
- Explain 92.2% is acceptable (>80% threshold)
- Discuss future improvements (interpolation)

---

### **CHALLENGE 6: Small Dataset Size**

**Files Created/Modified:**

1. **`data/raw/squat/squat_01.mp4`** - First video collected
2. **`data/processed/angles/squat_angles_squat_01.csv`** - Processed angles
3. **`PROJECT_STATUS_TODO.md`** - Tracks data collection progress
4. **`WHAT_TO_DO_NEXT.md`** - Next steps guide

**Current Status:**
```
data/raw/squat/
├── squat_01.mp4  ✅ (1/50 videos)
└── .gitkeep

Need: 49 more videos
```

**Evidence to Show Interviewer:**
- Show `data/raw/squat/` folder (only 1 video)
- Open `PROJECT_STATUS_TODO.md` (shows 2% progress)
- Explain data collection strategy
- Discuss why 50+ videos needed for LSTM

---

### **CHALLENGE 7: Defining Objective Criteria**

**Files Created:**

1. **`docs/STEP4_DATA_LABELING_GUIDE.md`** - Biomechanical criteria
   ```markdown
   ## Correct Form Criteria:
   - Knee angle at bottom: 80-100° (good depth)
   - Back angle: < 30° (upright posture)
   - No knee valgus (knees aligned)
   - Symmetric movement (left ≈ right)
   ```

2. **`docs/LABELING_QUICK_REFERENCE.md`** - Quick reference
3. **`README_LABELING.md`** - Detailed labeling instructions

**Evidence to Show Interviewer:**
- Open `docs/STEP4_DATA_LABELING_GUIDE.md`
- Point to quantitative thresholds (80-100°, <30°, etc.)
- Explain these are research-based, not arbitrary

---

## 📊 FILE ORGANIZATION SUMMARY

### **Core Implementation Files:**
```
src/
├── features/
│   └── angle_calculation.py      ← Challenge 3: Fixed coordinate mismatch
├── pose/
│   └── mediapipe_pose.py         ← Challenge 5: Added error handling
└── models/
    ├── lstm_model.py             ← Ready for Challenge 6 (training)
    └── cnn_lstm_model.py         ← Alternative architecture

tools/
└── label_data.py                 ← Challenge 4: Labeling tool

process_videos.py                 ← Challenge 5: Video processing
requirements.txt                  ← Challenge 1: Version constraints
```

### **Data Files:**
```
data/
├── raw/squat/
│   └── squat_01.mp4              ← Challenge 6: Data collection
├── processed/angles/
│   └── squat_angles_squat_01.csv ← Challenge 3: Angle output
└── annotations/
    └── labels.csv                ← Challenge 4: Labels
```

### **Documentation Files:**
```
docs/
├── STEP4_DATA_LABELING_GUIDE.md  ← Challenge 4, 7: Methodology
├── LABELING_QUICK_REFERENCE.md   ← Challenge 7: Criteria
└── HOW_EXERCISE_DETECTION_WORKS.md

CHALLENGES_AND_SOLUTIONS.md       ← All challenges documented
PROJECT_STATUS_TODO.md            ← Progress tracking
WHAT_TO_DO_NEXT.md               ← Next steps
```

---

## 🎯 FOR INTERVIEW: FILE DEMONSTRATION SEQUENCE

### **Sequence 1: Show the Problem → Solution Flow**

1. **Start with requirements.txt**
   - "We had NumPy compatibility issues"
   - Point to `numpy<2.0` constraint

2. **Open angle_calculation.py**
   - "MediaPipe returns 3D coordinates"
   - Point to line 28: `point1[:2]`
   - "This extracts only x, y coordinates"

3. **Show process_videos.py output**
   - "We handle missing detections gracefully"
   - Show 92.2% detection rate

4. **Open labels.csv**
   - "We created structured labeling system"
   - Show one labeled example

5. **Show PROJECT_STATUS_TODO.md**
   - "We're tracking progress systematically"
   - Show 30% completion

### **Sequence 2: Show Code Quality**

1. **Error Handling** - `process_videos.py`
   ```python
   if not results.pose_landmarks:
       continue  # Graceful handling
   ```

2. **Modular Design** - `src/features/angle_calculation.py`
   ```python
   class AngleCalculator:  # Clean OOP design
   ```

3. **Documentation** - All `.md` files
   - Comprehensive guides
   - Clear explanations
   - Professional presentation

---

## 💡 INTERVIEW TALKING POINTS

### **When showing files, emphasize:**

1. **Problem-Solving Process:**
   - "I debugged by analyzing data shapes"
   - "I researched MediaPipe documentation"
   - "I implemented systematic error handling"

2. **Code Quality:**
   - "I used object-oriented design for modularity"
   - "I added comprehensive error handling"
   - "I documented all decisions"

3. **Professional Practices:**
   - "I tracked progress in PROJECT_STATUS_TODO.md"
   - "I created guides for reproducibility"
   - "I used version control (git)"

---

## ✅ CHECKLIST: Files to Show in Interview

- [ ] `requirements.txt` - Dependency management
- [ ] `src/features/angle_calculation.py` - Core algorithm fix
- [ ] `process_videos.py` - Video processing pipeline
- [ ] `tools/label_data.py` - Labeling tool
- [ ] `data/annotations/labels.csv` - Labeled data
- [ ] `data/processed/angles/squat_angles_squat_01.csv` - Processed output
- [ ] `docs/STEP4_DATA_LABELING_GUIDE.md` - Methodology
- [ ] `PROJECT_STATUS_TODO.md` - Progress tracking
- [ ] `CHALLENGES_AND_SOLUTIONS.md` - This document

---

## 🎓 SUMMARY FOR INTERVIEWER

**Question:** "Which files did you create/modify?"

**Answer:**
"I worked on multiple components:

**Core Implementation:**
- `src/features/angle_calculation.py` - Fixed MediaPipe coordinate mismatch
- `process_videos.py` - Video processing with error handling
- `tools/label_data.py` - Interactive labeling tool

**Data Management:**
- `requirements.txt` - Resolved dependency conflicts
- `data/annotations/labels.csv` - Structured label storage

**Documentation:**
- Created 7 comprehensive guides for methodology and reproducibility
- `CHALLENGES_AND_SOLUTIONS.md` documents all technical challenges

This demonstrates both technical implementation and professional documentation practices."

---

**Remember:** Show the files, explain the problem, demonstrate the solution!
