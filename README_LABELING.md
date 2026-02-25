# 🏷️ DATA LABELING - QUICK START GUIDE

## What You Have Now
- ✅ Videos of exercises (squat, deadlift)
- ✅ Extracted pose keypoints (MediaPipe)
- ✅ Calculated joint angles (CSV files)

## What You Need to Do
**Label each video as "correct" or "incorrect" form**

---

## 🚀 Quick Start (3 Steps)

### Step 1: Understand What Labeling Means
**Labeling = Teaching the computer what's correct vs incorrect**

- You watch a video
- You check the angle data
- You decide: "This is correct form" or "This is incorrect form"
- You save your decision in `labels.csv`

### Step 2: Use the Labeling Tool
```bash
python tools/label_data.py
```

The tool will:
1. Show you angle analysis
2. Ask you questions about form quality
3. Save your answers to `labels.csv`

### Step 3: Build Your Dataset
Label at least 50-100 videos:
- ~50% correct form
- ~50% incorrect form

---

## 📋 Labeling Criteria (Squat Example)

### ✅ CORRECT FORM
- Knee angle at bottom: 80-100°
- Back angle: < 30° (straight back)
- Knees aligned (no inward collapse)
- Symmetric movement (left ≈ right)
- Controlled movement

### ❌ INCORRECT FORM
- Knee valgus (knees cave inward) ⚠️ HIGH RISK
- Excessive forward lean (back > 45°) ⚠️ MEDIUM RISK
- Shallow squat (knee > 120°) ⚠️ LOW RISK
- Asymmetric movement ⚠️ MEDIUM RISK

---

## 📊 Example labels.csv

```csv
sample_id,exercise,form_quality,injury_risk,notes
squat_angles_01,squat,correct,low,perfect_form
squat_angles_02,squat,incorrect,high,knee_valgus
squat_angles_03,squat,correct,low,good_depth
squat_angles_04,squat,incorrect,medium,forward_lean
```

---

## 🎯 Why This Matters

**Without labels:**
- Computer sees numbers but doesn't know if they're good or bad
- Cannot train LSTM model

**With labels:**
- Computer learns: "This pattern = correct"
- Computer learns: "That pattern = incorrect"
- LSTM can predict form quality on new videos!

---

## 📚 Detailed Guides

1. **Complete explanation**: `docs/STEP4_DATA_LABELING_GUIDE.md`
2. **Visual workflow**: `docs/COMPLETE_WORKFLOW_VISUAL_GUIDE.md`
3. **Labeling tool**: `tools/label_data.py`

---

## ❓ Common Questions

**Q: Do I label every frame?**
A: No! Label the whole video (one label per video)

**Q: How many videos do I need to label?**
A: Minimum 50, recommended 100+

**Q: What if I'm not sure?**
A: Watch the video multiple times, check the angles, use biomechanical criteria

**Q: Can I automate this?**
A: Not recommended for beginners. Your expert judgment is crucial!

---

## 🎓 For Your Research Paper

**How to describe labeling in your paper:**

"Exercise videos were manually annotated by a certified fitness professional based on established biomechanical criteria. Each repetition was labeled as 'correct' or 'incorrect' form, with additional injury risk categorization (low/medium/high). Labeling criteria included joint angle thresholds, movement symmetry, and kinematic patterns consistent with proper exercise technique."

---

## ✅ Ready to Start?

1. Read: `docs/STEP4_DATA_LABELING_GUIDE.md`
2. Run: `python tools/label_data.py`
3. Label your videos!
4. Move to LSTM training once you have 50+ labeled examples

**Good luck! 🚀**