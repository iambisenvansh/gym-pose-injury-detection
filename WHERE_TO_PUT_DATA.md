# 📁 WHERE TO PUT YOUR DATA - Complete Guide

## 🎯 EXACT LOCATIONS FOR YOUR DATA

### **Your Project Structure:**
```
gym-pose-injury-detection/
├── data/
│   ├── raw/                    ← PUT YOUR VIDEOS HERE!
│   │   ├── squat/              ← Squat exercise videos
│   │   │   ├── squat_01.mp4   ← Your video files
│   │   │   ├── squat_02.mp4
│   │   │   ├── squat_03.mp4
│   │   │   └── ...
│   │   │
│   │   └── deadlift/           ← Deadlift exercise videos
│   │       ├── deadlift_01.mp4
│   │       ├── deadlift_02.mp4
│   │       └── ...
│   │
│   ├── processed/              ← AUTO-GENERATED (don't touch)
│   │   ├── keypoints/          ← Pose keypoints (auto-created)
│   │   └── angles/             ← Angle CSV files (auto-created)
│   │
│   └── annotations/            ← AUTO-GENERATED
│       └── labels.csv          ← Your labels (auto-created)
```

---

## 📹 STEP-BY-STEP: Where to Put Videos

### **Step 1: Navigate to the Raw Data Folder**

**Windows:**
```bash
# Open File Explorer
# Navigate to:
C:\Users\bisen\OneDrive\Desktop\gym-pose-injury-detection\data\raw\squat\
```

**Or using command line:**
```bash
cd data\raw\squat
explorer .
```

### **Step 2: Copy Your Videos Here**

**For Squat Videos:**
- Put them in: `data/raw/squat/`
- Name them: `squat_01.mp4`, `squat_02.mp4`, etc.

**For Deadlift Videos:**
- Put them in: `data/raw/deadlift/`
- Name them: `deadlift_01.mp4`, `deadlift_02.mp4`, etc.

---

## 🎥 VIDEO REQUIREMENTS

### **What Videos You Need:**

1. **Exercise Type**: Squat, Deadlift, or other gym exercises
2. **Duration**: 5-15 seconds per video (1 complete repetition)
3. **Quality**: Clear view of full body
4. **Lighting**: Good lighting (not too dark)
5. **Camera Angle**: Side view or front view (full body visible)
6. **Format**: MP4, AVI, or MOV

### **How Many Videos:**

- **Minimum**: 20 videos (10 correct form + 10 incorrect form)
- **Recommended**: 50-100 videos
- **Ideal**: 100+ videos

### **Mix of Forms:**

- ~50% Correct form (good technique)
- ~50% Incorrect form (various errors)

---

## 📥 HOW TO GET DATA (3 Options)

### **Option 1: Record Your Own Videos (Recommended)**

**What You Need:**
- Smartphone or webcam
- Good lighting
- Clear space to exercise

**How to Record:**

1. **Set up camera:**
   - Place camera 2-3 meters away
   - Side view or 45-degree angle
   - Make sure full body is visible

2. **Record exercises:**
   - Do 1 complete repetition per video
   - Record both correct and incorrect form
   - Keep videos 5-15 seconds each

3. **Transfer to computer:**
   - Copy videos from phone to computer
   - Put in `data/raw/squat/` folder

**Example:**
```
Record 20 squats:
- 10 with correct form
- 10 with common errors (knee valgus, forward lean, etc.)
```

---

### **Option 2: Download from YouTube**

**⚠️ Important:** Only use videos you have permission to use!

**How to Download:**

1. **Find suitable videos:**
   - Search: "squat form tutorial"
   - Search: "squat mistakes"
   - Look for clear, full-body views

2. **Download videos:**
   ```bash
   # Install youtube-dl or yt-dlp
   pip install yt-dlp
   
   # Download video
   yt-dlp -f "best[height<=720]" "VIDEO_URL" -o "squat_01.mp4"
   ```

3. **Move to data folder:**
   ```bash
   move squat_01.mp4 data\raw\squat\
   ```

**Good YouTube Channels:**
- AthleanX
- Jeff Nippard
- Squat University
- (Search for form tutorials and common mistakes)

---

### **Option 3: Use Public Datasets**

**Available Datasets:**

1. **Fitness Activity Recognition Dataset**
   - Search on Kaggle or Google Dataset Search
   - Look for "exercise form dataset"
   - Download and extract to `data/raw/`

2. **Create Your Own with Friends:**
   - Ask gym friends to record exercises
   - Mix of correct and incorrect form
   - Get consent for research use

---

## 🎬 EXAMPLE: Recording Your First Video

### **Using Smartphone:**

1. **Setup:**
   ```
   [Camera]  ←  2-3 meters  →  [You doing squat]
   
   Camera height: Waist level
   Angle: Side view (90 degrees)
   ```

2. **Record:**
   - Start recording
   - Do 1 complete squat (down and up)
   - Stop recording
   - Save as `squat_01.mp4`

3. **Transfer:**
   - Connect phone to computer
   - Copy video to: `data/raw/squat/squat_01.mp4`

4. **Repeat:**
   - Record 19 more videos
   - Mix correct and incorrect form

---

## 📂 AFTER YOU ADD VIDEOS

### **Check Your Files:**

```bash
# List your videos
dir data\raw\squat

# Should show:
# squat_01.mp4
# squat_02.mp4
# squat_03.mp4
# ...
```

### **Process Videos:**

```bash
# Convert videos to angle data
python process_videos.py
```

**What Happens:**
1. Script reads videos from `data/raw/squat/`
2. Extracts pose keypoints
3. Calculates angles
4. Saves to `data/processed/angles/`

**Output:**
```
data/processed/angles/
├── squat_angles_squat_01.csv
├── squat_angles_squat_02.csv
├── squat_angles_squat_03.csv
└── ...
```

---

## 🎯 QUICK START (No Data Yet)

### **Option A: Test with Webcam First**

```bash
# Test pose detection with your webcam
python test_pose.py

# When prompted, type 'y' to run live demo
# This lets you see if pose detection works
```

### **Option B: Record Sample Videos**

1. **Record 5 squat videos** (using phone)
2. **Transfer to computer**
3. **Put in** `data/raw/squat/`
4. **Run** `python process_videos.py`
5. **Check** if angle CSV files are created

---

## 📋 CHECKLIST: Getting Your Data Ready

- [ ] Created folders: `data/raw/squat/` and `data/raw/deadlift/`
- [ ] Decided how to get videos (record/download/dataset)
- [ ] Collected at least 10-20 videos
- [ ] Named videos properly (squat_01.mp4, squat_02.mp4, etc.)
- [ ] Copied videos to `data/raw/squat/` folder
- [ ] Verified videos are in correct location
- [ ] Ready to run `python process_videos.py`

---

## 🎥 VIDEO NAMING CONVENTION

### **Good Names:**
```
✅ squat_01.mp4
✅ squat_02.mp4
✅ squat_correct_01.mp4
✅ squat_incorrect_01.mp4
✅ deadlift_01.mp4
```

### **Bad Names:**
```
❌ VID_20240115_123456.mp4  (not descriptive)
❌ my video.mp4             (spaces in name)
❌ squat.mp4                (no number)
```

---

## 🆘 TROUBLESHOOTING

### **Problem: "No videos found"**

**Solution:**
```bash
# Check if videos are in correct location
dir data\raw\squat

# If empty, add videos there
```

### **Problem: "Cannot open video"**

**Solution:**
- Check video format (MP4, AVI, MOV)
- Try converting video format
- Check if video is corrupted

### **Problem: "Pose not detected"**

**Solution:**
- Check video quality
- Ensure full body is visible
- Improve lighting
- Try different camera angle

---

## 🎯 RECOMMENDED WORKFLOW

### **Day 1: Setup & Test**
```bash
1. python test_pose.py          # Test setup
2. Record 5 sample videos       # Test data
3. Put in data/raw/squat/       # Copy files
4. python process_videos.py     # Test processing
```

### **Day 2: Collect More Data**
```bash
1. Record 20-30 more videos     # Build dataset
2. Put in data/raw/squat/       # Copy files
3. python process_videos.py     # Process all
```

### **Day 3: Label Data**
```bash
1. python tools/label_data.py   # Start labeling
2. Label all videos             # Complete labels
3. python analyze_labels.py     # Check progress
```

---

## 📞 SUMMARY

**Where to put videos:**
```
data/raw/squat/squat_01.mp4
data/raw/squat/squat_02.mp4
data/raw/squat/squat_03.mp4
...
```

**How to get there:**
```bash
cd data\raw\squat
explorer .
```

**What to do after adding videos:**
```bash
python process_videos.py
```

---

## 🚀 YOUR NEXT STEPS

1. **Decide how to get videos** (record/download/dataset)
2. **Collect 10-20 videos** to start
3. **Put them in** `data/raw/squat/`
4. **Run** `python process_videos.py`
5. **Start labeling** with `python tools/label_data.py`

**Start with just 5-10 videos to test the workflow, then collect more!**

Good luck! 🎉