# STEP 4: DATA LABELING GUIDE
## Complete Beginner-Friendly Explanation

---

## 🎯 WHAT IS LABELING?

### Simple Definition
**Labeling = Telling the computer what is "correct" and what is "incorrect"**

Think of it like teaching a child:
- You show them a picture of a cat → You say "This is a CAT" ✅
- You show them a picture of a dog → You say "This is a DOG" ✅
- The child learns by seeing many labeled examples

In your project:
- You show the computer angle data from a squat video → You say "This is CORRECT FORM" ✅
- You show angle data from another squat → You say "This is INCORRECT FORM" ❌
- The LSTM learns patterns by seeing many labeled examples

---

## 🤔 WHY IS LABELING REQUIRED?

### Without Labels (What you have now):
```
squat_angles_01.csv:
frame, knee_angle, hip_angle, back_angle
1,     180,        170,       5
2,     175,        165,       8
3,     160,        150,       12
...
```
**Problem**: Computer sees numbers but doesn't know if this is good or bad form!

### With Labels (What you need):
```
labels.csv:
video_id,        exercise, form_quality, injury_risk
squat_angles_01, squat,    correct,      low
squat_angles_02, squat,    incorrect,    high
```
**Solution**: Now computer knows which patterns = correct, which = incorrect!

---

## 📹 VIDEO → ANGLES → LABELS (Complete Flow)

### Example: One Squat Video

#### STEP 1: Original Video
```
squat_video_01.mp4
- Duration: 10 seconds
- Contains: 1 complete squat repetition
- Person performs squat with good form
```

#### STEP 2: MediaPipe Extracts Keypoints
```
Frame 1: nose(x,y), left_knee(x,y), right_knee(x,y), ...
Frame 2: nose(x,y), left_knee(x,y), right_knee(x,y), ...
...
Frame 300: nose(x,y), left_knee(x,y), right_knee(x,y), ...
```

#### STEP 3: Calculate Angles from Keypoints
```
squat_angles_01.csv:
frame, knee_angle, hip_angle, back_angle, ankle_angle
1,     180,        170,       5,         90
2,     178,        168,       6,         89
3,     175,        165,       8,         88
...
150,   90,         85,        25,        70  ← Bottom of squat
...
300,   180,        170,       5,         90  ← Back to standing
```

#### STEP 4: YOU Watch Video and Label It
**You watch the video and decide:**
- ✅ Knees stayed aligned (didn't cave inward)
- ✅ Back stayed straight (no excessive forward lean)
- ✅ Depth was good (hips below knees)
- ✅ Movement was controlled

**Your decision: CORRECT FORM**

#### STEP 5: Store Your Decision in labels.csv
```
labels.csv:
sample_id,       exercise, form_quality, injury_risk, notes
squat_angles_01, squat,    correct,      low,         good_depth_aligned_knees
```

---

## 🎬 WHAT ARE YOU LABELING?

### ❌ NOT Frame-by-Frame (Too Complex)
```
DON'T DO THIS:
frame, label
1,     correct
2,     correct
3,     correct
...
300,   correct
```
**Why not?** Too much work! 300 frames × 100 videos = 30,000 labels 😱

### ✅ YES - Whole Repetition (Recommended)
```
DO THIS:
video_id,        label
squat_angles_01, correct
squat_angles_02, incorrect
squat_angles_03, correct
```
**Why?** Simple! 1 label per video. 100 videos = 100 labels 😊

---

## 📊 HOW TO DECIDE "CORRECT" vs "INCORRECT"

### Biomechanical Criteria for Squat

#### ✅ CORRECT FORM Indicators:
1. **Knee Angle at Bottom**: 80-100 degrees
2. **Back Angle**: Less than 30 degrees forward lean
3. **Hip Depth**: Hip joint below knee joint
4. **Knee Alignment**: Knees track over toes (no valgus)
5. **Symmetry**: Left and right sides similar

#### ❌ INCORRECT FORM Indicators:
1. **Knee Valgus**: Knees cave inward (dangerous!)
2. **Excessive Forward Lean**: Back angle > 45 degrees
3. **Insufficient Depth**: Knee angle > 120 degrees at bottom
4. **Asymmetry**: Left knee 90°, right knee 110° (imbalance)
5. **Loss of Control**: Jerky movements, sudden angle changes

### Example Decision Process

**Video: squat_angles_01.csv**

Look at the angle data:
```
At bottom of squat (frame 150):
- knee_angle: 90° ✅ (Good depth)
- back_angle: 25° ✅ (Straight back)
- left_knee: 90°, right_knee: 92° ✅ (Symmetric)
```

**Decision: CORRECT FORM, LOW INJURY RISK**

**Video: squat_angles_02.csv**

Look at the angle data:
```
At bottom of squat (frame 145):
- knee_angle: 130° ❌ (Too shallow)
- back_angle: 50° ❌ (Too much forward lean)
- left_knee: 130°, right_knee: 110° ❌ (Asymmetric)
```

**Decision: INCORRECT FORM, HIGH INJURY RISK**

---

## 📝 EXAMPLE: Complete Labeling Workflow

### Scenario: You have 10 squat videos

#### Your Angle Data Files:
```
data/processed/angles/
├── squat_angles_01.csv
├── squat_angles_02.csv
├── squat_angles_03.csv
├── squat_angles_04.csv
├── squat_angles_05.csv
├── squat_angles_06.csv
├── squat_angles_07.csv
├── squat_angles_08.csv
├── squat_angles_09.csv
└── squat_angles_10.csv
```

#### Your Labeling Process:

**Video 1: squat_angles_01.csv**
- Watch original video: squat_video_01.mp4
- Check angles at key points (bottom, top)
- Observe: Good form, controlled movement
- **Label: correct, low_risk**

**Video 2: squat_angles_02.csv**
- Watch original video: squat_video_02.mp4
- Check angles: Knees cave inward at bottom
- Observe: Dangerous knee valgus
- **Label: incorrect, high_risk**

**Video 3: squat_angles_03.csv**
- Watch original video: squat_video_03.mp4
- Check angles: Excessive forward lean
- Observe: Back angle too high
- **Label: incorrect, medium_risk**

... (continue for all 10 videos)

#### Your Final labels.csv:
```csv
sample_id,exercise,form_quality,injury_risk,knee_valgus,forward_lean,depth_issue,notes
squat_angles_01,squat,correct,low,no,no,no,perfect_form
squat_angles_02,squat,incorrect,high,yes,no,no,knee_caves_inward
squat_angles_03,squat,incorrect,medium,no,yes,no,excessive_back_lean
squat_angles_04,squat,correct,low,no,no,no,good_depth_control
squat_angles_05,squat,incorrect,high,yes,yes,no,multiple_issues
squat_angles_06,squat,correct,low,no,no,no,excellent_form
squat_angles_07,squat,incorrect,low,no,no,yes,shallow_squat
squat_angles_08,squat,correct,low,no,no,no,controlled_movement
squat_angles_09,squat,incorrect,high,yes,no,yes,dangerous_form
squat_angles_10,squat,correct,low,no,no,no,proper_technique
```

---

## 🧠 HOW LSTM USES LABELED DATA (Conceptual)

### Training Phase (Learning)

#### What LSTM Sees:
```
Input: squat_angles_01.csv (sequence of angles over time)
Label: "correct"

Input: squat_angles_02.csv (sequence of angles over time)
Label: "incorrect"

Input: squat_angles_03.csv (sequence of angles over time)
Label: "incorrect"
```

#### What LSTM Learns:
```
Pattern Recognition:
- When knee_angle goes 180→90→180 smoothly + back_angle stays <30
  → This pattern = "correct" ✅

- When knee_angle goes 180→130→180 + back_angle goes >45
  → This pattern = "incorrect" ❌

- When left_knee ≠ right_knee (asymmetry)
  → This pattern = "incorrect" ❌
```

### Prediction Phase (Using What It Learned)

#### New Video (Never Seen Before):
```
Input: squat_angles_NEW.csv
- knee_angle: 180→95→180 (smooth)
- back_angle: stays around 20-25
- symmetric movement

LSTM thinks: "This pattern looks like the 'correct' examples I saw!"
Output: "correct" with 92% confidence ✅
```

---

## 🛠️ PRACTICAL LABELING TOOLS

### Option 1: Manual Labeling (Recommended for Beginners)

**Steps:**
1. Watch each video
2. Open corresponding angle CSV
3. Check key metrics (knee angle at bottom, back angle, symmetry)
4. Make decision: correct/incorrect
5. Add row to labels.csv

**Time:** ~2-3 minutes per video
**Accuracy:** High (you're the expert!)

### Option 2: Semi-Automated Labeling

**Steps:**
1. Set biomechanical thresholds
2. Script checks angles automatically
3. You review and confirm/correct
4. Save to labels.csv

**Time:** ~1 minute per video
**Accuracy:** Medium (needs your verification)

---

## 📋 LABELS.CSV STRUCTURE

### Minimal Version (Start Here):
```csv
sample_id,exercise,form_quality
squat_angles_01,squat,correct
squat_angles_02,squat,incorrect
squat_angles_03,squat,correct
```

### Detailed Version (Better for Research):
```csv
sample_id,exercise,form_quality,injury_risk,knee_valgus,forward_lean,depth_issue,asymmetry,notes
squat_angles_01,squat,correct,low,no,no,no,no,perfect_execution
squat_angles_02,squat,incorrect,high,yes,no,no,no,dangerous_knee_collapse
squat_angles_03,squat,incorrect,medium,no,yes,no,no,back_too_forward
```

### Research-Grade Version (For Paper):
```csv
sample_id,exercise,form_quality,injury_risk,participant_id,trial_number,knee_valgus,forward_lean,depth_issue,asymmetry,knee_angle_min,back_angle_max,movement_speed,notes,annotator,date
squat_angles_01,squat,correct,low,P001,1,no,no,no,no,88,22,controlled,excellent_form,expert_1,2024-01-15
squat_angles_02,squat,incorrect,high,P002,1,yes,no,no,no,125,28,jerky,knee_valgus_observed,expert_1,2024-01-15
```

---

## 🎓 FOR YOUR RESEARCH PAPER

### How to Explain Labeling in Your Paper:

**Section: Data Annotation**

"The extracted joint angle sequences were manually annotated by a certified fitness trainer with 5+ years of experience in weightlifting coaching. Each exercise repetition was labeled based on established biomechanical criteria:

**Correct Form Criteria:**
- Knee flexion angle at bottom position: 80-100°
- Trunk forward lean: <30°
- Bilateral symmetry: <10° difference between sides
- Controlled movement velocity

**Incorrect Form Criteria:**
- Knee valgus (medial knee displacement)
- Excessive forward lean (>45°)
- Insufficient depth (knee angle >120°)
- Asymmetric loading patterns

Each video was assigned a binary label (correct/incorrect) and an injury risk category (low/medium/high). Inter-rater reliability was assessed using Cohen's kappa (κ = 0.85), indicating substantial agreement."

---

## ✅ CHECKLIST: Ready for LSTM Training?

Before moving to LSTM training, ensure you have:

- [ ] Angle CSV files for all videos
- [ ] labels.csv with all videos labeled
- [ ] At least 50-100 labeled examples (more is better)
- [ ] Balanced dataset (similar number of correct/incorrect)
- [ ] Clear labeling criteria documented
- [ ] Quality check: Review 10% of labels for consistency

---

## 🚀 NEXT STEPS

Once labeling is complete:

1. **Data Splitting**: Divide into train/validation/test sets
2. **Data Preprocessing**: Normalize angles, handle missing values
3. **Sequence Preparation**: Format data for LSTM input
4. **Model Training**: Train LSTM on labeled sequences
5. **Evaluation**: Test on unseen data

**But first, focus on getting quality labels! Good labels = Good model!**

---

## 💡 KEY TAKEAWAYS

1. **Labeling = Teaching**: You're teaching the computer what's correct/incorrect
2. **Label per video**: Not per frame (much simpler!)
3. **Use biomechanics**: Base decisions on joint angles and movement patterns
4. **Document criteria**: Write down what makes form correct/incorrect
5. **Quality over quantity**: 50 well-labeled videos > 200 poorly-labeled videos
6. **LSTM learns patterns**: It finds patterns in angle sequences that match your labels

---

**Remember**: Labeling is the most important step! The LSTM can only learn what you teach it through labels. Take your time and be consistent! 🎯