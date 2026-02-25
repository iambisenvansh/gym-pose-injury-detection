# COMPLETE WORKFLOW: VIDEO → ANGLES → LABELS → LSTM

## 📹 THE COMPLETE JOURNEY

```
┌─────────────────────────────────────────────────────────────────┐
│                    YOUR RESEARCH PROJECT                         │
│   "AI-Based Weightlifting Form Detection & Injury Prediction"   │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│ STEP 1: COLLECT VIDEOS                                          │
│ ┌─────────────┐  ┌─────────────┐  ┌─────────────┐             │
│ │ squat_01.mp4│  │ squat_02.mp4│  │ squat_03.mp4│  ...        │
│ │  (correct)  │  │ (incorrect) │  │  (correct)  │             │
│ └─────────────┘  └─────────────┘  └─────────────┘             │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│ STEP 2: EXTRACT POSE KEYPOINTS (MediaPipe)                     │
│                                                                  │
│  Video Frame → MediaPipe → 33 Body Landmarks                    │
│                                                                  │
│  Frame 1: nose(x,y), left_knee(x,y), right_knee(x,y), ...      │
│  Frame 2: nose(x,y), left_knee(x,y), right_knee(x,y), ...      │
│  Frame 3: nose(x,y), left_knee(x,y), right_knee(x,y), ...      │
│  ...                                                             │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│ STEP 3: CALCULATE JOINT ANGLES                                  │
│                                                                  │
│  Keypoints → Angle Calculator → Joint Angles                    │
│                                                                  │
│  ┌──────────────────────────────────────────────────┐          │
│  │ squat_angles_01.csv                              │          │
│  ├──────────────────────────────────────────────────┤          │
│  │ frame | knee_angle | hip_angle | back_angle     │          │
│  │   1   |    180     |    170    |      5         │          │
│  │   2   |    178     |    168    |      6         │          │
│  │   3   |    175     |    165    |      8         │          │
│  │  ...  |    ...     |    ...    |     ...        │          │
│  │  150  |     90     |     85    |     25         │ ← Bottom │
│  │  ...  |    ...     |    ...    |     ...        │          │
│  │  300  |    180     |    170    |      5         │ ← Top    │
│  └──────────────────────────────────────────────────┘          │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│ STEP 4: LABEL DATA (YOU DO THIS!) ← WE ARE HERE                │
│                                                                  │
│  You watch video + check angles → Make decision                 │
│                                                                  │
│  ┌────────────────────────────────────────────────┐            │
│  │ Decision Process:                              │            │
│  │                                                 │            │
│  │ 1. Watch squat_01.mp4                          │            │
│  │ 2. Check squat_angles_01.csv                   │            │
│  │    - Knee angle at bottom: 90° ✅              │            │
│  │    - Back angle max: 22° ✅                    │            │
│  │    - Symmetric movement ✅                     │            │
│  │ 3. Decision: CORRECT FORM, LOW RISK            │            │
│  │ 4. Add to labels.csv                           │            │
│  └────────────────────────────────────────────────┘            │
│                                                                  │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │ labels.csv                                               │  │
│  ├──────────────────────────────────────────────────────────┤  │
│  │ sample_id       | exercise | form_quality | injury_risk │  │
│  │ squat_angles_01 | squat    | correct      | low         │  │
│  │ squat_angles_02 | squat    | incorrect    | high        │  │
│  │ squat_angles_03 | squat    | correct      | low         │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│ STEP 5: PREPARE DATA FOR LSTM                                   │
│                                                                  │
│  Combine angles + labels → Training dataset                     │
│                                                                  │
│  Input: Angle sequences (time series)                           │
│  Output: Labels (correct/incorrect)                             │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│ STEP 6: TRAIN LSTM MODEL                                        │
│                                                                  │
│  ┌────────────────────────────────────────────┐                │
│  │         LSTM NEURAL NETWORK                │                │
│  │                                             │                │
│  │  Input: [180,178,175,...,90,...,180]       │                │
│  │         (knee angle sequence)               │                │
│  │                                             │                │
│  │  LSTM learns: "This pattern = correct"     │                │
│  │                                             │                │
│  │  Output: "correct" (92% confidence)        │                │
│  └────────────────────────────────────────────┘                │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│ STEP 7: TEST & DEPLOY                                           │
│                                                                  │
│  New video → Angles → LSTM → Prediction                         │
│                                                                  │
│  Real-time feedback for users!                                  │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🎯 DETAILED EXAMPLE: ONE SQUAT VIDEO

### Video: squat_video_01.mp4

```
┌─────────────────────────────────────────────────────────────┐
│                    ORIGINAL VIDEO                            │
│  ┌───────────────────────────────────────────────────────┐  │
│  │                                                        │  │
│  │         👤  ← Person performing squat                 │  │
│  │         │                                              │  │
│  │        ╱│╲                                             │  │
│  │       ╱ │ ╲                                            │  │
│  │      ╱  │  ╲                                           │  │
│  │     ╱   │   ╲                                          │  │
│  │    ╱    │    ╲                                         │  │
│  │   ╱     │     ╲                                        │  │
│  │  ╱      │      ╲                                       │  │
│  │ ╱       │       ╲                                      │  │
│  │╱        │        ╲                                     │  │
│  │         │         │                                    │  │
│  │         │         │                                    │  │
│  │        ╱│╲       ╱│╲                                   │  │
│  │       ╱ │ ╲     ╱ │ ╲                                  │  │
│  │      ╱  │  ╲   ╱  │  ╲                                 │  │
│  │     ╱   │   ╲ ╱   │   ╲                                │  │
│  │    ╱    │    ╳    │    ╲                               │  │
│  │   ╱     │   ╱ ╲   │     ╲                              │  │
│  │  ╱      │  ╱   ╲  │      ╲                             │  │
│  │ ╱       │ ╱     ╲ │       ╲                            │  │
│  │╱        │╱       ╲│        ╲                           │  │
│  │        ╱│╲       ╱│╲                                   │  │
│  │       ╱ │ ╲     ╱ │ ╲                                  │  │
│  │      ╱  │  ╲   ╱  │  ╲                                 │  │
│  │     ╱   │   ╲ ╱   │   ╲                                │  │
│  │    ╱    │    ╳    │    ╲                               │  │
│  │   ╱     │   ╱ ╲   │     ╲                              │  │
│  │  ╱      │  ╱   ╲  │      ╲                             │  │
│  │ ╱       │ ╱     ╲ │       ╲                            │  │
│  │╱        │╱       ╲│        ╲                           │  │
│  │        ╱│╲       ╱│╲                                   │  │
│  │       ╱ │ ╲     ╱ │ ╲                                  │  │
│  │      ╱  │  ╲   ╱  │  ╲                                 │  │
│  │     ╱   │   ╲ ╱   │   ╲                                │  │
│  │    ╱    │    ╳    │    ╲                               │  │
│  │   ╱     │   ╱ ╲   │     ╲                              │  │
│  │  ╱      │  ╱   ╲  │      ╲                             │  │
│  │ ╱       │ ╱     ╲ │       ╲                            │  │
│  │╱        │╱       ╲│        ╲                           │  │
│  │        ╱│╲       ╱│╲                                   │  │
│  │       ╱ │ ╲     ╱ │ ╲                                  │  │
│  │      ╱  │  ╲   ╱  │  ╲                                 │  │
│  │     ╱   │   ╲ ╱   │   ╲                                │  │
│  │    ╱    │    ╳    │    ╲                               │  │
│  │   ╱     │   ╱ ╲   │     ╲                              │  │
│  │  ╱      │  ╱   ╲  │      ╲                             │  │
│  │ ╱       │ ╱     ╲ │       ╲                            │  │
│  │╱        │╱       ╲│        ╲                           │  │
│  │                                                        │  │
│  │  Duration: 10 seconds (300 frames at 30 FPS)          │  │
│  └───────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
                         ↓ MediaPipe
┌─────────────────────────────────────────────────────────────┐
│              EXTRACTED KEYPOINTS (Frame 150)                 │
│                                                              │
│  nose: (320, 100)           ← Head position                 │
│  left_shoulder: (280, 180)                                  │
│  right_shoulder: (360, 180)                                 │
│  left_hip: (290, 320)                                       │
│  right_hip: (350, 320)                                      │
│  left_knee: (285, 420)      ← Knee position                 │
│  right_knee: (355, 420)                                     │
│  left_ankle: (280, 520)                                     │
│  right_ankle: (360, 520)                                    │
│  ... (33 total landmarks)                                   │
└─────────────────────────────────────────────────────────────┘
                         ↓ Angle Calculator
┌─────────────────────────────────────────────────────────────┐
│              CALCULATED ANGLES (Frame 150)                   │
│                                                              │
│  knee_angle = angle(hip, knee, ankle) = 90°                 │
│  hip_angle = angle(shoulder, hip, knee) = 85°               │
│  back_angle = angle(shoulder, hip, vertical) = 25°          │
│  ankle_angle = angle(knee, ankle, foot) = 70°               │
└─────────────────────────────────────────────────────────────┘
                         ↓ Save to CSV
┌─────────────────────────────────────────────────────────────┐
│                  squat_angles_01.csv                         │
│ ┌─────────────────────────────────────────────────────────┐ │
│ │ frame | knee_angle | hip_angle | back_angle | ankle    │ │
│ │   1   |    180     |    170    |      5     |    90    │ │
│ │   2   |    178     |    168    |      6     |    89    │ │
│ │  ...  |    ...     |    ...    |     ...    |   ...    │ │
│ │  150  |     90     |     85    |     25     |    70    │ │
│ │  ...  |    ...     |    ...    |     ...    |   ...    │ │
│ │  300  |    180     |    170    |      5     |    90    │ │
│ └─────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
                         ↓ YOU LABEL IT
┌─────────────────────────────────────────────────────────────┐
│                   YOUR LABELING DECISION                     │
│                                                              │
│  You watch the video and check the angles:                  │
│                                                              │
│  ✅ Knee angle at bottom: 90° (good depth)                  │
│  ✅ Back angle max: 25° (straight back)                     │
│  ✅ Symmetric movement (left ≈ right)                       │
│  ✅ Controlled movement (smooth angle changes)              │
│                                                              │
│  DECISION: CORRECT FORM, LOW INJURY RISK                    │
└─────────────────────────────────────────────────────────────┘
                         ↓ Add to labels.csv
┌─────────────────────────────────────────────────────────────┐
│                      labels.csv                              │
│ ┌─────────────────────────────────────────────────────────┐ │
│ │ sample_id       | exercise | form_quality | injury_risk│ │
│ │ squat_angles_01 | squat    | correct      | low        │ │
│ └─────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

---

## 🧠 HOW LSTM USES THIS DATA

### Training Phase

```
┌─────────────────────────────────────────────────────────────┐
│                    LSTM TRAINING                             │
│                                                              │
│  Input: squat_angles_01.csv                                 │
│  ┌────────────────────────────────────────────────────────┐ │
│  │ Sequence: [180, 178, 175, ..., 90, ..., 180]          │ │
│  │           (knee angle over time)                        │ │
│  └────────────────────────────────────────────────────────┘ │
│                         ↓                                    │
│  ┌────────────────────────────────────────────────────────┐ │
│  │              LSTM NEURAL NETWORK                        │ │
│  │                                                          │ │
│  │  [Input Layer] → [LSTM Layer 1] → [LSTM Layer 2]       │ │
│  │                                                          │ │
│  │  Learns: "When angles change like this pattern..."      │ │
│  └────────────────────────────────────────────────────────┘ │
│                         ↓                                    │
│  Label: "correct"                                           │
│                                                              │
│  LSTM learns: "This angle pattern = correct form"           │
└─────────────────────────────────────────────────────────────┘

After seeing many examples:
- 50 "correct" examples → LSTM learns "correct" patterns
- 50 "incorrect" examples → LSTM learns "incorrect" patterns
```

### Prediction Phase

```
┌─────────────────────────────────────────────────────────────┐
│                  NEW VIDEO (Never Seen)                      │
│                                                              │
│  squat_angles_NEW.csv                                       │
│  Sequence: [180, 177, 173, ..., 95, ..., 180]              │
│                         ↓                                    │
│  ┌────────────────────────────────────────────────────────┐ │
│  │         TRAINED LSTM (Already Learned)                  │ │
│  │                                                          │ │
│  │  Compares new pattern with learned patterns:            │ │
│  │  "This looks like the 'correct' examples!"              │ │
│  └────────────────────────────────────────────────────────┘ │
│                         ↓                                    │
│  Prediction: "correct" (92% confidence) ✅                  │
└─────────────────────────────────────────────────────────────┘
```

---

## 📊 SUMMARY: WHAT YOU NEED TO DO

### ✅ Already Done:
1. ✅ Collected videos
2. ✅ Extracted pose keypoints (MediaPipe)
3. ✅ Calculated joint angles
4. ✅ Saved angles to CSV files

### 🎯 What You Need to Do Now (STEP 4):
1. **Watch each video**
2. **Check the corresponding angle CSV**
3. **Make a decision**: correct or incorrect?
4. **Record your decision** in labels.csv

### 🚀 After Labeling:
1. Split data (train/validation/test)
2. Train LSTM model
3. Evaluate performance
4. Deploy for real-time use

---

## 💡 KEY INSIGHTS

1. **Labels are ground truth**: Your labels teach the LSTM what's correct/incorrect
2. **Quality matters**: 50 well-labeled videos > 200 poorly-labeled videos
3. **Consistency is key**: Use the same criteria for all videos
4. **Document your criteria**: Write down what makes form correct/incorrect
5. **LSTM learns patterns**: It finds patterns in angle sequences that match your labels

---

**Remember**: You're the expert! The LSTM learns from YOUR decisions. Take your time and be consistent! 🎯